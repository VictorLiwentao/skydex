"""Cross-calibrate VST detector counts on Gaia-matched PS1 DR2 point sources."""
from omega_source import *
from scipy.spatial import cKDTree
def mad(v):
    return 1.482602218*np.nanmedian(abs(v-np.nanmedian(v)))
def stars():
    d=pd.read_csv('archive/ps1.csv')
    d=d.drop_duplicates('objID').reset_index(drop=True)
    d=d[np.isfinite(d.epochMean)&(d.epochMean>52000)&(d.epochMean<60500)]
    d=d[(d.gMeanPSFMag.between(12.,23.))&(d.iMeanPSFMag.between(12.,21.))&
        d.gMeanPSFMagErr.between(.00001,.08)&d.iMeanPSFMagErr.between(.00001,.08)&
        ((d.iMeanPSFMag-d.iMeanKronMag).abs()<.15)].copy().reset_index(drop=True)
    p=np.c_[d.raMean,d.decMean]
    cs=np.array([np.cos(np.deg2rad(11.38)),1.])*3600.
    tree=cKDTree(p*cs)
    rec=[]
    for r in all_rows().itertuples(index=False):
        stem=detector(r)
        if not (folder/'cal'/(stem+'.npz')).exists():continue
        t=pd.read_csv(folder/'stars'/(stem+'.csv'))
        t=t[t.psf_used].copy()
        if not len(t):continue
        sky=t[['ra','dec']].values
        motion=t[['pmra','pmdec']].values*.001/cs
        pair=tree.query((sky-3.5*motion)*cs,k=2)
        idx=pair[1][:,0]
        obs=d.iloc[idx]
        age=(obs.epochMean.values-57388.50)/365.25
        ref=sky+motion*age[:,None]
        dist=np.linalg.norm((ref-p[idx])*cs,axis=1)
        use=(dist<.45)&(pair[0][:,1]>1.)
        a=t[['source_id','psf_counts','mx','my','resid_px','loo_px','ell']].copy()
        a['exposure']=stem;a['target']=r.target;a['date']=r.date;a['band']=r.band
        for name in d.columns:a[name]=obs[name].values
        a['ps1_sep']=dist
        a['color']=obs.gMeanPSFMag.values-obs.iMeanPSFMag.values
        a['zp']=obs[r.band+'MeanPSFMag'].values+2.5*np.log10(t.psf_counts.values)
        rec.append(a[use])
    q=pd.concat(rec,ignore_index=True)
    q.to_csv(folder/'matched-stars.csv',index=False)
    d[d.objID.isin(q.objID)].to_csv(folder/'ps1-reference.csv',index=False)
    return q
def solve(q):
    z=[];stars=[]
    for band,g in q.groupby('band'):
        t=g.copy().reset_index(drop=True)
        t=t[t.color.between(-.3,3.2)].copy().reset_index(drop=True)
        x=t.color.values-1.
        intercept=pd.get_dummies(t.exposure,dtype=float)
        X=np.c_[intercept.values,x]
        prior=t.groupby('exposure').zp.transform('median').values
        good=abs(t.zp.values-prior)<.35
        for j in range(6):
            v=np.linalg.lstsq(X[good],t.zp.values[good],rcond=None)[0]
            resid=t.zp.values-X@v
            good=abs(resid)<max(.08,3.5*mad(resid[good]))
        print(band,'photos',len(t),'retained',good.sum(),'slope',round(v[-1],4),'rms',round(mad(resid[good]),4))
        t['accepted']=good;t['residual']=resid
        stars.append(t)
        for j,name in enumerate(intercept.columns):
            u=t[t.exposure==name];a=u[u.accepted]
            z.append(dict(exposure=name,target=u.target.iloc[0],date=u.date.iloc[0],band=band,matched=len(u),n=len(a),zp_at_1=v[j],
                median=a.zp.median(),scatter=mad(a.residual),color_term=v[-1],nJy_per_adu=10**(.4*(31.4-v[j]))))
    q=pd.DataFrame(z);q.to_csv(folder/'zeropoint.csv',index=False)
    pd.concat(stars).to_csv(folder/'reference_residuals.csv',index=False)
    print(q.groupby(['target','band']).agg(frames=('exposure','size'),min_refs=('n','min'),med_refs=('n','median'),med_zp=('zp_at_1','median'),min_zp=('zp_at_1','min'),max_zp=('zp_at_1','max'),scatter=('scatter','median')).round(4).to_string())
    if np.min(q.n)<5:print(q[q.n<5].round(3).to_string(index=False))
    return q
if __name__=='__main__':solve(stars())
