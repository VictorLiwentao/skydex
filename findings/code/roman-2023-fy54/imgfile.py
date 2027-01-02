"""Range access to the public Roman WFI L2 ASDF calibrated detector plane.
For rapid search assume the release-1.2 header layout, enforcing the block size
and unique framing of a sequence of 4 MiB LZ4 blocks. Verify header, quality
masks and all finalists separately. Compression positions are exact.
"""
import numpy as np,requests,hashlib,pathlib,re,time,struct,ctypes,json,os
from pathlib import Path
from datetime import datetime,timezone
root=Path('pixel');root.mkdir(exist_ok=True)
meta=Path('header');meta.mkdir(exist_ok=True)
base='https://mast.stsci.edu/search/roman_wfi/api/v0.1/retrieve_product'
LZ=ctypes.CDLL('liblz4.so.1').LZ4_decompress_safe
LZ.argtypes=[ctypes.c_char_p,ctypes.c_char_p,ctypes.c_int,ctypes.c_int]
LZ.restype=ctypes.c_int
def now():return datetime.now(timezone.utc).isoformat(timespec='seconds')
def log(d):
 with open('imgreceipts.jsonl','a') as o:print(json.dumps(dict(t=now(),**d)),file=o)
def fetch(file,lo,hi=None):
 if Path('HALT').exists() or Path('HALT-IMG').exists():raise SystemExit
 hdr=f'bytes={lo}-{hi-1}' if hi else f'bytes={lo}'
 state={'file':file,'range':hdr}
 start=time.monotonic()
 time.sleep(.75)
 try:
  with requests.get(base,params={'product_name':file},headers={'Range':hdr},stream=True,timeout=(10,80)) as req:
   state.update(status=req.status_code)
   if req.status_code==429:
    Path('HALT-IMG').touch();raise IOError('429')
   if req.status_code!=206:
    if req.status_code==503:time.sleep(4.)
    raise IOError(str(req.status_code))
   l,h,n=map(int,re.fullmatch(r'bytes (\d+)-(\d+)/(\d+)',req.headers['Content-Range']).groups())
   assert l==(lo if lo>=0 else n+lo) and h+1==(hi if hi else n) and h-l<25_000_000
   b=req.content;assert len(b)==h+1-l
  state.update(size=n,nbytes=len(b),sha256=hashlib.sha256(b).hexdigest(),duration=round(time.monotonic()-start,2))
  log(state)
  return b
 except Exception as e:
  state.update(error=str(e)[:170]);log(state);raise
def desc(prod):
 file=prod+'_cal.asdf'
 f=meta/(prod+'.footer')
 if not f.exists():f.write_bytes(fetch(file,-512))
 offsets=[int(v) for v in re.findall(br'- (\d+)',f.read_bytes().split(b'#ASDF BLOCK INDEX')[-1])]
 assert len(offsets)>=14
 return offsets

def limits(chunksize,uncompressed):
 lens=[min(chunksize,uncompressed-j) for j in range(0,uncompressed,chunksize)]
 return lens,np.array([n+n//255+16+8 for n in lens])
def decode(b,idx,lens):
 blocks=[]
 for m in lens:
  n=struct.unpack('>I',b[idx:idx+4])[0]
  un=struct.unpack('<I',b[idx+4:idx+8])[0]
  assert un==m and n>4 and idx+n+4<=len(b)
  dst=ctypes.create_string_buffer(m)
  assert LZ(b[idx+8:idx+4+n],dst,n-4,m)==m
  blocks.append(dst.raw)
  idx+=4+n
 return b''.join(blocks),idx
def chunks(prod,j,k,offs=None,idx=9,dtype='<f4',limit=4194304):
 offs=offs if offs is not None else desc(prod)
 lo,hi=offs[idx:idx+2]
 dt=np.dtype(dtype);npx=4088
 lens,sizes=limits(limit,npx*npx*dt.itemsize)
 used=hi-lo-54
 slack=sizes.sum()-used
 assert 0<=slack<.4*limit,(prod,idx,j,k,slack)
 laststart=int(sizes[:j].sum());start=max(0,int(laststart-slack));stop=min(used,int(sizes[:k].sum()))
 assert 0<=start<stop<=used and 0<=j<k<=len(lens)
 file=prod+'_cal.asdf'
 b=fetch(file,lo+54+start,lo+54+stop)
 hits=[]
 for a in re.finditer(re.escape(struct.pack('<I',lens[j])),b[:laststart-start+8]):
  i=a.start()-4
  if i<0 or i>laststart-start:continue
  if j==0 and i!=0:continue
  try:
   z,end=decode(b,i,lens[j:k])
   if k==len(lens) and start+end!=used:continue
   if start+end<sizes[:k].sum()-slack:continue
   hits.append(z)
  except (ValueError,struct.error,AssertionError):continue
 assert len(hits)==1,(prod,j,k,len(hits))
 first_byte=sum(lens[:j]);width=npx*dt.itemsize
 y0=(first_byte+width-1)//width;y1=sum(lens[:k])//width
 return np.frombuffer(hits[0],dt,offset=y0*width-first_byte,count=(y1-y0)*npx).reshape(y1-y0,npx),y0
def strip(prod,y,h=26):
 row_width=4088*4;limit=4194304
 j=max(0,(y-h)*row_width//limit)
 k=min(16,((y+h+1)*row_width+limit-1)//limit)
 return chunks(prod,j,k)
