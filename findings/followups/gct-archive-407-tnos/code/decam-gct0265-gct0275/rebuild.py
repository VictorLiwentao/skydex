"""In a scratch copy download only successful DECam images and sky references and check file hashes."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import requests,json,hashlib,io
import pandas as pd,numpy as np
from astropy.io import fits
from astropy.wcs import WCS
d=pd.read_csv('exposures.csv').set_index('key')
m=pd.read_csv('measurements.csv')
Path('tiles').mkdir(exist_ok=True)
def download(item):
 uri,expected=item['url'],item['sha']
 if 'file' in item and Path(item['file']).is_file():
  assert hashlib.sha256(Path(item['file']).read_bytes()).hexdigest()==expected
  return
 resp=requests.get(uri,timeout=120);resp.raise_for_status()
 data=resp.content
 assert hashlib.sha256(data).hexdigest()==expected,uri
 if 'file' in item:Path(item['file']).write_bytes(data);return
 r=d.loc[item['key']]
 with fits.open(io.BytesIO(data)) as h:
  w=WCS(h[1].header);p=np.array([r.ra,r.de])
  x,y=w.all_world2pix([p],0)[0]
  im=h[1].data.astype('f4');ny,nx=im.shape
  i,j=np.rint([x,y]).astype(int)
  i=max(100,min(i,nx-101));j=max(100,min(j,ny-101))
  D=w.all_world2pix(p+np.eye(2)/[3600*np.cos(np.radians(r.de)),3600],0)-[x,y]
  meta=dict(uri=uri,sha256=expected,fwhm=h[1].header.get('FWHM',h[0].header.get('FWHM',4.)))
  np.savez_compressed(Path('tiles')/(r.obj+'-'+r.name+'.npz'),cut=im[j-100:j+101,i-100:i+101],center=[x-i+100,y-j+100],D=D,meta=json.dumps(meta))
items=[dict(key=r.key,url=r.url,sha=r.sha256) for r in m[m.src=='DECam'].itertuples()]+[json.loads(x) for x in Path('sources.txt').read_text().splitlines()]
with ThreadPoolExecutor(2) as e:list(e.map(download,items))
