"""Turn integer proxy counts into rigorous bounds for truly uniform donor pixels."""
import sys,itertools,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from tables import read,save,fmt,groups,libraries,groups_for_rows,combine,F,GROUPS
M=1<<23

def bound(x,upper):
    # Always round outward in percentage points using integer arithmetic.
    scale=10**10
    z=(math.ceil if upper else math.floor)(x*(scale*100))
    return ('-' if z<0 else '')+str(abs(z)//scale)+'.'+str(abs(z)%scale).zfill(10)

def reductions(folder):
    meta={int(r['parcel']):int(r['n']) for r in read(folder/'joint.csv')}
    assert sorted(meta)==list(range(80))
    tv={i:F((M%n)*(n-M%n),n*M) for i,n in meta.items()}
    values={}
    for r in read(folder/'uniform_counts.csv'):
        i=int(r['parcel']); k=int(r['k']); bank=r['bank']
        mode=r['mode']
        assert i in meta and mode in ('optical','radar') and k in (1,2)
        parts=groups(i//8)[GROUPS.index(bank)]
        err,ties=map(int,(r['twice_loss'],r['tied']))
        den=libraries(i//8,bank,k,M)
        n=den*meta[i]
        assert den==int(r['libraries']) and 0<=ties<=err<=2*n-ties and 2*n<2**128
        key=mode,k,i,bank
        assert key not in values
        radius=F(0)
        for c in (0,1):
            ids=[j for p in parts for j in range(8*p+4*c,8*p+4*c+4) if j!=i]
            radius+=k*sum(tv[j] for j in ids)/len(ids)
        values[key]=F(err,2*n),radius
    assert len(values)==2*2*80*5
    return meta,values

def stats(folder):
    meta,values=reductions(folder)
    rows=[]
    for mode,k in itertools.product(('optical','radar'),(1,2)):
        assigned=[[values[mode,k,i,b][c] for c in (0,1) for b in GROUPS] for i in range(80)]
        for label,ids in groups_for_rows():
            for w in ('parcel','pixel','class_pixel'):
                v=combine(meta,assigned,ids,w)
                a,b,c,ab,bc=v[:5]
                broad=c-ab
                narrow=bc-a
                change=narrow-broad
                assert change==ab-a+bc-c
                key=dict(mode=mode,k=k,targets=label,weight=w)
                record={**key,**{b:fmt(x) for b,x in zip(GROUPS,v)}}
                for name,raw,radius in (('broad',broad,v[7]+v[8]),('narrow',narrow,v[5]+v[9]),
                        ('change',change,sum(v[j+5] for j in (0,2,3,4)))):
                    record[name]=fmt(raw)
                    record[name+'_lo']=bound(raw-radius,False)
                    record[name+'_hi']=bound(raw+radius,True)
                    assert F(record[name+'_lo'])<=100*(raw-radius)<=100*(raw+radius)<=F(record[name+'_hi'])
                rows.append(record)
                if label=='all':
                    print(mode,k,w,'uniform change pp',record['change_lo'],record['change_hi'])
    save(folder/'uniform_summary.csv',rows)

if __name__=='__main__':
    assert __debug__
    stats(Path(sys.argv[1]))
