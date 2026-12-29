"""Download only the frozen selection. Run from the package's code directory."""
from downps import *
import os,sys,subprocess
if __name__=='__main__':
 os.chdir('ps')
 d=pd.read_csv('attempted.csv')
 Path('warps').mkdir(exist_ok=True)
 with ThreadPoolExecutor(3) as pool:list(pool.map(work,d.itertuples(index=False)))
 for r in pd.read_csv('available.csv').itertuples():
  with np.load('warps/'+r.shortname+'.npz') as f:assert json.loads(str(f['row']))['sha']==r.sha
 os.chdir('..')
 subprocess.run([sys.executable,'ps/test.py'],check=True)
