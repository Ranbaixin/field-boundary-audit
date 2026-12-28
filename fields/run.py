"""Read-only aggregate verification by default. Download data only on explicit request."""
import argparse,os,subprocess,sys,tempfile,shutil
from pathlib import Path
DIR=Path(__file__).resolve().parent
sys.path.insert(0,str(DIR))
from archive import digest,fetch,ranges_table,TOTAL
import tables,full_tables,weight,panel_tables

def check_file(path,want):
    assert path.is_file() and not path.is_symlink(),path
    assert digest(path.read_bytes())==want,path

def integrity():
    assert __debug__
    sha=DIR/'SHA256SUMS'
    known=set()
    for line in sha.read_text().splitlines():
        val,name=line.split('  ')
        assert not Path(name).is_absolute() and '..' not in Path(name).parts
        assert name not in known
        check_file(DIR/name,val)
        known.add(name)
    print('verified package entries',len(known))
    log=ranges_table('stages.csv')+ranges_table('addendum.csv')
    assert len(log)==7 and [x['utc'] for x in log]==sorted(x['utc'] for x in log)
    assert [x['checkpoint'] for x in log]==['plan','format','main-frozen','hold-frozen','all-plan','weights-plan','panels-plan']
    for r in log:
        path=DIR/r['record']
        if path.suffix=='.sha256':
            path=DIR/'receipts'/r['record']
            for line in path.read_text().splitlines():
                val,name=line.split('  ')
                if name.startswith('portable/'):name=name[len('portable/'):]
                assert name in known
                check_file(DIR/name,val)
        check_file(path,r['sha256'])
    print('verified checkpoints',len(log))
    ranges=ranges_table('ranges.csv')
    assert len(ranges)==len(set(r['file'] for r in ranges))==46
    cursor=0
    for r in sorted(ranges,key=lambda r:int(r['offset'])):
        assert Path(r['file']).name==r['file']
        assert int(r['offset'])>=cursor and 1<=int(r['length'])<=4194304
        cursor=int(r['offset'])+int(r['length'])
        assert cursor<=TOTAL
    print('pinned bytes',sum(int(x['length']) for x in ranges))
    return ranges

def single(stage,*args):
    subprocess.run([sys.executable,'-IBu',DIR/stage,*args],check=True)

def compare(reference,actual):
    for f in sorted(reference.glob('*.csv')):
        copy=actual/f.name
        assert copy.read_bytes()==f.read_bytes(),copy
    assert sorted(p.name for p in actual.glob('*.csv'))==sorted(p.name for p in reference.glob('*.csv'))

def rebuild(args,ranges):
    root=args.inputs or args.fetch
    if root:
        root=root.resolve()
        if args.fetch:root.mkdir(parents=True,exist_ok=True)
    for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS',
                'VECLIB_MAXIMUM_THREADS','RAYON_NUM_THREADS'):
        os.environ[key]='1'
    with tempfile.TemporaryDirectory(prefix='pastis-replay-') as tmp:
        temp=Path(tmp)
        if root:
            for src in ('count','weighted') if args.all_pixels else ('count',):
                subprocess.run(['c++','-std=c++17','-O3','-fPIC','-shared','-Wall','-Wextra',DIR/(src+'.cpp'),'-o',temp/(src+'.so')],check=True)
        for split in ('main','hold'):
            reference=DIR/'results'/split
            actual=temp/split
            actual.mkdir()
            print('rebuilding',split,flush=True)
            if root:
                for r in ranges:
                    if r['stage'] in ('base',split):
                        if args.fetch:fetch(root,r)
                        check_file(root/r['file'],r['sha256'])
                if split=='main':
                    single('identity.py',root,temp)
                    assert (temp/'identity.csv').read_bytes()==(DIR/'results/identity.csv').read_bytes()
                single('fit.py',root,actual,split,temp/'count.so')
                single('crosscheck.py',root,actual,split)
                if args.all_pixels:single('wide.py',root,actual,split,temp/'weighted.so')
                if args.panels:single('panels.py',root,actual,split,temp/'count.so')
            else:
                for c in ('support','geometry','calendar','joint','counts'):
                    shutil.copyfile(reference/(c+'.csv'),actual/(c+'.csv'))
            if not args.all_pixels:
                shutil.copyfile(reference/'uniform_counts.csv',actual/'uniform_counts.csv')
            if not args.panels:
                shutil.copyfile(reference/'panel_counts.csv',actual/'panel_counts.csv')
            tables.stats(actual)
            full_tables.stats(actual)
            weight.stats(actual)
            panel_tables.stats(actual)
            compare(reference,actual)
        print('verified both geographic pairs')
        print('source reconstruction',bool(root),'all-pixel source reconstruction',bool(args.all_pixels),'panel source reconstruction',bool(args.panels))

if __name__=='__main__':
    if not __debug__:raise SystemExit('Run with assertions enabled.')
    p=argparse.ArgumentParser(description=__doc__)
    q=p.add_mutually_exclusive_group()
    q.add_argument('--inputs',type=Path,help='verify cached byte ranges, reconstruct primary analysis and run independent checks')
    q.add_argument('--fetch',type=Path,help='download missing pinned byte ranges and run source reconstruction')
    p.add_argument('--all-pixels',action='store_true',help='also recompute all-pixel donor counts from inputs')
    p.add_argument('--panels',action='store_true',help='also reconstruct the 64 follow-up radar panels in each pair')
    args=p.parse_args()
    if (args.panels or args.all_pixels) and not(args.inputs or args.fetch):p.error('source directory required for source follow-ups')
    rebuild(args,integrity())
