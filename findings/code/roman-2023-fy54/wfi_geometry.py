from archivevisits import *
from scipy.spatial import ConvexHull
def gate():
    x=pd.read_csv('archive/wfi-inventory.csv')
    a=x[x.detector.notna()].reset_index(drop=True)
    start=pd.to_datetime(a.exposure_start_time).to_numpy()
    t=Time(start,format='datetime64',scale='utc')+(a.exposure_time.values/2+1.581235)*u.s
    d=geocentre(t);d['site']='289'
    v=vector('-211')
    assert d.t.min()>=v.x.min() and d.t.max()<=v.x.max(), 'Extend Roman vectors for additional epochs'
    d[['ox','oy','oz']]=v(d.t.values)
    m=fit(d)
    H=m.pred(state()[0])[-1]
    xy=np.c_[*radec(H)]
    hit=[]
    for i,row in a.iterrows():
        vertices=np.asarray(row.s_region.split()[2:],float).reshape((-1,2))
        scale=3600.*np.array([np.cos(np.deg2rad(xy[i,1])),1.])
        edge=(vertices-xy[i])*scale;cv=ConvexHull(edge)
        margin=-cv.equations[:,2].max()
        hit.append(dict(name=row.fileSetName,program=row.program,utc=t.utc.mjd[i],ra=xy[i,0],dec=xy[i,1],margin_arcsec=margin))
    h=pd.DataFrame(hit).sort_values('margin_arcsec',ascending=False)
    print(len(x),len(a),sum(h.margin_arcsec>0),'hits, nearest miss')
    print(h.iloc[:9].round(6).to_string(index=False))
    h.to_csv('archive/wfi-geometry.csv',index=False)
if __name__=='__main__':gate()
