"""Joint orbit and observer checks for the 2023 FY54 recovery."""
from corridor import *
from predict import target
from scipy.linalg import block_diag
from scipy.optimize._numdiff import approx_derivative
out=Path('dynamics');out.mkdir(exist_ok=True)
def crosscheck():
    rows=[]
    reference=target()
    for r in reference.itertuples():
        p=Path('raw',r.exp+'.head')
        if not p.is_file():continue
        b=p.read_bytes();head=b[:b.index(b'\xd3BLK')].decode()
        rec=head.split('ephemeris: {')[1].split('}')[0].replace('\n','')
        kv={a.split(':')[0].strip():a.split(':')[-1].strip() for a in rec.split(',')}
        assert kv['type']=='DEFINITIVE' and kv['ephemeris_reference_frame']=='ICRS/BCRS'
        tt=Time(float(kv['time']),format='mjd',scale='utc')
        x=np.array([float(kv['spatial_'+k]) for k in 'xyz'])
        v=np.array([float(kv['velocity_'+k]) for k in 'xyz'])
        V=vector('-211')
        t=tt.tdb.mjd
        m=json.loads(Path('cats',r.exp+'.json').read_text())
        start,end=[Time(m['roman.meta.exposure.'+s+'_time'],scale='utc').mjd for s in ['start','end']]
        mid=.5*(start+end)
        rows.append(dict(file=r.exp,mid=mid,delta_s=(mid-r.utc)*86400.,ephem=tt.mjd,delta_km=norm(V(t)*au-x),dv_ms=norm(V(t,1)*au/86400.-v)*1000))
    x=pd.DataFrame(rows)
    if len(x):
        print('Independent Roman vectors vs WFI headers')
        print(x.round(6).to_string(index=False))
        x.to_csv(out/'clock.csv',index=False)
    return x
def combined():
    g=ground('2023 FY54');w=target()
    p=pd.read_csv('predictions/observed.csv').drop_duplicates('exp').sort_values('utc')
    p=p[p.dist<.12].reset_index(drop=True)
    assert len(p)==6 and w.exp.iloc[1:].tolist()==p.exp.tolist()
    w=w.iloc[1:].copy()
    w['source']='2023 FY54'
    w[['ra','dec']]=p[['ra_psf','dec_psf']].values
    w['mAB']=p.mAB.values;w['sn']=p.sn.values
    d=pd.concat([g,w],ignore_index=True)
    return d
def geocentre(t):
    return pd.DataFrame(dict(site='500',source='prediction',utc=t.utc.mjd,t=t.tdb.mjd,ra=np.zeros(len(t))+156.742,dec=np.zeros(len(t))+9.652,**dict(zip(['ox','oy','oz'],earth(t.tdb.mjd).T))))
def covariance(q,g=.21,r=.025,night=0.,rom=0.,station=0.):
    b=(q.site=='289').values
    G=np.diag(np.where(b,r**2,g**2))
    same=q.site.values[:,None]==q.site.values
    floor=np.floor(q.utc.values)
    on=floor[:,None]==floor
    G+=rom**2*(b[:,None]&b)+night**2*(on&same&~b)+station**2*(same&~b)
    return G
def estimate(m,z,idx,C,F=None,anchor=None,quiet=True,max_n=18):
    W=np.linalg.inv(np.linalg.cholesky(C[np.ix_(idx,idx)]))
    F=np.eye(6) if F is None else F
    anchor=np.zeros(6) if anchor is None else anchor
    fun=lambda x:(W@m.pred(anchor+F@x)[0][idx]).ravel()
    jac=lambda x:np.einsum('ij,jab->iab',W,m.pred(anchor+F@x)[1][idx]@F).reshape(-1,F.shape[1])
    res=least_squares(fun,F.T@(z-anchor),jac=jac,method='lm',x_scale='jac',max_nfev=max_n,ftol=2.e-10,xtol=2.e-13)
    v=anchor+F@res.x
    r,J,K,H=m.pred(v)
    Cstate=F@np.linalg.inv(res.jac.T@res.jac)@F.T
    return v,2*res.cost,Cstate,r,J,K,H
def uncertainty(z,C):
    f=lambda v:np.array(list(elements(v).values()))
    bp=approx_derivative(f,z,abs_step=np.array([1.e-5]*3+[1.e-9]*3))
    sig=np.sqrt(np.diag(bp@C@bp.T))
    return {'s_'+k:s for k,s in zip(elements(z),sig)}
def skyerr(D,C,h,ax):
    n,A=axes(*radec(h))
    P=A@np.linalg.pinv(ax)@D
    B=P@C@P.T
    lam,W=np.linalg.eigh(B)
    return np.sqrt(lam),W,B
def run():
    x=crosscheck()
    orig=combined()
    names=['2027-01-01','2027-02-20','2027-03-20','2027-11-01','2028-02-20','2020-01-01','2021-02-17','2016-03-01','2019-02-20']
    fore=geocentre(Time(names,scale='utc'))
    t0=6;tt=len(orig)
    d=pd.concat([orig,fore],ignore_index=True)
    d.to_csv(out/'directions.csv',index=False)
    m=fit(d);start=np.loadtxt('predictions/state.csv')
    rom=(d.site=='289').values
    ground_only=~rom&(d.site!='500').values
    allobs=ground_only|rom
    records=[];rows=[];times=[];mat=[]
    roles=[('baseline',allobs,{}),('old',ground_only,{}),('midpoint',ground_only|(d['filter']=='f129').values,{}),('no-training',ground_only|(rom&~d['filter'].isin(['f129','f106']).values),{}),('common',allobs,dict(rom=.05,night=.10)),('loose',allobs,dict(g=.35,r=.05,rom=.10,night=.15,station=.10)),('wide',allobs,dict(g=.5,r=.08,rom=.2,night=.2,station=.2)),('old-loose',ground_only,dict(g=.35,r=.05,rom=.10,night=.15,station=.10))]
    for night in sorted(set(np.floor(orig.utc.values))):
        roles.append(('omit-'+str(int(night)),allobs&(np.floor(d.utc.values)!=night),{}))
    for role,idx,kwargs in roles:
        z,chi,C,r,J,K,H=estimate(m,start,idx,covariance(d,**kwargs))
        el=elements(z)
        sigma=uncertainty(z,C)
        records.append(dict(role=role,fit=idx.sum(),cost=chi,dof=2*idx.sum()-6,
                grms=np.sqrt(np.mean(r[ground_only]**2)),rrms=np.sqrt(np.mean(r[rom]**2)),
                gmax=norm(r[ground_only]).max(),rmax=norm(r[rom]).max(),
                r2026=norm(K[6,:3]-m.planets(m.t[6])[0]),
                **el,**sigma,**{'z'+str(i):k for i,k in enumerate(z)}))
        print(role,'chi,rms ground/roman,au,a,e,q,sa',np.round([chi,records[-1]['grms'],records[-1]['rrms'],records[-1]['r2026'],el['a'],el['e'],el['peri'],sigma['s_a']],5),flush=True)
        for j,c in enumerate(C):
            mat.append(dict(role=role,axis=j,**{'c'+str(k):x for k,x in enumerate(c)}))
        if role in ('baseline','old','common','loose','wide','old-loose','midpoint','no-training'):
            for i,row in enumerate(d.itertuples()):
                ra,de=radec(H[i])
                # Derivatives with respect to the actual forecast direction.
                vel=K[i,3:6];u=H[i];D=K[i,6:24].reshape(3,6)
                D=D-np.outer(vel,u@D)/(light+u@vel)
                _,A=axes(ra,de)
                P=A@D*sec/norm(K[i,:3]-m.obs[i])
                B=P@C@P.T
                lam,W=np.linalg.eigh(B)
                pred=dict(role=role,utc=row.utc,site=row.site,ra=ra,dec=de,sminor=np.sqrt(lam[0]),smajor=np.sqrt(lam[1]),pa=np.rad2deg(np.arctan2(W[0,1],W[1,1]))%180.)
                if i<tt:
                    rows.append(dict(**pred,obs=i,used=idx[i],east=r[i,0],north=r[i,1]))
                else:times.append(dict(**pred,date=names[i-tt]))
        pd.DataFrame(records).to_csv(out/'solutions.csv',index=False)
        pd.DataFrame(rows).to_csv(out/'residuals.csv',index=False)
        pd.DataFrame(times).to_csv(out/'forecasts.csv',index=False)
        pd.DataFrame(mat).to_csv(out/'covariance.csv',index=False)
    print('2027-02-20 geocentre linearized sky errors')
    b=pd.DataFrame(times)
    print(b[b.date=='2027-02-20'].round(5).to_string(index=False))
if __name__=='__main__':run()
