"""Exact probability accounting for target weighting and deletion effects."""
from pathlib import Path
import sys,itertools
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parent))
import tables,full_tables
from tables import fmt,save
from full_tables import bound
POLICIES=('eight','center','uniform')
SCHEMES=('parcel','cell_pixel','class_pixel','patch_pixel','pixel')

def weights(n,kind):
    bins={}
    groups={'cell_pixel':lambda i:i//4,'class_pixel':lambda i:(i//4)%2,
            'patch_pixel':lambda i:i//8,'pixel':lambda i:0,'parcel':lambda i:i}
    group=groups[kind]
    for i in n:bins[group(i)]=bins.get(group(i),0)+n[i]
    v={i:F(n[i],len(bins)*bins[group(i)]) for i in n}
    assert sum(v.values())==1
    return v

def scalar(v,d):
    return sum(v[i]*d[i] for i in v)

def save_bounds(row,name,val,radius):
    row[name]=fmt(val)
    row[name+'_lo']=bound(val-radius,False)
    row[name+'_hi']=bound(val+radius,True)

def stats(folder):
    n,primary=tables.reductions(folder)
    n2,wide=full_tables.reductions(folder)
    assert n==n2
    w={kind:weights(n,kind) for kind in SCHEMES}
    rows=[];deletion=[];sizes=[]
    for label,idx in [('all',list(n)),('meadow',list(range(80))),('wheat',list(range(80)))]+[
                ('patch'+str(i),list(range(i*8,i*8+8))) for i in range(10)]:
        if label in ('meadow','wheat'):
            idx=[i for i in idx if i//4%2==int(label=='wheat')]
        total=sum(n[i] for i in idx)
        sizes.append(dict(targets=label,fields=len(idx),pixels=total,min_field=min(n[i] for i in idx),
                   max_field=max(n[i] for i in idx),largest_share=fmt(F(max(n[i] for i in idx),total)),
                   top_five_share=fmt(F(sum(sorted(n[i] for i in idx)[-5:]),total)),
                   inverse_concentration=format(float(F(total**2,sum(n[i]**2 for i in idx))),'.8f')))
    for sensor,k,policy in itertools.product(('optical','radar'),(1,2),POLICIES):
        key=dict(mode=sensor,k=k,policy=policy)
        d={};r={}
        for i in n:
            def get(bank):
                if policy=='uniform':return wide[sensor,k,i,bank]
                return primary[sensor,policy,k,i,bank][0],F(0)
            (a,ar),(c,cr),(ab,abr),(bc,bcr)=map(get,('A','C','AB','BC'))
            d[i]=ab-a+bc-c
            r[i]=ar+cr+abr+bcr
        point={s:scalar(w[s],d) for s in SCHEMES}
        rad={s:scalar(w[s],r) for s in SCHEMES}
        row=key.copy()
        for s in SCHEMES:save_bounds(row,s,point[s],rad[s])
        for x,y,label in [('parcel','cell_pixel','within_cell'),('cell_pixel','class_pixel','patch_in_class'),
                          ('class_pixel','pixel','class_mass'),('cell_pixel','patch_pixel','class_in_patch'),
                          ('patch_pixel','pixel','patch_mass')]:
            delta=scalar({i:abs(w[y][i]-w[x][i]) for i in n},r)
            save_bounds(row,label,point[y]-point[x],delta)
        f,p=point['parcel'],point['pixel']
        fl,fh=f-rad['parcel'],f+rad['parcel']
        pl,ph=p-rad['pixel'],p+rad['pixel']
        roots=['','','']
        if (fl>0 and ph<0) or (fh<0 and pl>0):
            values=[a/(a-b) for a in (fl,fh) for b in (pl,ph)]
            roots=[fmt(f/(f-p)),bound(min(values),False),bound(max(values),True)]
            assert min(values)<=f/(f-p)<=max(values)
            status='crosses'
        elif (fl>0 and pl>0) or (fh<0 and ph<0):status='same_sign'
        else:status='unresolved'
        row.update(crossing=status,mix_pct=roots[0],mix_pct_lo=roots[1],mix_pct_hi=roots[2])
        rows.append(row)
        if k==2:
            print(sensor,policy,'fields, cells, classes, patches, pixels, crossing',*(row[s] for s in SCHEMES),row['mix_pct'])
            for kind in ('parcel','pixel','class_pixel'):
                for omit in ('field','patch'):
                    sets=[{i:s for i,s in n.items() if i//unit!=j} for unit in ([1] if omit=='field' else [8]) for j in range(80//unit)]
                    outcomes=[]
                    for subset in sets:
                        v=weights(subset,kind)
                        value=scalar(v,d);b=scalar(v,r)
                        outcomes.append((value-b,value+b))
                    pos=sum(a>0 for a,b in outcomes)
                    neg=sum(b<0 for a,b in outcomes)
                    deletion.append(dict(**key,weight=kind,omit=omit,scored_variants=len(sets),
                               change_lower=bound(min(a for a,b in outcomes),False),
                               change_upper=bound(max(b for a,b in outcomes),True),
                               positive=pos,negative=neg,unresolved=len(sets)-pos-neg))
    save(folder/'weights.csv',rows)
    save(folder/'omit.csv',deletion)
    save(folder/'sizes.csv',sizes)

if __name__=='__main__':
    assert __debug__
    stats(Path(sys.argv[1]))
