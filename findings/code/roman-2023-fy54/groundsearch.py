"""Find extra, earlier exposures of the recovered orbit from public footprint metadata."""
from pathlib import Path
import requests,time,hashlib,json,sys,io
import numpy as np,pandas as pd
from datetime import datetime,timezone
root=Path('archive');root.mkdir(exist_ok=True)
def request(file,method,url,**kwargs):
    if (root/file).exists():return True
    if (root/'HALT').exists():raise SystemExit('check service limit')
    time.sleep(2.)
    try:r=requests.request(method,url,timeout=(12,85),**kwargs)
    except Exception as exc:
        print(file,repr(exc)[:145],flush=True);return False
    print(datetime.now(timezone.utc).isoformat(),file,r.status_code,len(r.content),r.text[:130].replace('\n',' '),flush=True)
    if r.status_code in (401,403,429):
        (root/'HALT').touch();raise SystemExit(r.status_code)
    if r.status_code!=200 or len(r.content)>30_000_000:return False
    (root/file).write_bytes(r.content)
    with (root/'receipts.jsonl').open('a') as f:
        print(json.dumps(dict(date=datetime.now(timezone.utc).isoformat(),name=file,url=url,method=method,params=kwargs,
                        sha256=hashlib.sha256(r.content).hexdigest(),size=len(r.content))),file=f)
    return True
