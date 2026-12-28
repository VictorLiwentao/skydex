"""Optional rerun of the 2014 subtraction test from the archived W84 camera chips."""
from analysis import *
from flex import diff,mad,fitsio
import requests,hashlib
from scipy.signal import fftconvolve
from scipy.ndimage import maximum_filter
def grid():
    u=np.arange(-12,13)*2.55
    x,y=np.meshgrid(u,u);k=np.hypot(x,y)>4
    return np.r_[[[0.,0.]],np.c_[x[k],y[k]]]
def get(r):
    return Path('cache')/(r.key+'-'+str(r.hdu)+'.fits')
def retrieve():
    Path('cache').mkdir(exist_ok=True)
    data=pd.read_csv('2014i.csv')
    sel={get(r).name for r in data.itertuples()}
    for msg in Path('chip-manifest.jsonl').read_text().splitlines():
        obs=json.loads(msg)
        if obs['file'] not in sel:continue
        p=Path('cache')/obs['file']
        if not p.exists():
            r=requests.get(obs['uri'],timeout=180)
            r.raise_for_status()
            p.write_bytes(r.content)
        if hashlib.sha256(p.read_bytes()).hexdigest()!=obs['sha256']:
            raise RuntimeError(f'Updated archive bytes at {p}')
def evaluate(r,save=False):
    ref=Path('cache')/(r.ref+'-'+str(int(r.refhdu))+'.fits')
    with fitsio.FITS(str(ref)) as f,fitsio.FITS(str(get(r))) as g:
        d,s,tpl,w,kernel,meta=diff(f,g,1,idx=1)
    assert meta['ratio_n']>=25
    xy=w.all_world2pix([[r.pra,r.pde]],0)[0]
    scale=[3600*np.cos(np.deg2rad(r.pde)),3600.]
    pp=w.all_pix2world([xy,xy+[1,0],xy+[0,1]],0)
    J=((pp[1:]-pp[0])*scale).T
    u,v=np.rint(xy).astype(int)
    i=max(0,u-640);j=max(0,v-640);box=np.s_[j:v+640,i:u+640]
    k=kernel[5:18,5:18];k=k-k.mean();im=d[box]
    y=fftconvolve(np.nan_to_num(im),k[::-1,::-1],mode='same')/(k*k).sum()
    y[maximum_filter(~np.isfinite(im),size=13)]=np.nan
    X,Y=(grid()@np.linalg.inv(J).T+xy-[i,j]).T
    good=(X>=15)&(Y>=15)&(X<im.shape[1]-15)&(Y<im.shape[0]-15)
    good[good]&=tpl[box][np.rint(Y[good]).astype(int),np.rint(X[good]).astype(int)]!=0.
    S=np.stack([map_coordinates(pic,[Y,X],order=1,cval=np.nan) for pic in [im,y]])
    S[:,~good]=np.nan
    base=np.nanmedian(S,axis=1);dev=np.nanmedian(abs(S-base[:,None]),axis=1)*1.482602
    if r.test=='2014i' and save:
        sy,sx=np.mgrid[-48:49,-48:49]
        imgs=np.stack([map_coordinates(pic[box],[Y[0]+sy,X[0]+sx],order=1,cval=np.nan) for pic in [d,s,tpl]])
        Path('winners').mkdir(exist_ok=True)
        np.savez_compressed(frame(r,'winners'),images=imgs,kernel=kernel,xy=xy,jac=J,std=dev,meta=json.dumps(meta,default=float))
    return (S-base[:,None])/dev[:,None]
if __name__=='__main__':
    retrieve()
    for label in ['2014i','alternate']:
        q=pd.read_csv(label+'.csv')
        orig=pd.read_csv(label+'-controls.csv').values[:,2:].T.reshape(len(q),2,-1)
        x=np.stack([evaluate(r,label=="2014i") for r in q.itertuples()])
        print(label,'maximum change',np.nanmax(abs(orig-x)))
        np.testing.assert_allclose(x,orig,rtol=.001,atol=.001,equal_nan=True)
    g=pd.read_csv('drold0.csv').drop_duplicates('source_id').dropna(subset=['pmra','pmdec'])
    d=pd.read_csv('2014i-ast.csv')
    for r in pd.read_csv('2014i.csv').itertuples():
        st=cent(r,np.load(frame(r,'winners')))
        st.update(zip(['ox','oy','oz'],sky(np.array([r.mjd]),['W84'])[1][0]))
        from types import SimpleNamespace
        ties=tie(SimpleNamespace(**st),g);assert ties[2]>=10
        pred=d[d.key==r.key].iloc[0]
        err=[(st['ra']-pred.ra)*3600*np.cos(np.deg2rad(st['dec']))-ties[3],(st['dec']-pred.dec)*3600-ties[4]]
        print(r.key,'ties',ties[2],'difference from reported centroid in mas',np.round(np.array(err)*1000,3))
        assert max(abs(np.array(err)))<.002
