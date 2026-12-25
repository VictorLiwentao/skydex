"""Depth of the 2018 eclipse of Gaia DR4 476266041536036864 in every band, its recovery, and the periods the data rule out."""
import json,sys,numpy as np,pandas as pd
from scipy.optimize import curve_fit
D=sys.argv[1] if len(sys.argv)>1 else '.'
g=pd.read_csv(f'{D}/gaia_dr4_epoch_photometry.csv');z=pd.read_csv(f'{D}/ztf_dr24.csv');w=pd.read_csv(f'{D}/neowise.csv');R={}
g['mjd']=g.jd_tcb-2400000.5
# Gaia: baseline = transits before 2017-11-06
b=g[g.mjd<58063]
base={c:b[c].median() for c in('g_flux','bp_flux','rp_flux')};rms={c:1.4826*np.median(abs(b[c].dropna()/base[c]-1)) for c in base}
R['gaia_baseline_rms_pct']={c:round(100*v,2) for c,v in rms.items()};R['n_gaia_before']=int(len(b))
rows=[]
for a,bb,lab in((58156,58159,'2018-02-08'),(58181,58183,'2018-03-04'),(58210,58213,'2018-04-03'),(58331,58362,'2018-08'),(58380,58600,'2018-09 to 2019-04'),(58600,58900,'2019-05 to 2020-01')):
    s=g[(g.mjd>a)&(g.mjd<bb)];r={'date':lab,'n':len(s)}
    for c in base:
        v=(1-s[c]/base[c]).dropna()
        if len(v): r[c]=round(100*v.mean(),2);r[c+'_err']=round(100*rms[c]/np.sqrt(len(v)),2)
    rows.append(r)
T=pd.DataFrame(rows);R['gaia_depth_pct']=rows;print(T.to_string())
# NEOWISE
w=w[(w.qual_frame>0)&(w.qi_fact>=.5)&(w.saa_sep>0)];w['visit']=((w.mjd-56600)//100).astype(int);wr=[]
v=w.groupby('visit').agg(mjd=('mjd','mean'),n=('mjd','size'),w1=('w1mpro','median'),w2=('w2mpro','median'),s1=('w1mpro','std'),s2=('w2mpro','std'));v=v[v.n>=5]
o=v[(v.mjd<58100)|(v.mjd>58500)]
for m in('w1','w2'):
    m0=o[m].median();sc=1.4826*np.median(abs(o[m]-m0))
    for k,lab in((58159,'2018-02-10'),(58368,'2018-09-07')):
        q=v.iloc[np.argmin(abs(v.mjd-k))];wr.append(dict(band=m,date=lab,depth_pct=round(100*(1-10**(-.4*(q[m]-m0))),1),err=round(92*sc,1),visit_scatter_mag=round(sc,4),n=int(q.n)))
R['neowise']=wr;print(pd.DataFrame(wr))
# ZTF
z=z[(z.catflags==0)&(z.magerr<.05)];zr={}
for f,n in((1,'g'),(2,'r')):
    q=z[(z.fid==f)&(z.oid==z[z.fid==f].oid.mode()[0])];m0=q[q.hmjd>58850].mag.median();sd=1.4826*np.median(abs(q[q.hmjd>58850].mag-m0))
    e=lambda a,b:(lambda s:[round(100*(1-10**(-.4*(s.median()-m0))),2),round(92*sd/np.sqrt(len(s)),2),len(s)] if len(s) else None)(q[(q.hmjd>a)&(q.hmjd<b)].mag)
    zr[n]=dict(base=round(m0,3),scatter=round(sd,4),apr2018=e(58210,58220),jul_sep2018=e(58300,58385),oct_dec2018=e(58385,58500),y2019=e(58500,58850),y2020on_yearly=[e(58850+365*i,59215+365*i) for i in range(6)])
R['ztf_depth_pct']=zr;print(json.dumps(zr))
# recovery
S=pd.concat([g[(g.mjd>58150)].assign(d=lambda x:1-x.g_flux/base['g_flux'])[['mjd','d']]])
f=lambda t,A,tau,c:A*np.exp(-(t-58157)/tau)+c
s=S[S.mjd<58600];p,cv=curve_fit(f,s.mjd,s.d,p0=(.2,40,.012));R['recovery']=dict(depth_pct=round(100*p[0],1),e_fold_days=round(p[1],1),err=round(cv[1,1]**.5,1),residual_2018_19_pct=round(100*p[2],2));print(R['recovery'])
# period limits: would the first 60 d after 2018-02-08 (dimmed >= 8 percent) have been seen at another cycle?
ps=pd.read_csv(f'{D}/panstarrs_dr2.csv');obs=np.sort(np.r_[g.mjd.values,z.hmjd.values,v.mjd.values,ps.obsTime.values]);obs=obs[(obs<58063)|(obs>58290)]
P=np.arange(200,6000.);seen=np.zeros(len(P),bool)
for i,pp in enumerate(P):
    for k in range(-20,21):
        if k==0: continue
        a=58157.5+k*pp
        if a>obs[-1] or a+60<obs[0]: continue
        if np.any((obs>a)&(obs<a+58)): seen[i]=True;break
al=P[~seen];R['periods_days']=dict(first_allowed=[float(x) for x in al[:3]],all_excluded_below=float(al[0]),fraction_excluded_below_2900=round(float(seen[P<2900].mean()),3),excluded_fraction_2900_5000=round(float(seen[(P>=2900)&(P<5000)].mean()),3),obs_span=[float(obs[0]),float(obs[-1])]);print(R['periods_days'])
runs=np.split(al,np.where(np.diff(al)>1)[0]+1);print([(r[0],r[-1]) for r in runs][:40])
R['allowed_runs_days']=[[float(r[0]),float(r[-1])] for r in runs]
json.dump(R,open(f'{D}/results.json','w'),indent=1,default=float)
