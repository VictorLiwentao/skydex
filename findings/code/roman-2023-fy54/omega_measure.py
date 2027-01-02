"""Forced VST OmegaCAM 16-February 2020 absolute and translated-track controls.
All offsets in arcsec, in the local sky frame (east,north)."""
from omega_source import all_rows,detector
import numpy as np,pandas as pd
from pathlib import Path
from scipy.signal import fftconvolve
from scipy.ndimage import map_coordinates
import json
folder=Path('omega')
def matched(r):
    label=detector(r)
    c=folder/'cal'/(label+'.npz')
    with np.load(c) as f:
        im=f['raw'].astype(float);ps=f['psf'];mask=f['mask'];s=f['sigma'].item()
        ctr=f['ctr'];J=f['J'];off=f['alt']-ctr
    # Cropped radius 11 px gives a local 4.9 arcsec box, suppressing slowly varying backgrounds.
    h=11
    y,x=np.mgrid[-h:h+1,-h:h+1];q=(ps.shape[0]//2)
    P=ps[q+y,q+x].astype(float)
    B=np.column_stack([np.ones(P.size),x.ravel(),y.ravel()])
    k=P.ravel()-B@np.linalg.lstsq(B,P.ravel(),rcond=None)[0]
    A=k@k
    m=fftconvolve(im,k.reshape(P.shape)[::-1,::-1]/A,mode='same')
    valid=fftconvolve(mask.astype(float),np.ones_like(P),mode='same')>P.size-.5
    err=s/np.sqrt(A)
    return dict(rate=m,se=err,ok=valid,J=J,center=ctr,off=off)
def summary():
    z=pd.read_csv(folder/'zeropoint.csv').set_index('exposure')
    w=all_rows()
    w=w[(w.dp_id+'-32').isin(z.index)].reset_index(drop=True)
    assert len(w)>=7
    assert len(w)==len(z)
    tags=[detector(r) for r in w.itertuples(index=False)]
    B=[matched(r) for r in w.itertuples(index=False)]
    conv=z.loc[tags].nJy_per_adu.to_numpy(float)
    sig=np.array([a['se'] for a in B])*conv
    q=np.column_stack([w.predra,w.predde])
    sky=(q-q.mean(axis=0))*[3600*np.cos(np.deg2rad(q.mean(axis=0)[1])),3600.]
    return w,tags,B,conv,sig,sky
def get(B,delta):
    M=np.zeros(delta.shape[:-1])
    for j,a in enumerate(B):
        xy=delta[...,j,:]@a['J'].T+a['center']
        X,Y=np.moveaxis(xy,-1,0)
        coords=np.stack([Y,X])
        valid=map_coordinates(a['ok'].astype(float),coords,order=0,cval=0.)>.5
        m=map_coordinates(a['rate'],coords,order=3,cval=np.nan)
        M[...,j]=np.where(valid,m,np.nan)
    return M
def grid(w,loose):
    b=1 if loose else 0
    row=w.iloc[0]
    U=np.array([row.ex,row.ey])
    V=np.array([-row.ey,row.ex]);rx,ry=np.hypot(row.s1,.15),np.hypot(row.s2,.15)
    if loose:
        lam=np.linalg.eigvalsh([[row.alt_cee,row.alt_cen],[row.alt_cen,row.alt_cnn]])
        rx,ry=np.sqrt(lam[::-1]+.15**2)
    s,t=np.mgrid[-np.ceil(3*rx/.10):np.ceil(3*rx/.10)+1,-np.ceil(3*ry/.10):np.ceil(3*ry/.10)+1]*.10
    idx=(s/rx)**2+(t/ry)**2<=9.00001
    return np.outer(s[idx],U)+np.outer(t[idx],V)
def controls():
    x,y=np.mgrid[-23.:23.01:2.,-23.:23.01:2.]
    q=(np.hypot(x,y)>8.)
    return np.r_[np.zeros((1,2)),np.c_[x[q],y[q]]]
def snr(F,sigma):
    weight=1/sigma**2
    d=weight.sum()
    return F@weight/np.sqrt(d)
def score(B,conv,sig,sky,points,centers,mode='forward',loose=False):
    disp={'forward':0,'fixed':-1,'back':-2}[mode]*sky
    if loose:disp=disp+np.stack([np.linalg.solve(a['J'],a['off']) for a in B])
    out=[];w=1/sig**2;s=1/np.sqrt(w.sum());n=len(sig)//2
    for k in range(0,len(centers),16):
        d=centers[k:k+16];t=d[:,None,None,:]+points[None,:,None,:]+disp[None,None,:,:]
        F=get(B,t)*conv
        z=snr(F,sig)
        good=np.isfinite(z).all(axis=1)
        loc=np.argmax(np.nan_to_num(z,nan=-np.inf),axis=1)
        zero=norm(points).argmin()
        for j,c in enumerate(d):
            if not good[j]:continue
            i=loc[j]
            se=snr(F[j,i,:n],sig[:n]);sl=snr(F[j,i,n:],sig[n:])
            z0=z[j,zero];zm=z[j,i];u,v=points[i]
            out.append(dict(trial=k+j,dx=c[0],dy=c[1],mode=mode,loose=loose,peak=zm,early=se,late=sl,
                      central=z0,Fpeak=zm*s,F0=z0*s,err=s,offE=u,offN=v,chi=np.sum(((F[j,i]-zm*s)/sig)**2)))
    return pd.DataFrame(out)
def norm(x):return np.linalg.norm(x,axis=-1)
def evaluate():
    w,tags,B,conv,sig,sky=summary()
    centers=controls()
    print('Frames',len(w),'span',np.ptp(w.utc.to_numpy())*24,'h, motion arcsec',norm(sky[-1]-sky[0]),
          'forecast sigma nJy',1./np.sqrt(np.sum(1/sig**2)),'expected S/N at r 25.1',10**(.4*(31.4-25.1))*np.sqrt(np.sum(1/sig**2)),flush=True)
    output=[];frozen={}
    for loose,mode in [(False,'forward'),(False,'fixed'),(False,'back'),(True,'forward')]:
        gridpts=grid(w,loose)
        a=score(B,conv,sig,sky,gridpts,centers if (not loose and mode=='forward') else centers[:1],mode,loose)
        real=a.iloc[0];d=a.iloc[1:]
        print(loose,mode,len(a),len(gridpts),'fixed/peak/early/late/sig/east/north/cost',
              np.round(real[['central','peak','early','late','err','offE','offN','chi']].to_numpy(float),3),
              'equal or greater peak',int(np.sum(d.peak>=real.peak)),len(d),flush=True)
        output.append(a)
        if not loose:frozen[mode]=np.maximum(0.,real.peak)**2
    print('Improvement over static',frozen['forward']-frozen['fixed'])
    pd.concat(output,ignore_index=True).to_csv(folder/'tests.csv',index=False)
    b=output[0].iloc[0]
    delta=np.array([[0.,0.],[b.offE,b.offN]])
    t=delta[:,None,:]+np.zeros_like(sky)[None,:,:]
    F=get(B,t)*conv
    d=pd.DataFrame(dict(exposure=tags,utc=w.utc,ra=w.predra,dec=w.predde,scale=conv,F0=F[0],Fpeak=F[1],se=sig,dispE=sky[:,0],dispN=sky[:,1]))
    d.to_csv(folder/'per_frame.csv',index=False)
    print(d[['F0','Fpeak','se']].round(2).to_string(index=False))
if __name__=='__main__':evaluate()
