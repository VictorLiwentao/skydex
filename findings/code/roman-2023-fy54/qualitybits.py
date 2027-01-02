"""Public Roman ASDF image quality bits around supplemental ramp checks.
Strict range access, uncompressed dimensions and LZ4/ASDF checksums."""
from imgfile import *
import pandas as pd
def paired(prod):
 offs=desc(prod);lo,mid,hi=offs[10:13]
 packet=fetch(prod+'_cal.asdf',lo,hi)
 planes=[]
 for pre,post in ((0,mid-lo),(mid-lo,hi-lo)):
  raw=packet[pre:post]
  magic,H,flags,comp,nmax,nused,nbytes,md5=struct.unpack('>4sHI4sQQQ16s',raw[:54])
  assert magic==b'\xd3BLK' and H==48 and comp.startswith(b'lz4') and nbytes==4*4088*4088 and nused==len(raw)-54
  z,end=decode(raw,54,limits(4194304,nbytes)[0])
  assert end==len(raw) and hashlib.md5(raw[54:],usedforsecurity=False).digest()==md5
  planes.append(np.frombuffer(z,'<u4').reshape(4088,4088))
 return planes
