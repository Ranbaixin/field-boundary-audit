"""Inspect every released label. No spectra enter the selection."""
from collections import defaultdict, Counter
from dataclasses import dataclass
import hashlib, itertools
import numpy as np

PAIRS={'main':('t31tfj','t32ulu'),'hold':('t30uxv','t31tfm')}

def order(role,*ids):
    return hashlib.sha256(('B19-'+role+'-'+'-'.join(map(str,ids))).encode('ascii')).digest()

def corners(data,sid):
    shape=data.features[sid]['geometry']
    assert shape['type'] in ('Polygon','MultiPolygon')
    rings=shape['coordinates']
    if shape['type']=='MultiPolygon':(rings,)=rings
    (ring,)=rings
    assert ring[0]==ring[-1] and len(ring)==5
    return np.array(ring[:4],dtype=float)

def center(data,sid):
    return corners(data,sid).mean(0)

def census(data):
    ids=defaultdict(list)
    eligible=defaultdict(list)
    stats=Counter()
    for sid,record in data.features.items():
        props=record['properties']
        tile=props['TILE']
        stats[tile,'patches']+=1
        p,y,block=data.labels(sid)
        assert np.all(p>=0) and np.all(y<=19)
        vals,loc,inverse,sizes=np.unique(p.ravel(),return_index=True,return_inverse=True,return_counts=True)
        edge=set(np.r_[p[0],p[-1],p[:,0],p[:,-1]].tolist())
        first=y.ravel()[loc]
        mixed=set(np.unique(p.ravel()[first[inverse]!=y.ravel()]).tolist())
        for value,kind,n in zip(vals.tolist(),first.tolist(),sizes.tolist()):
            if not value:continue
            ids[value].append((tile,sid))
            stats[tile,'fragments']+=1
            stats[tile,'mixed']+=int(value in mixed)
            stats[tile,'edge']+=int(value in edge)
            if value in edge or value in mixed or n<8 or kind not in (1,2):continue
            eligible[sid,kind].append((value,n))
    for (sid,kind),rows in list(eligible.items()):
        eligible[sid,kind]=[(g,n) for g,n in rows if len(ids[g])==1]
        tile=data.features[sid]['properties']['TILE']
        stats[tile,f'usable_{kind}']+=len(eligible[sid,kind])
    for value,entries in ids.items():
        for tile in set(t for t,i in entries):
            stats[tile,'unique_ids']+=1
            if len(entries)>1:
                stats[tile,'repeated_ids']+=1
                if len(set(t for t,i in entries))>1:stats[tile,'cross_tile_ids']+=1
    rows=[]
    selected={}
    for split,tiles in PAIRS.items():
        for tile in tiles:
            byfold=defaultdict(list)
            for sid,record in data.features.items():
                props=record['properties']
                if props['TILE']==tile and min(len(eligible[sid,k]) for k in (1,2))>=4:
                    byfold[props['Fold']].append(sid)
            assert sorted(byfold)==[1,2,3,4,5]
            chosen=[]
            for f,poss in sorted(byfold.items(),key=lambda x:(len(x[1]),x[0])):
                def key(sid):
                    gap=min((np.sum((center(data,sid)-center(data,j))**2) for j in chosen),default=0)
                    return -gap,order('block',sid)
                chosen.append(min(poss,key=key))
            chosen.sort(key=lambda sid:data.features[sid]['properties']['Fold'])
            selected[tile]=chosen
            columns=('patches','fragments','unique_ids','repeated_ids','cross_tile_ids','mixed','edge','usable_1','usable_2')
            rows.append(dict(split=split,tile=tile,**{k:stats[tile,k] for k in columns},
                             eligible=len(sum(byfold.values(),[])),per_fold=' '.join(str(len(byfold[i])) for i in range(1,6))))
    chosen=sum(selected.values(),[])
    distances=[]
    for a,b in itertools.combinations(chosen,2):
        ca,cb=center(data,a),center(data,b)
        ga,gb=corners(data,a),corners(data,b)
        ra,rb=max(np.linalg.norm(ga-ca,axis=1)),max(np.linalg.norm(gb-cb,axis=1))
        d=np.linalg.norm(ca-cb)
        sep=d-ra-rb
        assert sep>0,(a,b,d,sep)
        ta,tb=(data.features[s]['properties']['TILE'] for s in (a,b))
        distances.append((tuple(sorted([ta,tb])),d,sep))
    separation=[]
    for key in sorted(set(p for p,d,g in distances)):
        subset=[(d,g) for p,d,g in distances if p==key]
        separation.append(dict(tile1=key[0],tile2=key[1],pairs=len(subset),
                               closest_centers_m=round(min(d for d,g in subset),2),
                               gap_lower_bound_m=round(min(g for d,g in subset),2)))
    return selected,eligible,rows,separation

@dataclass
class Field:
    tile:int
    patch:int
    parcel:int
    label:int
    sid:int
    uid:int
    where:np.ndarray
    donors:np.ndarray
    central:int

def fields(data,split,selected,eligible):
    fields=[]
    for tile_id,tile in enumerate(PAIRS[split]):
        for f,sid in enumerate(selected[tile]):
            patch=5*tile_id+f
            p,y,b=data.labels(sid)
            for label in (1,2):
                entries=sorted(eligible[sid,label],key=lambda x:order('field',x[0]))[:4]
                assert len(entries)==4
                for uid,n in entries:
                    where=np.flatnonzero(p.ravel()==uid)
                    assert len(where)==n and np.all(y.ravel()[where]==label)
                    assert len(np.unique(b.ravel()[where]))==1
                    cols=where%128
                    rows=where//128
                    d=(cols*n-cols.sum())**2+(rows*n-rows.sum())**2
                    one=int(where[np.argmin(d)])
                    donors=sorted(where.tolist(),key=lambda j:order('pixel',uid,j))[:8]
                    fields.append(Field(tile_id,patch,len(fields),label,sid,uid,where,np.array(donors),one))
    assert len(fields)==len(set(g.uid for g in fields))==80
    return fields
