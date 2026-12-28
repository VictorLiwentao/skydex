"""Optional full SCI-plane retrieval at MAST. Run in this directory."""
import requests,pandas as pd
import acquisition,primerfetch
from pathlib import Path
import hashlib,json,sys
for f,m in [('ordered',acquisition),('comparison',primerfetch)]:
    receipts=pd.read_json(f+'-receipts.jsonl',lines=True).set_index('obs_id')
    for r in pd.read_csv(f+'.csv').drop_duplicates('obs_id').itertuples():
        p=m.fname(r.obs_id)
        if not p.exists():
            with requests.Session() as s:
                if not (m.fetch(r,s) or m.fetch(r,s,1)):
                    raise RuntimeError(r.obs_id)
        digest=hashlib.sha256(p.read_bytes()).hexdigest()
        if digest!=receipts.loc[r.obs_id,'sha']:
            raise RuntimeError(f'Archive content differs for {r.obs_id}')
