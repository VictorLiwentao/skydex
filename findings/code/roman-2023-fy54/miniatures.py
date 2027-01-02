"""Make portable detector cutouts and local WFI optical profile coefficients for the offline check."""
from within_exposure import *

def compact():
    rows=[];plates=[];data=[];codes=[]
    refs=reference()
    center=refs.iloc[1:][['ra','dec']].mean().values
    folder=Path('stamps')
    folder.mkdir(exist_ok=True)
    for r in refs.itertuples():
        a=make(r)
        for kind in ('cal','raw'):data.append(pd.read_csv(root/(r.filter+'-'+kind+'-core.csv')))
        k=local_psf(a.models[1],a.s.center)
        assert np.max(np.abs(k-a.kernels[1]))<1.e-10
        for y,row in enumerate(k[20:77,20:77],20):rows.append(dict(band=r.filter,y=y,**{'x'+str(x):v for x,v in enumerate(row,20)}))
        assert a.ns==(1,1,2,4,6,10,12,12,12,12,10,8,4,2,1)
        assert a.step==3.16247
        if r.filter=='f213':continue
        i,j=np.rint(a.s.map(center)-[0.,a.origin]).astype(int)
        raw=a.a[j-68:j+69,i-68:i+69].copy()
        assert raw.shape==(137,137)
        assert np.allclose(raw.astype('f4').astype('f8'),raw,rtol=0,atol=0,equal_nan=True)
        np.savetxt(folder/(r.filter+'.csv'),raw,fmt='%.9g',delimiter=',')
        for n,(x,y) in enumerate(a.s.coef):
            plates.append(dict(band=r.filter,p=n,x=x,y=y,i=i-68,j=j-68+a.origin))
        codes.append(dict(band=r.filter,smoothing_px=.7,field_arcsec=6.2))
    pd.DataFrame(rows).to_csv(root/'optics.csv',index=False,float_format='%.11g')
    pd.concat(data,ignore_index=True).to_csv(root/'profiles.csv',index=False)
    pd.DataFrame(plates).to_csv(folder/'plates.csv',index=False)
if __name__=='__main__':compact()
