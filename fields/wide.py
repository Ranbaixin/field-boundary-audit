"""All available donor pixels with exact integral weights and deterministic TV bounds."""
from pathlib import Path
import sys,ctypes,itertools,math,time,resource
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit import setup,matrices,np,save,GROUPS
from fit import denom
from tables import read
M=2**23

def count(lib):
    func=ctypes.CDLL(str(Path(lib).resolve())).weighted
    ptr=np.ctypeslib.ndpointer(dtype=np.int64,flags='C_CONTIGUOUS')
    result_ptr=np.ctypeslib.ndpointer(dtype=np.uint64,flags='C_CONTIGUOUS')
    func.argtypes=[ctypes.c_int]*3+[ptr,ptr,ptr,result_ptr]
    func.restype=None
    def run(t,x,y,sizes):
        n,d=x.shape
        assert y.shape==(sum(sizes),d) and len(sizes)==80
        assert max(int(np.abs(x).max()),int(np.abs(y).max()))**2*4*d<2**63
        out=np.empty((5,2,2,2),dtype=np.uint64)
        func(n,d,t,np.ascontiguousarray(x),np.ascontiguousarray(y),np.asarray(sizes,dtype=np.int64),out)
        a=out.astype(object)
        return a[:,:,:,0]+(a[:,:,:,1]<<64)
    return run

def toy(run):
    sizes=[1+((j*7)%5) for j in range(80)]
    arrays=[np.array([[(i+j)%3,(i*j+2)%5] for i in range(n)],dtype=np.int64) for j,n in enumerate(sizes)]
    X=np.array([[1,1],[1,2],[0,3],[2,1]],dtype=np.int64)
    result=run(0,X,np.concatenate(arrays),sizes)
    def vectors(q,fields,k):
        for group in itertools.combinations(fields,k):
            for choices in itertools.product(*(range(sizes[j]) for j in group)):
                v=list(zip(group,choices))
                weight=math.prod(M//sizes[j]+int(i<M%sizes[j]) for j,i in v)
                nearest=min(int(np.sum((q-arrays[j][i])**2)) for j,i in v)
                yield weight,nearest
    for k in (1,2):
        a=b=0
        for q in X:
            right=list(vectors(q,[1,2,3],k))
            for w,d in vectors(q,[4,5,6,7],k):
                for weight,good in right:
                    a+=w*weight*(int(d<good)*2+int(d==good))
                    b+=w*weight*int(d==good)
        assert [a,b]==result[0,k-1].tolist()
    print('unequal field direct enumeration passed')

def process(folder,split,fs,images,run):
    start=time.monotonic()
    rows=[]
    ref={(r['mode'],int(r['parcel']),r['bank'],int(r['k'])):r for r in read(folder/'counts.csv')
         if r['bank'] in GROUPS and r['mode'] in ('optical','radar') and r['policy']=='eight'}
    for mode in ('optical','radar'):
        x,y,_=matrices(fs,images,mode)
        broad=np.concatenate(x)
        limited=y.reshape(-1,y.shape[-1])
        sizes=[len(a) for a in x]
        for g in fs:
            i=g.parcel
            if i%10==0:print(split,mode,i,'elapsed',round(time.monotonic()-start,2))
            capped=run(i,x[i],limited,[8]*80)
            all_pixels=run(i,x[i],broad,sizes)
            for bank,key in enumerate(GROUPS):
                for k in (1,2):
                    original=ref.pop((mode,i,key,k))
                    scale=(M//8)**(2*k)
                    assert capped[bank,k-1].tolist()==[scale*int(original[s]) for s in ('twice_loss','tied')]
                    total=denom(g,bank,k,M)
                    err,ties=all_pixels[bank,k-1].tolist()
                    assert 0<=ties<=err<=2*total*sizes[i]-ties and 2*total*sizes[i]<2**128
                    rows.append(dict(parcel=i,mode=mode,bank=key,k=k,libraries=total,twice_loss=err,tied=ties))
    assert not ref
    save(folder/'uniform_counts.csv',rows)
    print('elapsed',round(time.monotonic()-start,2),'rss_kib',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)

if __name__=='__main__':
    assert __debug__
    inputs,out,split,lib=sys.argv[1:]
    run=count(lib)
    toy(run)
    process(Path(out),split,*setup(Path(inputs),Path(out),split),run)
