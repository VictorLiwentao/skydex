import pandas as pd,numpy as np
def result():
 q=pd.read_csv('forecast.csv',dtype={'id':str})
 n=q[(q.model=='joint')&(q.alt>20)&(q.sun_alt< -12)].copy().sort_values('cross_sd_km')
 s=pd.read_csv('passages.csv',dtype={'source_id':str}).set_index('source_id').loc[n.id]
 year=(n.mjd.to_numpy()-57388.5)/365.25
 # Indicative scale with no off-diagonal correlations. These formal errors exclude photocenter motion.
 n['star_diag_km']=np.sqrt(s.ra_error**2+s.dec_error**2+s.parallax_error**2+(s.pmra_error**2+s.pmdec_error**2)*year**2).values/1000*6378.137/n.earth
 d=pd.read_csv('leaveout.csv',dtype={'id':str})
 d['on']=d.lat.notna()
 r=d[d.date!='2026-09-14'].groupby('id').agg(ground_dates=('date','size'),earth_with_one_ground_date_removed=('on','sum'),min_cross=('cross','min'),max_cross=('cross','max'),first=('time','min'),last=('time','max'))
 n=n.merge(r,on='id')
 for model,tag in [('ground','noWebb'),('inflated','extraNoise')]:
  t=q[q.model==model][['id','lat','cross_sd_km','miss']]
  n=n.merge(t.rename(columns={c:tag+'_'+c for c in t.columns[1:]}),on='id')
 n.to_csv('ranking.csv',index=False)
 print(n[['id','g','time','cross_sd_km','star_diag_km','ground_dates','earth_with_one_ground_date_removed','noWebb_miss','extraNoise_cross_sd_km']].round(2).to_string(index=False))
 print('no-webb intersects',n.noWebb_lat.notna().sum(),'inflated',n.extraNoise_lat.notna().sum())
if __name__=='__main__':result()
