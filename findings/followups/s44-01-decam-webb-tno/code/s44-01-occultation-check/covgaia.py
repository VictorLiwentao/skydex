from pathlib import Path
import numpy as np,pandas as pd,io,requests,hashlib,json
from concurrent.futures import ThreadPoolExecutor
d=pd.read_csv('ranking.csv',dtype={'id':str})
v=pd.read_csv('passages.csv',dtype={'source_id':str}).set_index('source_id').loc[d.id]
fields='Source,RA_ICRS,DE_ICRS,Plx,pmRA,pmDE,e_RA_ICRS,e_DE_ICRS,e_Plx,e_pmRA,e_pmDE,RADEcor,RAPlxcor,RApmRAcor,RApmDEcor,DEPlxcor,DEpmRAcor,DEpmDEcor,PlxpmRAcor,PlxpmDEcor,pmRApmDEcor,RUWE,IPDgofha,IPDfmp,Duplicated,NonSingle'.split(',')
def check(s):
 try:
  params={'-source':'I/355/gaiadr3','-c':'%.8f %.8f'%(s.ra,s.dec),'-c.rs':'2','-out':','.join(fields)}
  r=requests.get('https://vizier.cfa.harvard.edu/viz-bin/asu-tsv',params=params,timeout=30)
  r.raise_for_status()
  rows=[l.strip() for l in r.text.splitlines() if l.strip().startswith(s.Index)]
  cols=next(l for l in r.text.splitlines() if l.startswith('Source\t')).split('\t')
  z=dict(zip(cols,[a.strip() for a in rows[0].split('\t')]))
  assert z['Source']==s.Index
  with open('gaia.jsonl','a') as h:print(json.dumps(dict(url=r.url,digest=hashlib.sha256(r.content).hexdigest(),id=s.Index)),file=h)
  return z
 except Exception as e:print(s.Index,str(e)[:89])
with ThreadPoolExecutor(3) as e:
 p=pd.DataFrame([r for r in e.map(check,v.itertuples()) if r]);p.to_csv('correlations.csv',index=False);print(p.shape)
