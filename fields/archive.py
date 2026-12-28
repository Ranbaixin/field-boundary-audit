"""Small, pinned, seekable views into the public PASTIS-R release."""
from pathlib import Path
from urllib.request import Request, urlopen
import io, zipfile, zlib, binascii, hashlib, struct, json, csv, time

URL = 'https://zenodo.org/api/records/5735646/files/PASTIS-R.zip/content'
TOTAL = 53695489854
START = 53692976919
ANNOTATIONS = 53515711946
END_ANNOTATIONS = 53531125754
DIR = Path(__file__).resolve().parent

def digest(b):
    return hashlib.sha256(b).hexdigest()

def ranges_table(name):
    with (DIR / name).open() as f:
        return list(csv.DictReader(f))

def fetch(folder, record):
    name = record['file']
    a = int(record['offset'])
    n = int(record['length'])
    b = a+n-1
    assert Path(name).name == name and 0 <= a <= b < TOTAL and n <= 4194304
    path = folder / name
    if path.exists():
        assert path.stat().st_size == n and digest(path.read_bytes()) == record['sha256']
        return
    req = Request(URL,headers={'Range':f'bytes={a}-{b}', 'Accept-Encoding':'identity'})
    with urlopen(req,timeout=90) as f:
        assert f.status == 206 and f.headers.get('Content-Range') == f'bytes {a}-{b}/{TOTAL}'
        data = f.read(n+1)
    assert len(data) == n and digest(data) == record['sha256']
    with path.open('xb') as f:
        f.write(data)
    time.sleep(0.3)

class View(io.BytesIO):
    """Expose a ZIP suffix at its absolute byte offsets, without materializing the prefix."""
    def __init__(self,raw):
        assert len(raw) == TOTAL-START
        super().__init__(raw)
    def tell(self):
        return super().tell()+START
    def seek(self,offset,whence=0):
        return super().seek(offset-START if whence==0 else offset,whence)+START

def extract(entry, data, start, limit=None):
    base = entry.header_offset-start
    assert base >= 0 and data[base:base+4] == b'PK\x03\x04'
    flen, extra = struct.unpack_from('<HH', data, base+26)
    name = data[base+30:base+30+flen].decode()
    assert name == entry.filename and entry.compress_type == 8
    begin = base+30+flen+extra
    compressed = data[begin:begin+entry.compress_size]
    stream = zlib.decompressobj(-15)
    full = limit is None
    target = entry.file_size if full else limit
    output = stream.decompress(compressed, target+1 if full else target)
    assert len(output) == target
    if full:
        assert len(compressed) == entry.compress_size and stream.eof
        assert binascii.crc32(output)==entry.CRC
    return output

class Data:
    def __init__(self,folder):
        self.folder=Path(folder)
        self.z=zipfile.ZipFile(View((self.folder/'directory.bin').read_bytes()))
        self.entries={e.filename:e for e in self.z.filelist}
        assert len(self.entries)==len(self.z.filelist)==19580
        info=self.entries['PASTIS-R/metadata.geojson']
        geo=json.loads(extract(info,(self.folder/'geo.bin').read_bytes(),info.header_offset))
        assert geo['crs']['properties']['name'].endswith('::2154')
        self.features={int(x['properties']['ID_PATCH']):x for x in geo['features']}
        assert len(self.features)==len(geo['features'])==2433
        self.raw=b''.join((self.folder/f'labels-{i}.bin').read_bytes()
                           for i in range(ANNOTATIONS,END_ANNOTATIONS,4194304))
        assert len(self.raw)==END_ANNOTATIONS-ANNOTATIONS
    def labels(self,sid):
        import numpy as np
        def read(k):
            entry=self.entries[f'PASTIS-R/ANNOTATIONS/{k}_{sid}.npy']
            raw=extract(entry,self.raw,ANNOTATIONS)
            return np.load(io.BytesIO(raw),allow_pickle=False)
        p=read('ParcelIDs')
        t=read('TARGET')
        assert p.dtype==np.dtype('<i4') and p.shape==(128,128)
        assert t.dtype in (np.uint8,np.uint16) and t.shape==(3,128,128)
        return p,t[0],t[1]
    def exact_dates(self,sid,kind):
        calendar=self.features[sid]['properties']['dates-'+kind]
        dates=[calendar[str(j)] for j in range(len(calendar))]
        assert dates==sorted(set(dates))
        return dates
    def scene(self,sid,kind):
        import numpy as np
        entry=self.entries[f'PASTIS-R/DATA_{kind}/{kind}_{sid}.npy']
        raw=(self.folder/f'{kind}-{sid}.bin').read_bytes()
        t,c=(3,10) if kind=='S2' else (4,3)
        size=128+2*t*c*128*128
        prefix=extract(entry,raw,entry.header_offset,limit=size)
        with io.BytesIO(prefix) as f:
            assert np.lib.format.read_magic(f)==(1,0)
            shape,order,dtype=np.lib.format.read_array_header_1_0(f)
            assert dtype==np.dtype('<i2' if kind=='S2' else '<f2') and not order and f.tell()==128
            assert shape==(len(self.exact_dates(sid,kind)),c,128,128),(shape,kind)
            assert 128+2*int(np.prod(shape))==entry.file_size
        x=np.frombuffer(prefix,offset=128,dtype=dtype).reshape(t,c,128,128)
        if kind=='S1D':
            x=np.ldexp(x[:,:2].astype(np.float64),24)
            assert np.isfinite(x).all() and np.array_equal(x,x.astype(np.int64))
        return x.transpose(2,3,0,1).reshape(128*128,t,-1).astype(np.int64)
