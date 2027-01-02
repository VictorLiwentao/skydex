"""Comparison catalogs, no candidate cut selection from these data.
Use geocenter and conservative uncertainty ellipse for old unlinked ground detections.
MPCORB screen uses two-body propagation then an exact 9-mass check near the target.
"""
from archivevisits import *
from functools import lru_cache
from datetime import date
import gzip,hashlib,zipfile,io
MPC=Path(os.getenv('MPCORB','external/MPCORB.DAT.gz'))
ITF=Path(os.getenv('ITF','external/itf.gz'))
GIORGI=Path(os.getenv('GIORGI','external/Table_S5_linked_detections.csv'))
KEDA=Path(os.getenv('KEDA','prior/roman-1020-kbo-candidates/detections.csv'))
WAI=Path(os.getenv('WAI','reviews/roman-1020-moving-bodies-v1.0.zip'))
review=Path('reviews')
@lru_cache(maxsize=4000)
def day(y,m):
    return (date(int(y),int(m),1)-date(1858,11,17)).days-1
def itf_rows(fn):
    keep=[]
    total=dropped=bad=valid=0
    with gzip.open(fn,'rb') as inp:
        for total,line in enumerate(inp,1):
            if line[14:15] in (b'v',b's',b'R',b'r') or not b'1990'<=line[15:19]<=b'2026':
                dropped+=1;continue
            if not b'05'<=line[32:34]<=b'11':
                # 1990-2026 projected directions lie in this conservative RA interval.
                valid+=1;continue
            try:
                y,m,d=line[15:32].split()
                mjd=day(y,m)+float(d)
                assert line[44:45] in (b'+',b'-')
                ra=15*(int(line[32:34])+int(line[35:37])/60+float(line[38:44])/3600)
                dec=(int(line[45:47])+int(line[48:50])/60+float(line[51:56])/3600)*(1 if line[44:45]==b'+' else -1)
                if not 47890<=mjd<61410 or not 0<=ra<360 or not abs(dec)<=90:raise ValueError()
                keep.append((total,line[5:12].strip().decode(),line[77:80].decode(),mjd,ra,dec));valid+=1
            except (UnicodeDecodeError,ValueError,AssertionError,OverflowError):bad+=1
            if len(keep)>=20000:
                yield keep;keep=[]
        if keep:yield keep
    print('ITF lines,excluded by date/type,RA-preselected bad,passing initial rules',total,dropped,bad,valid)
def itf():
    d=np.arange(47885.,61415.)
    q=forecast(Time(d,format='mjd',scale='utc'),role='loose')
    assert q.pta.min()>80 and q.pta.max()<175
    print('RA range',q.pta.min(),q.pta.max(),'max major axis',q.sx.max())
    J=CubicSpline(d,q[['pta','ptd','sx','sy','ex','ey']].values)
    def residual(d):
        t=d.mjd.values
        a,b,sx,sy,ex,ey=J(t).T
        east=(d.ra.values-a)*3600*np.cos(np.deg2rad(b))
        north=(d.dec.values-b)*3600
        c=np.hypot(ex,ey);ex=ex/c;ey=ey/c
        m=(east*ex+north*ey)/np.hypot(sx,1.)
        n=(north*ex-east*ey)/np.hypot(sy,1.)
        r=np.hypot(m,n)
        z=d.copy()
        z['sma']=sx;z['smi']=sy;z['east']=east;z['north']=north;z['dist']=np.hypot(east,north);z['r']=r
        return z
    print('GIORGI SHA256',hashlib.sha256(GIORGI.read_bytes()).hexdigest())
    g=pd.read_csv(GIORGI).rename(columns={'ra_deg':'ra','dec_deg':'dec','mjd_mid_utc':'mjd'})
    g=residual(g)
    print('GIORGI total/within 10 conservative sigma/minr/minsep',len(g),sum(g.r<10),g.r.min(),g.dist.min())
    g.nsmallest(8,'r').to_csv(review/'giorgi-nearest.csv',index=False)
    with open(ITF,'rb') as f:print('ITF SHA256',hashlib.file_digest(f,'sha256').hexdigest())
    nearest=[]
    for rows in itf_rows(ITF):
        a=residual(pd.DataFrame(rows,columns=['row','identifier','station','mjd','ra','dec']))
        nearest.append(a[(a.r<100)|(a.dist<300)])
    s=pd.concat(nearest,ignore_index=True).sort_values('r')
    s.to_csv(review/'itf-near.csv',index=False)
    print('ITF conservative sigma cuts 3/5/10/100',*[sum(s.r<z) for z in [3,5,10,100]])
    print(s.head(7).round(4).to_string(index=False))
@lru_cache(maxsize=None)
def epoch(s):
    return (date((ord(s[0])-55)*100+int(s[1:3]),int(s[3],36),int(s[4],36))-date(1858,11,17)).days
def mpc_rows(file):
    total=bad=0;ready=False;keep=[]
    with gzip.open(file,'rt',errors='replace') as inp:
        for x in inp:
            if x.startswith('------'):ready=True;continue
            if not ready or not x.strip():continue
            total+=1
            try:
                M,w,O,i,e,n,a=map(float,x[26:103].split())
                t=epoch(x[20:25])
                if not 0<=e<1 or not 0<a or not 26000<t<65500:raise ValueError()
                keep.append((x[:7].strip(),x[166:194].strip(),t,M,w,O,i,e,a,x[194:].strip(),x[105:106],x[117:122].strip()))
            except Exception:
                bad+=1
                if bad<4:print('skipped',x[:103])
            if len(keep)>=15000:
                yield keep;keep=[]
    if keep:yield keep
    print('MPCORB rows, skipped',total,bad)
def plummer(d,t,obs):
    # Kepler prediction relative to the Sun plus the geometric motion of Roman.
    a=d.a.values;e=d.e.values
    m,w,O,i=np.deg2rad(d[['M','w','O','i']].values.T)
    c=np.cos;s=np.sin
    rot=np.array([[1,0,0],[0,c(eps),s(eps)],[0,-s(eps),c(eps)]])
    P=np.column_stack([c(w)*c(O)-s(w)*s(O)*c(i),c(w)*s(O)+s(w)*c(O)*c(i),s(w)*s(i)])@rot
    Q=np.column_stack([-s(w)*c(O)-c(w)*s(O)*c(i),-s(w)*s(O)+c(w)*c(O)*c(i),c(w)*s(i)])@rot
    def anomaly(M):
        M=(M+np.pi)%(2*np.pi)-np.pi
        E=np.where(M>=0,np.pi,-np.pi)
        for _ in range(17):E-=(E-e*s(E)-M)/(1-e*c(E))
        return E
    rate=np.sqrt(GM[0]/a**3)
    oc=sun.compute(t+2400000.5)/au-obs
    T=t-d.epoch.values
    dur=0.
    for _ in range(3):
        E=anomaly(m+(T-dur)*rate)
        X=(a*(c(E)-e))[:,None]*P+(a*np.sqrt(1-e*e)*s(E))[:,None]*Q
        L=X+oc;R=norm(L);dur=R/light
    v=(a*rate/(1-e*c(E)))[:,None]*(-s(E)[:,None]*P+(np.sqrt(1-e**2)*c(E))[:,None]*Q)
    E0=anomaly(m)
    x0=(a*(c(E0)-e))[:,None]*P+(a*np.sqrt(1-e*e)*s(E0))[:,None]*Q
    v0=(a*rate/(1-e*c(E0)))[:,None]*(-s(E0)[:,None]*P+(np.sqrt(1-e**2)*c(E0))[:,None]*Q)
    return R,L/R[:,None],v,x0,v0
def mpcorb():
    with open(MPC,'rb') as f:print('MPCORB SHA256',hashlib.file_digest(f,'sha256').hexdigest())
    d=combined().iloc[6:].reset_index(drop=True)
    row=d.iloc[2]
    t=row.t;obs=row[['ox','oy','oz']].to_numpy(dtype=float)
    vobs=vector('-211')(t,1)-sun.compute_and_differentiate(t+2400000.5)[1]/au
    n,A=axes(row.ra,row.dec)
    true=np.polyfit((d.t.values-t)*24,np.column_stack([d.ra*np.cos(np.deg2rad(row.dec)),d.dec])*3600,1)[0]
    print('target',row.ra,row.dec,t,true)
    records=[];nfar=nvery=0
    for rows in mpc_rows(MPC):
        a=pd.DataFrame(rows,columns=['packed','name','epoch','M','w','O','i','e','a','last','quality','nobs'])
        R,H,v,x0,v0=plummer(a,t,obs)
        w=norm(H-n)*sec
        far=a.a*(1+a.e)>12.
        nfar+=far.sum()
        nvery+=(R>=20.).sum()
        keep=(w<600)|(far&(w<7200))
        if not keep.any():continue
        near=a[keep].copy()
        near['delta']=R[keep];near['sep']=w[keep]
        near[['ra','dec']]=np.stack(radec(H[keep]),axis=1)
        vel=(v[keep]-vobs)@A.T/R[keep,None]*sec/24.
        near[['east','north']]=vel
        near['drate']=norm(vel-true)
        p,u=sun.compute_and_differentiate(near.epoch.values+2400000.5)
        near[['x','y','z','vx','vy','vz']]=np.column_stack([x0[keep]+p.T/au,v0[keep]+u.T/au])
        records.append(near)
    q=pd.concat(records,ignore_index=True).sort_values('sep')
    print('aphelion>12au/distance≥20au total',nfar,nvery)
    print('up to 600 arcsec',sum(q.sep<600),'w/drate<0.5',sum((q.sep<600)&(q.drate<.5)))
    print('aphelion>12au within 2deg of target')
    print(q.loc[(q.a*(1+q.e)>12),['packed','name','epoch','quality','last','nobs','sep','delta','drate']].round(3).head(15).to_string(index=False))
    q.to_csv(review/'known-near.csv',index=False)
    # N-body corrections only for nominally nearby entries whose element epoch matches e0.
    m=fit(d)
    results=[]
    for r in q.itertuples():
        if r.epoch!=e0:continue
        z=np.array([r.x,r.y,r.z,r.vx,r.vy,r.vz])
        res=m.pred(z)[0]
        dv=np.polyfit((d.t.values-t)*24,res,1)[0]
        results.append(dict(name=r.name,packed=r.packed,sep=norm(res[2]),drate=norm(dv),east=res[2,0],north=res[2,1]))
    r=pd.DataFrame(results).sort_values('sep')
    r.to_csv(review/'known-corrected.csv',index=False)
    print('corrected closest',r.head(7).round(3).to_string(index=False))
def roman_lists():
    z,C=state()
    kd=pd.read_csv(KEDA)
    kd['utc']=Time(kd.exposure_start_utc.to_list(),scale='utc').mjd+154.961/86400.
    with zipfile.ZipFile(WAI) as f:
        wx=pd.read_csv(io.BytesIO(f.read(next(x for x in f.namelist() if x.endswith('catalogue_pub.csv'))))).rename(columns={'epoch_mjd_utc':'utc'})
    for name,cat in [('keda',kd),('waikar',wx)]:
        h=cat[cat.utc.between(61337,61339)].reset_index(drop=True)
        t=Time(h.utc.values,format='mjd',scale='utc')
        q=geocentre(t)
        q['site']='289';q[['ox','oy','oz']]=vector('-211')(q.t.values)
        q[['ra','dec']]=h[['ra_deg','dec_deg']].values
        m=fit(q)
        sep=norm(m.pred(z)[3]-m.n)*sec
        h['sep']=sep
        print(name,len(cat),len(h),h.sep.min(),h.iloc[h.sep.argmin()].id)
        h.nsmallest(6,'sep').to_csv(review/(name+'-near.csv'),index=False)
if __name__=='__main__':
    for job in sys.argv[1:]:{'roman':roman_lists,'mpc':mpcorb,'itf':itf}[job]()
