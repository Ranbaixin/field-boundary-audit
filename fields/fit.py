"""Rebuild exact field-level totals from the released image prefixes."""
from pathlib import Path
import itertools,os,sys,ctypes,math,resource,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit import NAMES,GROUPS,setup,matrices,np,save

def denom(target,g,k,m):
    n=(4,16,20,20,36)[g] if g<5 else 4
    reduced=g in (0,3) or g-5==target.patch
    return math.comb(n-int(reduced),k)*math.comb(n,k)*m**(2*k)

def run(lib,split,fs,images,path):
    start=time.monotonic()
    func=ctypes.CDLL(str(Path(lib).resolve())).count_errors
    i=ctypes.c_int
    p=np.ctypeslib.ndpointer(dtype=np.int64,flags='C_CONTIGUOUS')
    func.argtypes=[i,i,i,i,p,p,p]
    func.restype=None
    results=[]
    assert all((g.patch,g.label)==(g.parcel//8,1+(g.parcel//4)%2) for g in fs)
    for mode in NAMES:
        x,y,z=matrices(fs,images,mode)
        for a in [y,z]:
            a=np.ascontiguousarray(a)
            n,m,d=a.shape
            assert n==80 and m in (8,1)
            policy='eight' if m==8 else 'center'
            for g in fs:
                out=np.empty((15,2,2),dtype=np.int64)
                X=np.ascontiguousarray(x[g.parcel])
                assert X.shape==(len(g.where),d)
                func(len(X),d,m,g.parcel,X,a,out)
                for bank,j in enumerate(GROUPS+tuple('P'+str(h) for h in range(10))):
                    for k in [1,2]:
                        count=denom(g,bank,k,m)
                        error2,ties=map(int,out[bank,k-1])
                        assert 0<=ties<=error2<=2*count*len(X)-ties
                        results.append(dict(parcel=g.parcel,mode=mode,policy=policy,bank=j,k=k,
                                            libraries=count,twice_loss=error2,tied=ties))
            print(split,mode,policy,len(results),'elapsed',round(time.monotonic()-start,3))
    save(path/'counts.csv',results)
    print('rss_kib',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)

if __name__=='__main__':
    assert __debug__
    inputs,out,split,library=sys.argv[1:]
    args=setup(Path(inputs),Path(out),split)
    run(library,split,*args,Path(out))
