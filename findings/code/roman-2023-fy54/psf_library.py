"""Get public CRDS ePSFs used for WFI 1020 in December 2026. Context roman_0105.pmap."""
from pathlib import Path
import requests,os,sys,re,hashlib,struct,json,time,ast
import numpy as np,pandas as pd
from scipy.ndimage import map_coordinates,spline_filter
p=Path('crds');p.mkdir(exist_ok=True)
path='https://roman-crds.stsci.edu/unchecked_get/'
def record(d):
 with open(p/'psflog.jsonl','a') as o:print(json.dumps(dict(t=time.time(),**d)),file=o)
def mapping():
 f='roman_wfi_epsf_0006.rmap'
 if not (p/f).exists():
  r=requests.get(path+'mappings/roman/'+f,timeout=45);r.raise_for_status();(p/f).write_bytes(r.content)
 t=(p/f).read_text()
 m=re.findall(r"\('(WFI\d+)', '(F\d+)'\) : UseAfter\(\{\s*'[0-9 :-]+' : '(roman_wfi_epsf_\d+[.]asdf)'",t)
 q={(det,band):filename for det,band,filename in m}
 assert len(q)>=140,len(q)
 return q
def retrieve(det,band):
 f=mapping()[det,band]
 d=p/(det+'-'+band+'.npz')
 if d.exists():return
 url=path+'references/roman/'+f
 maxb=14_090_000
 time.sleep(1.)
 with requests.get(url,headers={'Range':f'bytes=0-{maxb-1}'},stream=True,timeout=(12,90)) as r:
  if r.status_code==429:raise SystemExit
  r.raise_for_status()
  b=r.raw.read(maxb)
 idx=b.index(b'\xd3BLK')
 txt=b[:idx].decode()
 assert f'detector: {det}' in txt and f'optical_element: {band}' in txt
 assert 'oversample: 4' in txt and 'shape: [1, 3, 9, 361, 361]' in txt
 xb,yb=[np.array(ast.literal_eval(re.search(u+r': (\[.*?\])',txt)[1])) for u in ('pixel_x','pixel_y')]
 assert np.allclose(xb,[4.,2047.5,4091.]*3)
 assert np.allclose(yb,np.repeat([4.,2047.5,4091.],3))
 magic,sz,fl,compress,alloc,used,n,check=struct.unpack('>4sHI4sQQQ16s',b[idx:idx+54])
 assert sz==48 and fl==0 and n==used==3*9*361*361*4 and compress==bytes(4)
 raw=b[idx+54:idx+54+n];assert len(raw)==n
 assert check==hashlib.md5(raw,usedforsecurity=False).digest()
 a=np.frombuffer(raw,'<f4').reshape(3,3,3,361,361)
 m=a[:,:,:,180-48:180+49,180-48:180+49].copy()
 np.savez_compressed(d,header=txt,psf=m)
 record(dict(det=det,band=band,source=f,bytes=maxb,sha256=hashlib.sha256(b).hexdigest(),full_psf_md5=check.hex(),peak=[float(a[i].max()) for i in range(3)]))
 print(f,d.name,'max',a.max(),'diff',abs(m[0]-m[1]).max(),flush=True)
