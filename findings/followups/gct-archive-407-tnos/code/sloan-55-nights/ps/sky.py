from downps import *
from solar import *
# Repeat using the frozen same-filter reference selection.
q=pd.read_csv('ps/same-sky.csv')
# Freeze the successful subset even if a previously unavailable file appears.
q=q.merge(pd.read_csv('ps/offsky.csv')[['orig','ref']],on=['orig','ref'],validate='1:1')
Path('ps/warps').mkdir(exist_ok=True)
def group(g):
 v=g.iloc[0]; src=Path('ps/warps')/(v.shortname+'.npz')
 try:
  url='https://ps1images.stsci.edu'+v.filename
  ans=requests.get(url,timeout=52);ans.raise_for_status()
  with fits.open(io.BytesIO(ans.content),memmap=False) as hd:
   h=hd[1].header;w=WCS(h)
   for r in g.itertuples():
    x,y=w.all_world2pix([[r.pta,r.ptd]],0)[0];i,j=round(x),round(y);rad=171
    i0=max(0,i-rad);j0=max(0,j-rad)
    im=hd[1].section[j0:j+rad+1,i0:i+rad+1].astype('f4')
    if not im.size:continue
    meta=dict(x=x-i0,y=y-j0,i0=i0,j0=j0,exp=h['EXPTIME'],mid=h['MJD-OBS']+h['EXPTIME']/172800,sha=hashlib.sha256(ans.content).hexdigest())
    np.savez_compressed(Path('ps/warps')/(r.shortname+'.npz'),stamp=im,row=json.dumps(meta),hdr=w.to_header().tostring())
   print(v.filename,ans.status_code,len(g),flush=True)
 except Exception as e:print(str(e)[:95],flush=True)
with ThreadPoolExecutor(3) as pool:list(pool.map(group,[g for k,g in q.groupby('filename',sort=False)]))

for r in pd.read_csv('ps/offsky.csv').merge(q,on=['orig','ref']).itertuples():
 with np.load(Path('ps/warps')/(r.shortname+'.npz')) as file:
  assert json.loads(str(file['row']))['sha']==r.sha
