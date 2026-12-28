"""Planning list for further astrometry, no local predictions."""
from pathlib import Path
import pandas as pd
d=pd.read_csv('forecast-tests.csv',dtype={'id':str})
d=d[(d.model=='late')&(d.miss<d.earth)&(d.alt>20)&(d.sun_alt< -12)].sort_values('g')
d['star']='Gaia DR3 '+d.id
d['approx_UTC']=pd.to_datetime(d.time).dt.round('min').dt.strftime('%Y-%m-%d %H:%M')
d['year']=d.approx_UTC.str[:4]
d=d.rename(columns={'g':'G_mag','alt':'star_alt_deg','lat':'latitude_deg','lon':'east_longitude_deg','sun_alt':'sun_alt_deg','miss':'geocentric_miss_arcsec','earth':'earth_radius_arcsec'})
for k in ['latitude_deg','east_longitude_deg','sun_alt_deg','star_alt_deg','cross_sd_km','time_sd_s']:d[k]=d[k].round(1)
d[['star','G_mag','approx_UTC','geocentric_miss_arcsec','earth_radius_arcsec','cross_sd_km','time_sd_s','latitude_deg','east_longitude_deg','star_alt_deg','sun_alt_deg','v_km_s']].round(4).to_csv('screening-list.csv',index=False)
print(len(d))
