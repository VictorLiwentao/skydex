from pathlib import Path
from astropy.io import fits
import pandas as pd, numpy as np
from astropy.wcs import WCS
from survey import predict
from astropy.time import Time
frames=[]
for experiment,f in [('A','planA.csv'),('B','stageB.csv')]:
 q=pd.read_csv(f)
 pred=np.stack(predict(q.mjd.values),1)
 for j,r in enumerate(q.itertuples()):
  file=Path('ztf')/f'S{r.filefracday}.fits'
  with fits.open(file) as ff:
   h=ff[0].header;w=WCS(h)
   theta=pred[j]-[r.pta,r.ptd]
   t=h['OBSJD']-2400000.5+h['EXPTIME']/172800
   assert abs(t-r.mjd)<1/86400 and h['FILTER'][-1]==r.filtercode[-1]
   assert np.max(np.abs(theta))*3600<.005
   frames.append(dict(stage=experiment,key=r.filefracday,band=r.filtercode,date=r.date,mjd=t,filter_name=h['FILTER'],exposure=h['EXPTIME'],field=h['FIELDID'],seeing=h['SEEING'],depth=h['MAGLIM'],zp=h['MAGZP'],ra=r.pta,de=r.ptd))
a=pd.DataFrame(frames)
a.to_csv('independent.csv',index=False)
print('frames',len(a),'unique times',a.mjd.nunique(),'n',len(a.date.unique()),'date range',a.date.min(),a.date.max())
