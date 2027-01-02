"""Stress tests for WFI timing, reference positions and centroid choices."""
from joint import *

def read_headers():
    rows=[]
    for r in target().itertuples():
        b=Path('raw',r.exp+'.head').read_bytes()
        head=b[:b.index(b'\xd3BLK')].decode()
        rec=head.split('ephemeris: {')[1].split('}')[0].replace('\n','')
        kv={a.split(':')[0].strip():a.split(':')[-1].strip() for a in rec.split(',')}
        assert kv['type']=='DEFINITIVE' and kv['ephemeris_reference_frame']=='ICRS/BCRS'
        rows.append({'exp':r.exp,'header_utc':float(kv['time']),**{k:float(kv[k]) for k in kv if k.startswith(('spatial','velocity'))}})
    pd.DataFrame(rows).to_csv(out/'detector-observer.csv',index=False)

def run():
    g=ground('2023 FY54')
    o=combined()
    print('Observation arc',np.ptp(g.utc.values),np.ptp(o.utc.values))
    H=pd.read_csv(out/'detector-observer.csv').set_index('exp')
    V=vector('-211')
    rows=[]
    held=[]
    init=np.loadtxt('predictions/state.csv')
    for mode in ('catalog','detector','minus-frame','plus-frame','raw','cal','cal-all','raw-all','f129','f158-f184-f087',*['omit-'+s for s in o['filter'].dropna().tolist()]):
        d=o.copy(); mask=d.site=='289'
        if mode.startswith(('raw','cal')):
            y=pd.read_csv('predictions/frozen.csv')
            y["site"]=y.site.astype(str)
            if not mode.endswith('-all'):y=y.iloc[1:].copy()
            centroids=pd.read_csv('pixel/centroids.csv')
            c=centroids[centroids.kind==mode.split('-')[0]].set_index('band').loc[y['filter']]
            y['ra']+=c.dE.values/(np.cos(np.deg2rad(y.dec))*3600.)
            y['dec']+=c.dN.values/3600.
            d=pd.concat([g,y],ignore_index=True)
            mask=d.site=='289'
        if mode in ('plus-frame','minus-frame'):
            delta=3.16247/86400.*(1 if mode=='plus-frame' else -1)
            d.loc[mask,'utc']+=delta
            d.loc[mask,'t']+=delta
            d.loc[mask,['ox','oy','oz']]=V(d.t.values[mask])
        if mode=='detector':
            v=H.loc[d.exp[mask]]
            x=v[['spatial_'+k for k in 'xyz']].values
            vel=v[['velocity_'+k for k in 'xyz']].values
            dt=(d.utc[mask].values-v.header_utc.values)[:,None]*86400.
            d.loc[mask,['ox','oy','oz']]=(x+vel*dt)/au
        idx=np.ones(len(d),bool)
        if mode.startswith('omit-'):idx=(~d['filter'].isin([mode[5:]])).values
        elif mode.startswith('f1'):idx=(~mask|d['filter'].isin(mode.split('-'))).values
        m=fit(d)
        z,chi,C,r,J,K,Hdir=estimate(m,init,idx,covariance(d))
        stats=elements(z)
        om=~idx
        rows.append(dict(model=mode,n=idx.sum(),cost=chi,g_rms=np.sqrt(np.mean(r[~mask]**2)),w_rms=np.sqrt(np.mean(r[mask&idx]**2)),
                         withheld=om.sum(),max_heldout=norm(r[om]).max() if om.any() else np.nan,**stats,**uncertainty(z,C)))
        for j in np.where(om)[0]:
            held.append(dict(model=mode,filter=d['filter'].iat[j],ra=d.ra.iat[j],dec=d.dec.iat[j],east=r[j,0],north=r[j,1],sep=norm(r[j])))
    a=pd.DataFrame(rows)
    print(a[['model','g_rms','w_rms','max_heldout','a','s_a']].round(6).to_string(index=False))
    a.to_csv(out/'checks.csv',index=False)
    pd.DataFrame(held).to_csv(out/'heldout.csv',index=False)

if __name__=='__main__':
    if all(Path('raw',r.exp+'.head').is_file() for r in target().itertuples()):read_headers()
    run()
