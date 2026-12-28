"""Known candidate list plus 64 prespecified perturbations on the radar stack."""
import sys,ctypes,time,resource
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit import setup,np,matrices,GROUPS,save
from sample import order
from fit import denom
from tables import read

def calculate(folder,split,fs,images,lib):
    start=time.monotonic()
    count=ctypes.CDLL(str(Path(lib).resolve())).count_errors
    t=ctypes.c_int
    p=np.ctypeslib.ndpointer(dtype=np.int64,flags='C_CONTIGUOUS')
    count.argtypes=[t,t,t,t,p,p,p]
    count.restype=None
    matrices_x,original,_=matrices(fs,images,'radar')
    expected={(int(r['parcel']),int(r['k']),r['bank']):int(r['twice_loss'])
            for r in read(folder/'counts.csv') if r['mode']=='radar' and r['policy']=='eight' and r['bank'] in GROUPS}
    rows=[]
    for panel in range(65):
        if panel==0:
            y=original
        else:
            chosen=[]
            for g,x in zip(fs,matrices_x):
                rank=sorted(range(len(x)),key=lambda j:order('panel',panel,g.uid,int(g.where[j])))[:8]
                chosen.append(x[rank])
            y=np.stack(chosen)
        y=np.ascontiguousarray(y)
        assert y.shape==(80,8,8)
        for g in fs:
            output=np.empty((15,2,2),np.int64)
            x=np.ascontiguousarray(matrices_x[g.parcel])
            count(len(x),8,8,g.parcel,x,y,output)
            for k in (1,2):
                row=dict(panel=panel,parcel=g.parcel,k=k)
                for j,bank in enumerate(GROUPS):
                    twice=int(output[j,k-1,0])
                    assert 0<=twice<=2*denom(g,j,k,8)*len(x)
                    if panel==0:assert twice==expected.pop((g.parcel,k,bank))
                    row[bank]=twice
                rows.append(row)
        if panel%4==0:print(split,panel,'elapsed',round(time.monotonic()-start,2))
    assert not expected
    save(folder/'panel_counts.csv',rows)
    print('rss_kib',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)

if __name__=='__main__':
    assert __debug__
    sources,out,split,lib=sys.argv[1:]
    calculate(Path(out),split,*setup(Path(sources),Path(out),split),lib)
