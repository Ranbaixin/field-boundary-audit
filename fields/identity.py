"""Reconcile count conventions for the raw ID and instance rasters."""
from pathlib import Path
from collections import Counter,defaultdict
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import numpy as np
from archive import Data
from tables import save

def check(inputs,output):
    d=Data(inputs)
    info=defaultdict(Counter)
    membership=defaultdict(list)
    for sid,z in d.features.items():
        row=z['properties']
        tile=row['TILE']
        counts=info[tile]
        p,y,a=d.labels(sid)
        good=(y>0)&(y<19)
        counts['metadata']+=row['N_Parcel']
        counts['instance']+=int(np.count_nonzero(np.unique(a)))
        counts['instance_crop']+=int(np.count_nonzero(np.unique(a[good])))
        counts['crop_pixels']+=int(np.count_nonzero(good))
        counts['pixels_without_id']+=int(np.count_nonzero(good&(p==0)))
        counts['pixels_without_instance']+=int(np.count_nonzero(good&(a==0)))
        raw=p.ravel().astype(np.int64)
        packed=np.unique(raw*32+y.ravel())
        for code in packed.tolist():
            u,c=divmod(code,32)
            if u:
                membership[u].append((tile,sid,c))
                counts['crop_fragments' if 0<c<19 else 'void_fragments' if c==19 else 'background_fragments']+=1
    for u,entries in membership.items():
        assert len(entries) in (1,2) and len({t for t,s,c in entries})==1 and len({s for t,s,c in entries})==len(entries)
        tile,sid,c=entries[0]
        n=sum(0<c<19 for _,_,c in entries)
        info[tile]['ids']+=1
        info[tile]['crop_ids']+=int(n>0)
        if len(entries)==2:info[tile]['repeated_with_'+str(n)+'_crop']+=1
    columns='metadata instance instance_crop crop_pixels pixels_without_id pixels_without_instance ids crop_ids crop_fragments void_fragments background_fragments repeated_with_0_crop repeated_with_1_crop repeated_with_2_crop'.split()
    all_rows=sum(info.values(),Counter())
    info['all']=all_rows
    print(all_rows)
    rows=[dict(tile=t,**{k:info[t][k] for k in columns}) for t in sorted(info)]
    save(output/'identity.csv',rows)

if __name__=='__main__':
    assert __debug__
    check(*map(Path,sys.argv[1:]))
