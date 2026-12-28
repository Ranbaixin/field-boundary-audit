"""A second calculation. Sweep farthest first, with opposite priorities for cross-class ties."""
import sys,time,resource,csv,itertools
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit import setup,NAMES,GROUPS,matrices,np
from tables import read,groups

def loss(z,wrong_n):
    """z[p, f, i] = distance from query p to candidate i on donor field f.
    The first wrong_n fields have the label opposite to that of the target.
    """
    nq,nf,m=z.shape
    flat=z.reshape(nq,nf*m)
    positions=np.arange(nf*m)
    separate=[]
    sorted_index=np.argsort(-flat,axis=1,kind='stable')
    earlier_in_field=np.argsort(np.argsort(-z,axis=2,kind='stable'),axis=2,kind='stable').reshape(nq,-1)
    for weak in (False,True):
        if weak:
            sorted_index=np.argsort(flat,axis=1,kind='stable')[:,::-1]
            earlier_in_field=m-1-np.argsort(np.argsort(z,axis=2,kind='stable'),axis=2,kind='stable').reshape(nq,-1)
        w=sorted_index<wrong_n*m
        previous_wrong=np.cumsum(w,axis=1)-w
        previous_right=positions-previous_wrong
        small=int((previous_right*w).sum())
        previously_on_same_field=np.take_along_axis(earlier_in_field,sorted_index,axis=1)
        options=np.where(w,previous_wrong,previous_right)-previously_on_same_field
        assert options.min()>=0
        good_pairs=np.cumsum(options*(~w),axis=1)
        large=int((good_pairs*options*w).sum())
        separate.append(np.array([small,large],dtype=np.int64))
        if not weak:
            sorted_d=np.take_along_axis(flat,sorted_index,axis=1)
            if not np.any((sorted_d[:,:-1]==sorted_d[:,1:]) & (w[:,:-1]!=w[:,1:])):
                separate.append(separate[0])
                break
    strict,weak=separate
    assert (weak>=strict).all()
    return np.stack([strict+weak,weak-strict],axis=1)

def simple(z,n,k):
    def bank(which):
        for f in itertools.combinations(which,k):
            for j in itertools.product(range(z.shape[2]),repeat=k):
                yield np.minimum.reduce([z[:,a,b] for a,b in zip(f,j)])
    left=np.array(list(bank(range(n))))
    right=np.array(list(bank(range(n,z.shape[1]))))
    difference=left[:,None]-right
    tied=int((difference==0).sum())
    return [int((difference<0).sum())*2+tied,tied]

def check(path,fs,images):
    start=time.monotonic()
    for e in range(20):
        z=np.arange(7*5*3,dtype=np.int64).reshape(7,5,3)
        z=(z**2+e*z)%(1+e)
        assert loss(z,2).tolist()==[simple(z,2,k) for k in (1,2)]
    ref={}
    for row in read(path/'counts.csv'):
        key=(int(row['parcel']),row['mode'],row['policy'],row['bank'],int(row['k']))
        assert key not in ref
        ref[key]=[int(row['twice_loss']),int(row['tied'])]
    records=0
    for mode in NAMES:
        x,y,z=matrices(fs,images,mode)
        for a,policy in ((y,'eight'),(z,'center')):
            n,m,d=a.shape
            all_rows=a.reshape(-1,d)
            parent=(all_rows**2).sum(1)
            for g in fs:
                X=x[g.parcel]
                D=((X**2).sum(1)[:,None]+parent-2*(X@all_rows.T)).reshape(len(X),n,m)
                assert D.min()>=0
                for name,which in zip(GROUPS+tuple('P'+str(j) for j in range(10)),
                                       groups(g.patch)+[[j] for j in range(10)]):
                    subset=[i for j in which for i in range(j*8,j*8+8) if i!=g.parcel]
                    wrong=[i for i in subset if fs[i].label!=g.label]
                    right=[i for i in subset if fs[i].label==g.label]
                    dist=D[:,wrong+right,:]
                    val=loss(dist,len(wrong))
                    if g.parcel==0 and name=='A' and policy=='eight':
                        assert val.tolist()==[simple(dist,len(wrong),k) for k in (1,2)]
                    for k in (1,2):
                        key=(g.parcel,mode,policy,name,k)
                        assert ref.pop(key)==val[k-1].tolist(),key
                        records+=1
            print('confirmed',mode,policy,records,'elapsed',round(time.monotonic()-start,3))
    assert not ref and records==28800
    print('independent integer counts',records*2,'rss_kib',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)

if __name__=='__main__':
    assert __debug__
    inputs,out,split=sys.argv[1:]
    fs,images=setup(Path(inputs),Path(out),split)
    check(Path(out),fs,images)
