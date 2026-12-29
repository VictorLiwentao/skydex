"""Optional network rebuild in a scratch directory. Run from this directory."""
from pathlib import Path
import csv,hashlib,sys,subprocess,shutil
from concurrent.futures import ThreadPoolExecutor
import requests
def get(row):
 url=row['url'];fp=Path('sdss')/url.split('/')[-1]
 if not fp.exists():
  data=requests.get(url,timeout=110);data.raise_for_status()
  assert hashlib.sha256(data.content).hexdigest()==row['sha256'],url
  fp.write_bytes(data.content)
 assert hashlib.sha256(fp.read_bytes()).hexdigest()==row['sha256'],url
def run(*args):subprocess.run([sys.executable,*args],check=True)
if __name__=='__main__':
 Path('sdss').mkdir(exist_ok=True)
 with open('sdss-files.csv') as f,ThreadPoolExecutor(3) as e:list(e.map(get,csv.DictReader(f)))
 for args in [['arcs.py'],['nulls.py'],['measure.py','orig'],['measure.py','other'],['static.py'],['metrics.py'],['bands.py'],['recover.py'],['stacks.py'],['visuals.py']]:run(*args)
