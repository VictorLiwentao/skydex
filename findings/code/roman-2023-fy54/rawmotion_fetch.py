from endpoint import block,head,Path,pd,np
from cover import now
from wfi_target import reference
store=Path('increments');store.mkdir(exist_ok=True)
def run(groups=(7,8,0,14)):
    fail=0
    for row in reference().sort_values('filter').itertuples():
        f=row.exp
        for j in groups:
            file=store/(f+'.'+str(j)+'.npy')
            if file.exists():continue
            if Path('HALT').exists() or Path('HALT-IMG').exists():raise SystemExit('stop flag')
            try:
                hd=head(f)
                data=block(f+'_uncal.asdf',3+8*j,*hd)
                assert data.shape==(512,4096)
                if j in [0,14]:
                    clip=np.load('raw/'+f+'.'+str(j)+'.npy')
                    assert np.array_equal(data[1704+4-1536-58:1704+4-1536+59,1213+4-58:1213+4+59],clip)
                np.save(file,data)
                print(now(),f,j,'ok',flush=True);fail=0
            except IOError as exc:
                print(now(),f,j,repr(exc)[:125],flush=True)
                fail+=1
                if fail>=2 or any(s in str(exc) for s in ['401','403','429']):return
if __name__=='__main__':run()
