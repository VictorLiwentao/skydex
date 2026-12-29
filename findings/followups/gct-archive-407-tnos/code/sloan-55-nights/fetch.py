from pathlib import Path
import requests,concurrent.futures as cf,hashlib,json,time
def get(args):
 url,f=args
 f=Path(f)
 if f.exists():return
 try:
  r=requests.get(url,timeout=45)
  print(f,r.status_code,len(r.content),flush=True)
  if r.ok and r.content.startswith((b'SIMPLE',b'\x1f\x8b',b'BZh')):
   f.write_bytes(r.content)
   with open('receipts.jsonl','a') as fh:print(json.dumps(dict(url=url,size=len(r.content),sha256=hashlib.sha256(r.content).hexdigest())),file=fh)
 except Exception as e:print(str(e)[:98],flush=True)
def trans(n):return f'https://das.sdss.org/imaging/{n}/40/astrom/asTrans-{n:06d}.fit',f'sdss/asTrans-{n:06d}.fit'
if __name__=='__main__':
 with cf.ThreadPoolExecutor(4) as e:list(e.map(get,[trans(n) for n in [5642,6508,5776,6484,6355,6287]]))
