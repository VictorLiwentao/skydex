"""Predict the final three WFI epochs from the MPC and the pilot training pair only."""
from track import vector,radec
from fit import *
from corridor import elements
from cover import filename,bands,cats

def target(early_only=True):
    d=pd.read_csv('prior/second-epoch-search/positions_used.csv')
    d=d[d.exp.str.endswith('_0002')].copy().reset_index(drop=True)
    t=Time(d.mjd.values,format='mjd',scale='utc')
    names=[filename(17,2,n) for n in bands]
    assert all(n.startswith(e) for n,e in zip(names,d.exp))
    a=pd.DataFrame(dict(site='289',source='FY54?',utc=d.mjd,t=t.tdb.mjd,exp=names,filter=bands,
                        ra=156.742*np.ones(7),dec=9.652*np.ones(7)))
    a[['ox','oy','oz']]=vector('-211')(t.tdb.mjd)
    return a
def early_fit():
    out=Path('predictions')
    out.mkdir(exist_ok=True)
    g=ground('2023 FY54')
    t=target()
    pilot=pd.read_csv('pilot-early.csv').iloc[[126,497]]
    assert pilot.band.tolist()==['f106','f129']
    t.loc[2:3,['ra','dec']]=pilot[['ra_psf','dec_psf']].values
    q=pd.concat([g,t],ignore_index=True)
    h=(q.site=='289').values&(~q['filter'].isin(['f106','f129'])).values
    m=fit(q)
    z=kepler('2023 FY54')
    v,r,D,K,H=m.run(z,hold=h,quiet=True)
    print('Ground residuals and pilot residuals (east,north), arcsec',r[~h].round(4),flush=True)
    print('Elements',elements(v),flush=True)
    print('Physical distance at Roman',norm(K[-1,:3]-m.planets(t.t.values[-1])[0]),flush=True)
    print('Ground RMS',np.sqrt((r[:6]**2).mean()),'Roman RMS',np.sqrt((r[~h][6:]**2).mean()),flush=True)
    print('Chi-square',((r[~h]/m.sigma[~h,None])**2).sum(),flush=True)
    A=(D/m.sigma[:,None,None])[~h].reshape(-1,6)
    C=np.linalg.inv(A.T@A)
    e=np.sqrt(np.linalg.eigvalsh(D@C@D.transpose(0,2,1)))
    t['e_min']=e[6:,0];t['e_max']=e[6:,1]
    t['ra'],t['dec']=radec(H[6:])
    print(t[['exp','utc','ra','dec','e_min','e_max']].to_string(index=False),flush=True)
    t.to_csv(out/'frozen.csv',index=False,float_format='%.14g')
    np.savetxt(out/'state.csv',v,fmt='%.16e')
    pd.DataFrame(dict(obs=q.obs80,site=q.site,utc=q.utc,ra=q.ra,dec=q.dec,used=~h,east=r[:,0],north=r[:,1])).loc[~h].to_csv(out/'pilot-fit.csv',index=False)
def assess(d):
    rows=[]
    for s in d.itertuples():
        path=cats/(s.exp+'.npz')
        if not path.exists():continue
        q=pd.DataFrame.from_records(np.load(path)['data'])
        x=(q.ra_psf-s.ra)*np.cos(np.deg2rad(s.dec))*3600;y=(q.dec_psf-s.dec)*3600
        q['dx']=x;q['dy']=y;q['dist']=np.hypot(x,y)
        q['sn']=q.psf_flux/q.psf_flux_err;q['mAB']=31.4-2.5*np.log10(q.psf_flux.clip(lower=.001))
        z=q.nsmallest(3,'dist').copy()
        z['exp']=s.exp;z['utc']=s.utc;z['band']=s.filter
        rows.append(z)
    if not rows:return
    a=pd.concat(rows,ignore_index=True);sel=a.drop_duplicates('exp')
    print(sel[['band','label','x_psf','y_psf','dx','dy','dist','sn','mAB','is_extended','psf_flags','image_flags']].round(4).to_string(index=False),flush=True)
    return a
if __name__=='__main__':
    if len(sys.argv)==1:
        early_fit()
    elif sys.argv[1]=='open':
        a=assess(pd.read_csv('predictions/frozen.csv'))
        a.to_csv('predictions/observed.csv',index=False)
    elif sys.argv[1]=='early':
        a=assess(pd.read_csv('predictions/frozen.csv').iloc[:4])
        a.to_csv('predictions/training.csv',index=False)
