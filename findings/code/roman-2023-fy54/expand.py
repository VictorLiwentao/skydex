"""Expand grouped text tables with exact byte counts. Never overwrite a local change."""
from pathlib import Path
import hashlib

def expand():
    home=Path(__file__).resolve().parent
    for group in sorted((home/'tables').glob('*.txt')):
        with group.open('rb') as f:
            while True:
                head=f.readline()
                if not head:break
                key,name,count,code=head.decode('ascii').split()
                target=home/name
                if (key!='TABLE' or not target.resolve().is_relative_to(home) or
                    target.suffix not in ('.md','.csv','.txt','.json') or
                    int(count)>500000 or int(count)<1):raise ValueError(name)
                raw=f.read(int(count))
                if hashlib.sha256(raw).hexdigest()!=code or f.read(1)!=b'\n':raise ValueError(name)
                target.parent.mkdir(exist_ok=True,parents=True)
                if not target.exists():
                    with target.open('xb') as o:o.write(raw)
                elif target.read_bytes()!=raw:
                    print('Kept local change',name)

if __name__=='__main__':expand()
