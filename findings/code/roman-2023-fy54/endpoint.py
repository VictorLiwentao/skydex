"""Acquire independent first-last reads at fixed coordinates."""
from imgfile import fetch,now
from rawstamp import block
from pathlib import Path
import numpy as np,pandas as pd
import json,struct,re,ast
root=Path('raw');root.mkdir(exist_ok=True)
def head(fn):
    p=root/(fn+'.head')
    f=fn+'_uncal.asdf'
    if not p.exists():p.write_bytes(fetch(f,0,49152))
    b=p.read_bytes();k=b.index(b'\xd3BLK');u=b[:k].decode()
    shape=list(map(int,re.search(r'shape: \[([0-9, ]+)\]',u)[1].split(',')))
    assert shape==[15,4096,4096] and 'datatype: uint16' in u and 'byteorder: little' in u
    magic,sz,flg,compression,nmax,nused,nbytes,md5=struct.unpack('>4sHI4sQQQ16s',b[k:k+54])
    assert sz==48 and compression.startswith(b'lz4') and nbytes==2*np.prod(shape)
    assert f'filename: {f}' in u
    x=u.split('read_pattern:\n')[-1].split('start_time:')[0]
    reads=[ast.literal_eval(a) for a in re.findall(r'- (\[.*?\])',x)]
    assert reads[0]==[1] and reads[-1]==[97] and len(reads)==15
    assert 'ma_table_name: IM_307_16' in u
    return (k+54,nused,nbytes)
def run():
    q=pd.read_csv('predictions/frozen.csv')
    failed=0
    for i in [2,4,1,3,6,5,0]:
        fn=q.exp.iloc[i];x=1213;y=1704;w=58
        try:
            meta=head(fn)
            for j in [0,14]:
                out=root/(fn+'.'+str(j)+'.npy')
                if out.exists():continue
                a=block(fn+'_uncal.asdf',3+8*j,*meta)
                z=a[y+4-3*512-w:y+4-3*512+w+1,x+4-w:x+4+w+1].copy()
                assert z.shape==(117,117)
                np.save(out,z)
                print(now(),fn,'raw',j,flush=True)
            failed=0
        except IOError as exc:
            print(now(),fn,'error',repr(exc),flush=True)
            failed+=1
            if failed>=2 or any(key in str(exc) for key in ['401','403','429']):return
if __name__=='__main__':run()
