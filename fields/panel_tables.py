"""Exact risks across prespecified radar candidate sets, conditional on each set."""
from pathlib import Path
import itertools,sys,statistics
sys.path.insert(0,str(Path(__file__).resolve().parent))
from tables import F,read,save,fmt,GROUPS,libraries
from weight import weights,scalar

def stats(folder):
    n={int(r['parcel']):int(r['n']) for r in read(folder/'joint.csv')}
    groups={kind:weights(n,kind) for kind in ('parcel','pixel','class_pixel')}
    known={(int(row['k']),row['weight']):row for row in read(folder/'summary.csv') if
           row['mode']=='radar' and row['targets']=='all' and row['design']=='pool' and row['policy']=='eight'}
    bounds={(int(r['k']),r['weight']):r for r in read(folder/'uniform_summary.csv') if r['mode']=='radar' and r['targets']=='all'}
    records={}
    for r in read(folder/'panel_counts.csv'):
        panel,i,k=(int(r[x]) for x in ('panel','parcel','k'))
        v=[F(int(r[g]),2*n[i]*libraries(i//8,g,k,8)) for g in GROUPS]
        assert (panel,k,i) not in records and all(0<=x<=1 for x in v)
        a,b,c,ab,bc=v
        records[panel,k,i]=c-ab,bc-a
    assert len(records)==65*2*80
    rows=[];summary=[]
    for k,kind in itertools.product((1,2),groups):
        changes=[]
        for j in range(65):
            broad,narrow=(scalar(groups[kind],{i:records[j,k,i][s] for i in n}) for s in (0,1))
            change=narrow-broad
            row=dict(panel=j,k=k,weight=kind,broad=fmt(broad),narrow=fmt(narrow),change=fmt(change))
            if j==0:
                for key in ('broad','narrow','change'):assert row[key]==known[k,kind][key]
            else:changes.append(change)
            rows.append(row)
        assert len(changes)==64
        stats=dict(k=k,weight=kind,negative=sum(v<0 for v in changes),positive=sum(v>0 for v in changes),
            zero=changes.count(0),minimum=fmt(min(changes)),median=fmt(statistics.median(changes)),
            maximum=fmt(max(changes)),mean=fmt(sum(changes)/64),
            uniform_lo=bounds[k,kind]['change_lo'],uniform_hi=bounds[k,kind]['change_hi'])
        print('k',k,kind,'negative',stats['negative'],'range',stats['minimum'],stats['maximum'],'mean',stats['mean'])
        summary.append(stats)
    save(folder/'panel_values.csv',rows)
    save(folder/'panel_summary.csv',summary)
if __name__=='__main__':
    assert __debug__
    stats(Path(sys.argv[1]))
