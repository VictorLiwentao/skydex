"""Check public Skydex ADES tables for close observations on any night of the joint orbit.
Point SKYDEX at a local repository checkout. A 180 arcsec screen allows generous parallax.
"""
from archivevisits import *
from datetime import datetime,timezone
import hashlib
root=Path(os.environ.get('SKYDEX','external/skydex'))

def records():
    entries=[]
    files=[]
    for f in sorted((root/'findings').rglob('*.psv')):
        path=f.relative_to(root).as_posix()
        b=f.read_bytes()
        cols=[]
        n0=len(entries)
        for n,row in enumerate(b.decode('utf8',errors='replace').splitlines(),1):
            if not row.strip() or row.strip().startswith(('#','!')):continue
            fields=[v.strip() for v in row.strip().split('|')]
            if 'obsTime' in fields:cols=fields;continue
            if not cols:continue
            a=dict(zip(cols,fields))
            date=datetime.fromisoformat(a['obsTime'][:26].replace('Z','')).replace(tzinfo=timezone.utc)
            entries.append(dict(file=path,row=n,body=a.get('trkSub') or a.get('provID') or a.get('permID'),
                       site=a.get('stn',''),mjd=40587.+date.timestamp()/86400.,ra=float(a['ra']),dec=float(a['dec'])))
        files.append(dict(file=path,n=len(entries)-n0,sha256=hashlib.sha256(b).hexdigest()))
    assert entries
    pd.DataFrame(files).to_csv('reviews/astrometry-list.csv',index=False)
    return pd.DataFrame(entries)

def check():
    d=records()
    t=Time(d.mjd.values,format='mjd',scale='utc')
    p=forecast(t,role='loose')
    n=axes(d.ra.values,d.dec.values)[0]
    fitpos=axes(p.pta.values,p.ptd.values)[0]
    d['distance']=np.rad2deg(np.arcsin(np.minimum(1.,norm(n-fitpos)/2.)))*7200.
    d['major']=p.sx
    d['limit']=np.maximum(180.,10.*p.sx)
    print('Archival rows, date interval',len(d),d.mjd.min(),d.mjd.max())
    print('Within search radius',sum(d.distance<d.limit),'of which 180 arcsec',sum(d.distance<180))
    rows=d.sort_values('distance').head(16)
    print(rows[['body','site','distance']].head().to_string(index=False))
    rows.to_csv('reviews/astrometry-near.csv',index=False)
if __name__=='__main__':check()
