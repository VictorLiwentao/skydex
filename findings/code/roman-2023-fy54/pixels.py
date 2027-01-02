"""Read target SCI, DQ and jump data, then the two preceding exposures."""
from cover import *
import sys,os
from imgfile import fetch,strip,desc
from jump import draw
from qualitybits import paired
loc=Path('images');loc.mkdir(exist_ok=True)
env=Path('raw');env.mkdir(exist_ok=True)
def acquire(fn,kind):
    x,y=1213,1704
    out=loc/(fn+'-'+kind+'.npz')
    if out.exists():return
    if kind=='sci':
        a,y0=strip(fn,y,h=68)
        assert 45<=y-y0<=len(a)-46
        np.savez_compressed(out,data=a,origin=y0)
    if kind=='prior':
        a,y0=strip(fn,y,h=35)
        np.savez_compressed(out,data=a[y-y0-35:y-y0+36,x-35:x+36].copy(),origin=y-35)
    if kind=='dq':
        a,b=paired(fn)
        np.savez_compressed(out,dq=a[y-58:y+59,x-58:x+59].copy(),dq2=b[y-58:y+59,x-58:x+59].copy(),x0=x-58,y0=y-58)
    if kind=='jump':
        q=draw(fn)
        np.savez_compressed(out,jumps=q[(abs(q[:,1]-y)<=58)&(abs(q[:,2]-x)<=58)])
    if kind=='head':
        h=fetch(fn+'_cal.asdf',0,196608)
        metadata=h[:h.index(b'\xd3BLK')].decode()
        assert 'instrument:' in metadata
        np.savez_compressed(out,yaml=metadata)
    print(now(),fn,kind,flush=True)
def before(fn):
    n=bands.index(fn[-4:])
    return [fn.replace('_0002_','_0001_')]+([filename(17,4,bands[n-1])] if n else [])
def run(kinds):
    files=pd.read_csv('predictions/frozen.csv').exp.values
    items=[]
    for k in kinds:
        for i in [2,4,1,3,6,5,0]:
            z=files[i]
            if k=='prior':items.extend([(f,'prior') for f in before(z)])
            else:items.append((z,k))
    failed=0
    for fn,k in items:
        if Path('HALT').exists():raise SystemExit
        try:acquire(fn,k);failed=0
        except IOError as e:
            print(now(),fn,k,'failure',repr(e),flush=True)
            failed+=1
            if failed>=2 or any(c in str(e) for c in ('401','403','429')):break
if __name__=='__main__':run(sys.argv[1:])
