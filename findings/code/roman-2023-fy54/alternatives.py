"""Test nearby published Roman tracks against 2023 FY54 ground records.
Also test Keda's identification of (131696) 2001 XT254 with the same observer machinery."""
from joint import *
def keda(i):
    kd=pd.read_csv(src/'detections.csv')
    k=kd[kd.id==f'SH-R1020-{i:03d}'].reset_index(drop=True)
    u=Time(k.exposure_start_utc.to_list(),scale='utc').mjd+154.961/86400.
    t=Time(u,format='mjd',scale='utc')
    q=pd.DataFrame(dict(source=k.id,utc=u,t=t.tdb.mjd,ra=k.ra_deg,dec=k.dec_deg,site='289',filter=k['filter'],det=k.detector))
    q[['ox','oy','oz']]=vector('-211')(q.t.values)
    return q
def assess(q,g,w,star,role,seed='nominal',apply=True):
    m=fit(q,ground_error=.35,roman_error=.06)
    R=norm(m.pred(star)[0][w]);r0=m.pred(star)[0][w]
    time=(q.t.values[w]-q.t.values[w].mean())*24.
    v0=norm(np.polyfit(time,r0,1)[0])
    if apply:
        state,r,D,K,H=m.run(star,quiet=True,nfev=24)
    else:
        state=star;r,D,K,H=m.pred(star)
    z0=norm(r[g]);z1=norm(r[w])
    dv=norm(np.polyfit(time,r[w],1)[0])
    el=elements(state)
    gr=np.sqrt(np.mean(r[g]**2));wr=np.sqrt(np.mean(r[w]**2))
    return dict(role=role,seed=seed,nprior=g.sum(),nwfi=w.sum(),start_offset=np.median(R),start_rate=v0,grms=gr,wrms=wr,
        gmax=z0.max(),wmax=z1.max(),d_rate=dv,scaled_cost=((r[g]/.35)**2).sum()+((r[w]/.06)**2).sum(),
        a=el['a'],e=el['e'],q=el['peri'],pass_test=bool(gr<.35 and wr<.06 and z0.max()<1. and el['e']<1.))
def known():
    data=ground('2001 XT254')
    wfi=keda(6)
    d=pd.concat([data,wfi],ignore_index=True)
    d.to_csv('dynamics/xt254-directions.csv',index=False)
    w=(d.site=='289').values;g=~w
    start=kepler('2001 XT254')
    rec=[]
    for label,z,active in [('MPCORB',start,False),('prior',fit(data).run(start,quiet=True)[0],False),('joint',start,True)]:
        v=assess(d,g,w,z,label,apply=active)
        rec.append(v)
        print('XT254',label,*(round(v[k],5) for k in ('start_offset','grms','wrms','gmax','wmax','d_rate')),flush=True)
    pd.DataFrame(rec).to_csv('dynamics/xt254.csv',index=False)
def alternatives():
    x=pd.read_csv('corridor.csv')
    seeds=[]
    for p in [2.1,0.,-2.,-3.9,3.9]:
        row=x.iloc[np.argmin(abs(x.vr.values-p))]
        seeds.append((f'{row.vr:.4f}',row[['z'+str(i) for i in range(6)]].values.astype(float)))
    g=ground('2023 FY54')
    y=[]
    for i in [0,12]+[n for n in range(6,21) if n!=12]:
        if i==0:sky=combined().iloc[6:].copy()
        else:sky=keda(i)
        name='FY54-recovery' if i==0 else sky.source.iloc[0]
        d=pd.concat([g,sky],ignore_index=True)
        w=(d.site=='289').values
        for base,z in seeds:
            obs=assess(d,~w,w,z,name,seed=base)
            y.append(obs)
            print(name,base,'rms gr,wfi,d_rate,e',*(round(obs[k],4) for k in ['grms','wrms','d_rate','e']),obs['pass_test'],flush=True)
        pd.DataFrame(y).to_csv('dynamics/assignments.csv',index=False)
    a=pd.DataFrame(y).sort_values('scaled_cost').drop_duplicates('role')
    a.to_csv('dynamics/best-assignments.csv',index=False)
def directions():
    z=combined()
    w=z[z.site=='289'];q=pd.concat([keda(i) for i in range(6,21)],ignore_index=True)
    q.to_csv('dynamics/keda-reference.csv',index=False)
    print('Keda prior',len(q),len(q.source.unique()))
    dt=np.polyfit((w.utc.values-w.utc.mean())*24.,np.c_[w.ra.values*np.cos(np.deg2rad(w.dec.mean())),w.dec.values]*3600,1)[0]
    print('velocity',dt,norm(dt))
if __name__=='__main__':directions();known();alternatives()
