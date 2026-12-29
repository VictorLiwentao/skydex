from encounters import *
import io
COLUMNS='source_id ra dec pmra pmdec phot_g_mean_mag ruwe parallax ra_error dec_error pmra_error pmdec_error parallax_error'.split()
def work(z):
 j,k=z;c=k.mean(0)
 r=norm((k-c)*[np.cos(np.deg2rad(c[1])),1]).max()+.001
 params={'-source':'I/355/gaiadr3','-c':'%.7f %.7f'%tuple(c),'-c.rd':'%.7f'%r,'-out':'Source,RA_ICRS,DE_ICRS,pmRA,pmDE,Gmag,RUWE,Plx,e_RA_ICRS,e_DE_ICRS,e_pmRA,e_pmDE,e_Plx','Gmag':'<15.5','-out.max':'unlimited'}
 p=out/f'gaiav{j}.csv'
 if p.exists() and (out/"cfa.jsonl").exists() and any(json.loads(r)["index"]==int(j) for r in (out/"cfa.jsonl").read_text().splitlines()):return
 for i in range(2):
  try:
   v=requests.get('https://vizier.cfa.harvard.edu/viz-bin/asu-tsv',params=params,timeout=40)
   v.raise_for_status()
   lines=[s.lstrip() for s in v.text.splitlines() if s.strip() and s.lstrip()[0].isdigit() and s.count('\t')==12]
   assert 'Source\tRA_ICRS' in v.text
   if not lines:print('empty',j,flush=True);return
   d=pd.read_csv(io.StringIO('\n'.join(lines)),sep='\t',header=None,names=COLUMNS,dtype=str)
   for key in COLUMNS[1:]:d[key]=pd.to_numeric(d[key],errors='coerce')
   d.to_csv(p,index=False)
   with open(out/'cfa.jsonl','a') as f:print(json.dumps(dict(index=int(j),uri=v.url,sha=hashlib.sha256(v.content).hexdigest(),n=len(d))),file=f)
   print(j,len(d),flush=True);return
  except Exception as e:print(j,'failed',str(e)[:80],flush=True);time.sleep(2)
if __name__=='__main__':
 rows=boxes()
 with ThreadPoolExecutor(2) as pool:list(pool.map(work,rows))
