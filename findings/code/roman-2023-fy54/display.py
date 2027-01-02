"""Render one true Roman exposure per frame at a common sky scale. Source counts only."""
from expand import expand
expand()
from wfi_target import *
from scipy.ndimage import gaussian_filter
from PIL import Image
from astropy.time import Time
from pathlib import Path
import sys
def render(directory,fov=6.2,sigma=.7,test=False):
    plates=pd.read_csv('stamps/plates.csv',float_precision='round_trip')
    w=reference().iloc[1:].copy()
    center=w[['ra','dec']].mean().values
    scale=3600.*np.array([np.cos(np.deg2rad(center[1])),1.])
    pix=fov/512
    y,x=np.mgrid[0:512,0:512].astype(float)
    offsets=np.stack([255.5-x,255.5-y],axis=-1)*pix
    path=Path(directory);path.mkdir(exist_ok=True,parents=True)
    labels=[];displays=[]
    for r in w.itertuples():
        plate=plates.query('band==@r.filter').sort_values('p')
        xy=plate[['x','y']].values
        origin=plate[['i','j']].values[0]
        sky0=np.array([r.ra,r.dec])
        wsky=np.array([np.cos(np.deg2rad(r.dec)),1.])*3600.
        # Identical tangent plane, north up and east left.
        sky=center+offsets.reshape(-1,2)/scale
        P=poly(*(((sky-sky0)*wsky).T/220.))
        co=(P@xy).reshape(512,512,2)-origin
        raw=np.loadtxt(Path('stamps')/(r.filter+'.csv'),dtype='f4',delimiter=',').astype('f8')
        assert raw.shape==(137,137),raw.shape
        valid=np.isfinite(raw)
        sky=np.nanmedian(raw)
        rr=np.where(valid,raw-sky,0.)
        smooth=gaussian_filter(rr,sigma=sigma) if sigma else rr
        noise=mad(smooth[valid])
        coords=np.moveaxis(co[:,:,::-1],2,0)
        show=map_coordinates(smooth,coords,order=3)/noise
        ok=map_coordinates(valid.astype(float),coords,order=0,cval=0.)>.5
        # Shared monotone asinh stretch, no overlays or synthetic pixels.
        value=np.clip(np.arcsinh(np.maximum(0.,show+.35)/3.5)/np.arcsinh(16./3.5),0.,1.)
        positions=[0,.12,.24,.43,.6,.8,1.]
        palette=np.array([[3,5,10],[11,17,27],[23,35,47],[87,83,75],[167,133,88],[255,210,135],[255,253,236]])
        rgb=np.stack([np.interp(value,positions,q) for q in palette.T],axis=-1).astype('uint8')
        rgb[~ok]=0
        im=Image.fromarray(rgb)
        file=path/(r.filter+'.webp')
        im.save(file,'WEBP',quality=88,method=6)
        assert file.stat().st_size<150000
        pos=np.array([.5,.5])-(np.array([r.ra,r.dec])-center)*scale/fov
        out=dict(band=r.filter,exp=r.exp,center_ra=center[0],center_dec=center[1],fov=fov,
                 x=pos[0],y=pos[1],label='Roman '+r.filter.upper()+' · '+Time(r.utc,format='mjd',scale='utc').isot[11:19]+' UTC',
                 sky=sky,sigma=noise,smoothing_pixels=sigma,invalid_pixels=int((~ok).sum()))
        labels.append(out)
        displays.append(im.resize((260,260)))
    pd.DataFrame(labels).to_csv(path/'sequence.csv',index=False)
    if test:
        preview=Image.new('RGB',(780,520))
        for i,im in enumerate(displays):preview.paste(im,(260*(i%3),260*(i//3)))
        preview.save(path/'test.png')
if __name__=='__main__':render(sys.argv[1] if len(sys.argv)>1 else 'frames')
