"""Replay the two COSMOS samples, optionally from public MAST images."""
from pathlib import Path
import os, sys, json, hashlib, tempfile
from types import SimpleNamespace
import numpy as np
import pandas as pd

def pixels(candidates, images, receipts):
    import requests, ghost
    from astropy.io import fits
    ghost.rows = images
    rows = []
    for (j4,j2), group in candidates.groupby(['j4','j2']):
        a,b=str(j4),str(j2)
        with tempfile.TemporaryDirectory() as tmp:
            ghost.fname=lambda obs:Path(tmp)/(obs+'.fits')
            for tag in [a,b]:
                oid=images.loc[tag].obs_id
                entry=receipts[oid]
                path=ghost.fname(oid)
                assert images.loc[tag].obs_release_date<'2026-12-27'
                with requests.get(entry['uri'],headers={'Range':'bytes=0-17279999'},timeout=90,stream=True) as r:
                    r.raise_for_status()
                    parts=bytearray()
                    for chunk in r.iter_content(262144):
                        parts.extend(chunk)
                        if len(parts)>=17280000:break
                data=bytes(parts[:17280000])
                assert hashlib.sha256(data).hexdigest()==entry['sha256'],oid
                path.write_bytes(data)
                with fits.open(path) as h:
                    assert h[1].data.shape==(2048,2048)
                    assert abs(h[0].header['EXPMID']-images.loc[tag].mjd)<1.3/86400
            pts=ghost.prep(SimpleNamespace(tag=a,next=b,dt=group.dt.iloc[0]))
            for r in group.itertuples():
                sel=[y for y in pts if np.hypot((r.ra0-y['ra'])*np.cos(np.deg2rad(r.de0)),r.de0-y['de'])*3600<2.]
                if len(sel)==1:
                    rows.append(dict(sel[0],star=r.source,g=r.g,prog=r.prog))
    return pd.DataFrame(rows)

def run(rebuild=False):
    import checkghost,diagnostic
    root=Path(__file__).resolve().parent
    os.chdir(root)
    if rebuild:Path('proof').mkdir(exist_ok=True)
    for name,targets,frames,expected in [('pilot','targets','sample',[3,5]),('test','screened','visitlist',[3,10])]:
        q=pd.read_csv(targets+'.csv',dtype={'source':str})
        images=pd.read_csv(frames+'.csv',index_col=0)
        images.index=images.index.map(str)
        d=pd.read_csv(name+'-objects.csv',dtype={'star':str})
        print(name,'eligible',len(d),'of',len(q),'targets, exposures',len(images))
        assert set(d.star).issubset(q.source) and not d.star.duplicated().any()
        if rebuild:
            info=[json.loads(s) for s in Path('cosmos-receipts.jsonl').read_text().splitlines()]
            raw=pixels(q,images,{r['id']:r for r in info}).set_index('star')
            assert set(raw.index)==set(d.star)
            raw=raw.loc[d.star].reset_index()
        for j,(version,lib) in enumerate([('fixed',checkghost),('adjusted',diagnostic)]):
            v=np.loadtxt(name+'-'+version+'.csv',delimiter=',').reshape(len(d),2,360)
            if rebuild:
                computed=lib.score(raw)
                np.testing.assert_allclose(computed,v,rtol=2.e-4,atol=3.e-5)
                v=computed
            for mask in [np.ones(len(d),bool),np.minimum(d.peak,d.peak2).to_numpy()>5000]:
                x=v[mask]
                med=np.median(x.min(axis=1),axis=0)
                both=int((x[:,:,0]>0).all(axis=1).sum())
                print(name,version,both,'of',len(x),'median',round(med[0],4),'largest rotated',round(max(med[12:349]),4))
                if mask.all():assert both==expected[j]
                if version=='adjusted':assert med[0]>max(med[12:349])
        if name=='pilot':
            old=set(images.obs_id)
            stars=set(q.source)
        else:
            assert not old.intersection(images.obs_id) and not stars.intersection(q.source)
if __name__=='__main__':
    run('--pixels' in sys.argv)
