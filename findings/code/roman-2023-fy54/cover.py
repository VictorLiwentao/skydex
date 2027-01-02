from pathlib import Path
import pandas as pd,numpy as np
import hashlib,json,io,time,re,requests
import pyarrow.parquet as pq
from datetime import datetime,timezone
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
from astropy.time import Time
cats=Path('cats');cats.mkdir(exist_ok=True)
base='https://mast.stsci.edu/search/roman_wfi/api/v0.1/retrieve_product'
bands=['f213','f062','f106','f129','f158','f184','f087']
def filename(det,dith,band='f106'):
    return 'r010200300100100'+str(bands.index(band)+1)+'001_000'+str(dith)+'_wfi%02d_'%det+band
def now():return datetime.now(timezone.utc).isoformat(timespec='seconds')
def get(det,dith,band='f106'):
    fn=filename(det,dith,band)
    out=cats/(fn+'.npz')
    if out.exists():return out
    if Path('HALT').exists():raise SystemExit
    time.sleep(.85)
    z=requests.get(base,params={'product_name':fn+'_cat.parquet'},timeout=(15,70))
    if z.status_code in [401,403,429]:
        Path('HALT').touch();raise SystemExit(z.status_code)
    if z.status_code!=200:print(now(),fn,z.status_code,flush=True);return
    table=pq.read_table(io.BytesIO(z.content),use_threads=False)
    mm={k.decode():v.decode() for k,v in table.schema.metadata.items() if k.startswith(b'roman.meta.exposure') or k.startswith(b'roman.meta.ephemeris') or k.startswith(b'roman.meta.wcsinfo')}
    columns='label x_psf y_psf ra_psf dec_psf psf_flux psf_flux_err psf_flags psf_gof is_extended nn_distance x_centroid y_centroid fwhm aper02_flux aper02_flux_err aper04_flux aper04_flux_err kron_flux kron_flux_err image_flags warning_flags'.split()
    data=table.select(columns).to_pandas().to_records(index=False)
    assert not data.dtype.hasobject
    np.savez_compressed(out,data=data)
    out.with_suffix('.json').write_text(json.dumps(mm,indent=2))
    with open('catalogue-receipts.jsonl','a') as f:
        print(json.dumps(dict(t=now(),product=fn+'_cat.parquet',sha256=hashlib.sha256(z.content).hexdigest(),size=len(z.content))),file=f)
    print(now(),fn,len(data),flush=True)
    return out
def geometry(path):
    d=pd.DataFrame.from_records(np.load(path)['data'])
    xy=d[['x_psf','y_psf']].to_numpy();sky=d[['ra_psf','dec_psf']].to_numpy()
    p=np.all(np.isfinite(xy),1)&np.all(np.isfinite(sky),1)
    u,v=((xy[p]-2044.)/2044).T
    basis=lambda x,y:np.stack([x**j*y**(k-j) for k in range(5) for j in range(k+1)],axis=-1)
    A=basis(u,v)
    B=sky[p]
    f=np.linalg.lstsq(A,B,rcond=None)[0]
    rms=np.median(np.linalg.norm(A@f-B,axis=1))*3600
    xx=np.array([-1.,1.,1.,-1.])
    yy=np.array([-1.,-1.,1.,1.])
    edge=basis(xx,yy)@f
    n=path.stem
    return dict(name=n,det=int(n[-7:-5]),dith=int(n[-12]),band=n[-4:],plate=rms,
                **{a+str(i):val for i,row in enumerate(edge) for a,val in zip(['r','d'],row)})
def save():
    pd.DataFrame([geometry(f) for f in cats.glob('*.npz')]).to_csv('footprints.csv',index=False)
