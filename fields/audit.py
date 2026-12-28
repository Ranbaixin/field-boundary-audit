"""Independent source partitions, deterministic models and date controls."""
import argparse,csv,io,sys,os,hashlib,time,resource
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from archive import Data
from sample import census,fields,order,PAIRS
import numpy as np
NAMES=('optical','radar','optical_same','optical_lag','radar_same','radar_lag')
GROUPS=('A','B','C','AB','BC')

def save(path,rows):
    assert rows
    out=io.StringIO()
    w=csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    b=out.getvalue().encode('utf8')
    if path.exists():
        assert path.read_bytes()==b,path.name
    else:
        with path.open('xb') as f:f.write(b)
    print(path.name,len(rows),hashlib.sha256(b).hexdigest()[:12],flush=True)

def footprints(data, fs, split):
    images={}
    dates=[]
    for s,k in [('optical','S2'),('radar','S1D')]:
        ids=sorted(set(g.sid for g in fs))
        n=3 if k=='S2' else 4
        series={j:tuple(data.exact_dates(j,k)[:n]) for j in ids}
        assert max(v[0] for v in series.values())<min(v[-1] for v in series.values())
        if split=='main': assert len(set(series.values()))==1
        arrays={sid:data.scene(sid,k) for sid in ids}
        for tile_id,tile in enumerate(PAIRS[split]):
            cal=set(series[f.sid] for f in fs if f.tile==tile_id)
            assert len(cal)==1
            dates.append(dict(split=split,tile=tile,sensor=s,dates=' '.join(map(str,next(iter(cal))))))
        shift=0
        if k=='S1D':
            while shift<24 and all((x%2==0).all() for x in arrays.values()):
                for x in arrays.values():x//=2
                shift+=1
        unit=0 if k=='S2' else 24-shift
        maximum=max(int(np.max(np.abs(x))) for x in arrays.values())
        width=int(np.prod(next(iter(arrays.values())).shape[1:]))
        assert 4*width*maximum**2 < 2**63,(maximum,width,unit)
        print(s,'binary scale exponent',unit,'max',maximum,'channels',width)
        images[s]=arrays
    return images,dates

def matrices(fs,images,mode):
    sensor,*suffix=mode.split('_')
    arrays=images[sensor]
    full=not suffix
    lag=suffix==['lag']
    def values(g,idx,target):
        r=arrays[g.sid][idx]
        return r.reshape(len(idx),-1) if full else r[:,0 if lag and not target else -1,:]
    X=[values(g,g.where,True) for g in fs]
    Y=np.stack([values(g,g.donors,False) for g in fs])
    Z=np.stack([values(g,[g.central],False) for g in fs])
    return X,Y,Z

def members(fs,target,group):
    flags=['A' if g.patch==target.patch else 'B' if g.tile==target.tile else 'C' for g in fs]
    return [g for g,flag in zip(fs,flags) if flag in group and g.parcel!=target.parcel]

def joint(fs,split,mode,x,z):
    records=[]
    for g in fs:
        output={}
        for group in ('A','C','AB','BC'):
            pool=members(fs,g,group)
            best=[]
            for label in (1,2):
                ordered=sorted((f for f in pool if f.label==label),key=lambda f:order('field',f.uid))
                ids=[f.parcel for f in ordered[:2]]
                assert len(ids)==2
                d=x[g.parcel][:,None,:]-z[ids,0]
                best.append(np.min(np.sum(d*d,axis=2),axis=1))
            pred=1+(best[1]<best[0]).astype(np.int64)
            output[group]=pred==g.label
        for scope,local,outside in [('broad','AB','C'),('narrow','A','BC')]:
            i=2*output[local].astype(int)+output[outside].astype(int)
            counts=np.bincount(i,minlength=4)
            records.append(dict(split=split,tile=g.tile,patch=g.patch,parcel=g.parcel,label=g.label,
                                n=len(g.where),sensor=mode,scope=scope,**dict(zip(('ww','wc','cw','cc'),counts.tolist()))))
    return records

def setup(root,folder,split):
    start=time.monotonic()
    data=Data(root)
    selected,eligible,count,geometry=census(data)
    fs=fields(data,split,selected,eligible)
    folder.mkdir(exist_ok=True,parents=True)
    save(folder/'support.csv',count)
    save(folder/'geometry.csv',geometry)
    images,cal=footprints(data,fs,split)
    save(folder/'calendar.csv',cal)
    outcomes=[]
    for mode in NAMES:
        x,y,z=matrices(fs,images,mode)
        outcomes.extend(joint(fs,split,mode,x,z))
    save(folder/'joint.csv',outcomes)
    print('setup elapsed',round(time.monotonic()-start,3),'rss_kib',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    return fs,images

if __name__=='__main__':
    assert __debug__
    inp=argparse.ArgumentParser()
    inp.add_argument('inputs',type=Path)
    inp.add_argument('out',type=Path)
    inp.add_argument('split',choices=tuple(PAIRS))
    a=inp.parse_args()
    setup(a.inputs,a.out,a.split)
