"""Offline verification of the exposure, date and leave-one-date-out results."""
import pandas as pd,numpy as np
from joint import read,score,replay
from pathlib import Path
import os, tempfile, shutil
here=Path(__file__).resolve().parent
# Rebuild derived tables in isolation so the repository remains clean.
scratch=tempfile.TemporaryDirectory()
import atexit
initial=Path.cwd()
atexit.register(os.chdir,initial)
for file in here.glob('*.csv'):
 shutil.copyfile(file,Path(scratch.name)/file.name)
shutil.copyfile(here/'receipts.jsonl',Path(scratch.name)/'receipts.jsonl')
if (here/'ztf').is_dir():
 (Path(scratch.name)/'ztf').symlink_to(here/'ztf',target_is_directory=True)
os.chdir(scratch.name)
u=pd.read_csv('independent.csv')
dates=set(pd.read_csv('used.csv').date)
assert u.mjd.nunique()==len(u)==u.key.nunique()==90
assert u.date.nunique()==43 and len(set(u.date)-dates)==18
assert (~u.date.isin(dates)).sum()==44
assert set(u.key).isdisjoint(pd.read_csv('used.csv').filefracday)
for stage,tag in [('A',''),('B','B')]:
 v=u[u.stage==stage]
 for kind in ('S','D'):
  p,_=read(tag+kind)
  assert set(v.key)==set(p.frame)
  a=p.merge(v,left_on='frame',right_on='key',validate='1:1')
  assert (a.date_x==a.date_y).all() and (a.band_x==a.band_y).all()
d=pd.read_csv('robustness.csv')
pooled=pd.read_csv('pooled.csv')
for name in ['S','D','BS','BD']:
 q,a=read(name)
 z=pd.read_csv(name+'-summary.csv')
 for b in z[z['sample']=='all'].itertuples():
  m=q.band==b.band
  h=score(a[m,:437])
  np.testing.assert_allclose([m.sum(),(a[m,0]>0).sum(),h[0],np.nanmax(abs(h[1:])),sum(abs(h[1:])>=abs(h[0]))],[b.n,b.positive,b.score,b.maxctrl,b.beats],atol=1e-6)
replay()
pd.testing.assert_frame_equal(pooled,pd.read_csv('pooled.csv'),atol=1e-6,rtol=1e-6)
import robustness
pd.testing.assert_frame_equal(d,pd.read_csv('robustness.csv'),atol=1e-6,rtol=1e-6)
print('Offline comparisons reproduced.')
