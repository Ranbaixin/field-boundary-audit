"""Derive risks and boundary contrasts from the anonymous integer totals."""
import csv,sys,math,itertools,io
from pathlib import Path
from collections import defaultdict, Counter
from fractions import Fraction as F

GROUPS=('A','B','C','AB','BC')
NAMES=('optical','radar','optical_same','optical_lag','radar_same','radar_lag')
def read(path):
    with path.open(newline='') as f:return list(csv.DictReader(f))

def save(path,rows):
    buffer=io.StringIO()
    writer=csv.DictWriter(buffer,fieldnames=list(rows[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    b=buffer.getvalue().encode('utf8')
    if path.exists():assert path.read_bytes()==b,path.name
    else:
        with path.open('xb') as f:f.write(b)
    print(path.name,len(rows))

def fmt(x):
    return format(100*float(x),'.10f')

def groups(own):
    roles=['A' if j==own else 'B' if j//5==own//5 else 'C' for j in range(10)]
    return [[j for j,c in enumerate(roles) if c in key] for key in GROUPS]

def libraries(own,bank,k,m):
    parts=groups(own)[GROUPS.index(bank)] if bank in GROUPS else [int(bank[1:])]
    first=4*len(parts)
    return math.comb(first,k)*math.comb(first-int(own in parts),k)*m**(2*k)

def reductions(path):
    meta={}
    for row in read(path/'joint.csv'):
        i=int(row['parcel'])
        n=int(row['n'])
        assert (i//8,i//40,1+i//4%2)==tuple(int(row[c]) for c in ('patch','tile','label'))
        assert sum(int(row[c]) for c in ('ww','wc','cw','cc'))==n
        assert n==meta.setdefault(i,n)
    assert sorted(meta)==list(range(80))
    values={}
    for r in read(path/'counts.csv'):
        i=int(r['parcel']); k=int(r['k']); policy=r['policy']
        a=r['bank']; m={'eight':8,'center':1}[policy]
        d=libraries(i//8,a,k,m)
        err=int(r['twice_loss']);tied=int(r['tied'])
        assert int(r['libraries'])==d and 0<=tied<=err<=2*d*meta[i]-tied
        key=(r['mode'],policy,k,i,a)
        assert key not in values
        values[key]=(F(err,2*d*meta[i]),F(tied,d*meta[i]))
    assert len(values)==6*2*2*80*15
    return meta,values

def combine(meta,assigned,indices,scheme):
    def mean(j,ids,pixel):
        w=[meta[i] if pixel else 1 for i in ids]
        return sum(a*assigned[i][j] for a,i in zip(w,ids))/sum(w)
    if scheme=='class_pixel':
        classes=[[i for i in indices if i//4%2==c] for c in (0,1)]
        return [sum(mean(j,ids,True) for ids in classes)/2 for j in range(10)]
    return [mean(j,indices,scheme=='pixel') for j in range(10)]

def groups_for_rows():
    yield 'all',list(range(80))
    for k in range(2):yield 'tile'+str(k),list(range(40*k,40*(k+1)))
    for k in range(10):yield 'patch'+str(k),list(range(k*8,k*8+8))
    for k in range(10):yield 'drop'+str(k),[i for i in range(80) if i//8!=k]

def stats(path):
    meta,values=reductions(path)
    summary=[];sensitivity=[];sample=[]
    for mode,policy,k,design in itertools.product(NAMES,('eight','center'),(1,2),('pool','one_patch')):
        per=[]
        for i in range(80):
            get=lambda bank:values[mode,policy,k,i,bank]
            mix=[]
            for bank,which in zip(GROUPS,groups(i//8)):
                single=tuple(sum(get('P'+str(j))[c] for j in which)/len(which) for c in (0,1))
                if bank=='A':assert get(bank)==single
                mix.append(get(bank) if design=='pool' else single)
            per.append([x[0] for x in mix]+[x[1] for x in mix])
        for label,indices in groups_for_rows():
            if label.startswith(('drop','patch')) and (mode not in ('optical','radar') or policy!='eight' or design!='pool'):continue
            for w in ('parcel','pixel','class_pixel'):
                v=combine(meta,per,indices,w)
                a,b,c,ab,bc=v[:5]
                broad=c-ab; narrow=bc-a
                shift=narrow-broad
                assert shift==ab-a+bc-c
                key=dict(mode=mode,policy=policy,k=k,design=design,targets=label,weight=w)
                if label.startswith(('drop','patch')):
                    sensitivity.append(dict(**key,broad=fmt(broad),narrow=fmt(narrow),change=fmt(shift)))
                    continue
                result=dict(**key,**{s:fmt(x) for s,x in zip(GROUPS,v)},broad=fmt(broad),narrow=fmt(narrow),change=fmt(shift),
                            local_part=fmt(ab-a),outside_part=fmt(bc-c),across_tiles=fmt(c-b),
                            tie_bound_change=fmt(sum(v[i+5] for i in (0,2,3,4))/2))
                summary.append(result)
                if label=='all' and policy=='eight' and design=='pool' and k==2:
                    print(mode,w,'broad/narrow/change',*(result[c] for c in ('broad','narrow','change')))
    for k in (1,2):
        for bank,which in zip(GROUPS,groups(0)):
            sizes=[math.comb(4,k)*math.comb(4-int(j==0),k) for j in which]
            all_d=libraries(0,bank,k,1)
            sample.append(dict(bank=bank,k=k,patches=len(which),field_sets=all_d,one_patch_sets=sum(sizes),same_patch_pct=fmt(F(sum(sizes),all_d))))
    save(path/'summary.csv',summary)
    save(path/'targets.csv',sensitivity)
    save(path/'coverage.csv',sample)

if __name__=='__main__':
    assert __debug__
    stats(Path(sys.argv[1]))
