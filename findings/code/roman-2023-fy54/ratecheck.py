"""Sanity check unrelated-mover velocities, without inferring a probability of an alias.

At each fitted bound orbit on the ground-only velocity grid, predict the angular
motion at the actual six Roman times. Compare as a velocity locus, ignoring
absolute position, with measured rates elsewhere in this same Roman visit.
"""
from match_ext import *

def velocity(data):
    hours=(data.utc.values-data.utc.mean())*24.
    xy=np.column_stack((data.ra*np.cos(np.deg2rad(data.dec.mean())),data.dec))*3600.
    return np.polyfit(hours,xy,1)[0]

def model():
    y=combined().iloc[6:].copy()
    m=fit(y)
    samples=pd.read_csv('corridor.csv')
    curves=[]
    for row in samples.itertuples():
        if row.e>=1:continue
        z=np.array([getattr(row,'z'+str(i)) for i in range(6)])
        h=m.pred(z)[3]
        ra,de=radec(h)
        d=y.copy()
        d['ra']=ra;d['dec']=de
        east,north=velocity(d)
        curves.append(dict(vr=row.vr,cost=row.chi,e=row.e,east=east,north=north,ra=ra[0],dec=de[0]))
    pd.DataFrame(curves).to_csv(review/'locus.csv',index=False)

def neighbors():
    y=combined().iloc[6:].copy()
    points=[('pilot','FY54?',*velocity(y))]
    k=pd.read_csv('dynamics/keda-reference.csv')
    for key,d in k.groupby('source'):
        points.append(('Keda',key,*velocity(d)))
    with zipfile.ZipFile(WAI) as f:
        wx=pd.read_csv(io.BytesIO(f.read(next(x for x in f.namelist() if x.endswith('catalogue_pub.csv')))))
    for r in wx[wx.pointing=='P1'].itertuples():
        a=np.deg2rad(r.pa_deg)
        points.append(('Waikar',r.id,r.rate_arcsec_per_hr*np.sin(a),r.rate_arcsec_per_hr*np.cos(a)))
    p=pd.DataFrame(points,columns=['source','body','east','north'])
    p.to_csv(review/'neighbor-rates.csv',index=False)

def check():
    d=pd.read_csv(review/'locus.csv')
    p=pd.read_csv(review/'neighbor-rates.csv')
    v=d[['east','north']].values
    w=p[['east','north']].values
    delta=norm(w[:,None,:]-v).min(axis=1)
    p['nearest']=delta
    p=p.sort_values('nearest')
    print(p.head(8).round(5).to_string(index=False))
    print('locus east, north',v.min(axis=0),v.max(axis=0))
    p.to_csv(review/'rate-check.csv',index=False)
if __name__=='__main__':
    model();neighbors();check()
