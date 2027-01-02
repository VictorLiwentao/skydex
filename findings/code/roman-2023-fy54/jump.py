"""Access Roman public level 2 per-resultant jump flags. Coordinates validated against DQ."""
from imgfile import *
import hashlib,struct
target=Path('jumps');target.mkdir(exist_ok=True)
def readblock(b):
 magic,sz,flags,comp,allocated,used,total,digest=struct.unpack('>4sHI4sQQQ16s',b[:54])
 assert magic==b'\xd3BLK' and sz==48 and flags==0 and comp==b'lz4\0'
 assert used==allocated and 0<used<len(b)-54 and total%6==0
 chunk=4194304
 vals,idx=decode(b,54,[min(chunk,total-i) for i in range(0,total,chunk)])
 assert idx==used+54 and hashlib.md5(b[54:54+used],usedforsecurity=False).digest()==digest
 return np.frombuffer(vals,'<i2').reshape(-1,3)
def draw(prod):
 fpath=meta/(prod+'.footer')
 key=(prod+'_cal.asdf')
 b=fetch(key,-1_650_000)
 if not fpath.exists():fpath.write_bytes(b[-512:])
 # Locate the single final block, with uncompressed dimensions verified below.
 offsets=desc(prod);assert len(offsets)==17
 j=b.rfind(b'\xd3BLK')
 if j>=0:return readblock(b[j:])
 # Longer jumps list in high-particle observations.
 hdr=fetch(key,-3_100_000)
 j=hdr.rfind(b'\xd3BLK')
 assert j>=0
 return readblock(hdr[j:])
