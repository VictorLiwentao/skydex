"""Download the selected public IRSA cutouts into a clean directory and verify their bytes."""
from pathlib import Path
import requests,json,hashlib,gzip
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
def get(item):
 p=Path('ztf')/(item['key']+'.fits')
 if not p.exists():
  r=requests.Session()
  r.mount('https://',HTTPAdapter(max_retries=Retry(total=3,backoff_factor=3,status_forcelist=[502,503,504])))
  assert urlparse(item['uri']).hostname=='irsa.ipac.caltech.edu'
  resp=r.get(item['uri'],timeout=100)
  resp.raise_for_status()
  b=resp.content
  if b.startswith(b'\x1f\x8b'):b=gzip.decompress(b)
  assert hashlib.sha256(b).hexdigest()==item['sha256']
  p.write_bytes(b)
 assert hashlib.sha256(p.read_bytes()).hexdigest()==item['sha256']
if __name__=='__main__':
 Path('ztf').mkdir(exist_ok=True)
 entries=[json.loads(x) for x in Path('receipts.jsonl').read_text().splitlines()]
 with ThreadPoolExecutor(2) as pool:list(pool.map(get,entries))
 print(len(entries),'verified images')
