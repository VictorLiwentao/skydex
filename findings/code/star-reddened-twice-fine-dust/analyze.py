"""Two reddening fadings of Gaia DR4 4126127222472805120: depth in each band and how steeply it rises towards the blue."""
import json,sys,numpy as np,pandas as pd
D=sys.argv[1] if len(sys.argv)>1 else '.'
mad=lambda v:1.4826*np.median(np.abs(v-np.median(v)))
yr=lambda m:2000+(m-51544.5)/365.25
R={}
g=pd.read_csv(f'{D}/gaia_dr4_epoch_photometry.csv');g['mjd']=g.jd_tcb-2400000.5;b=g[g.mjd<57600]
for c,n in(('g_flux','G'),('bp_flux','BP'),('rp_flux','RP')): g[n]=-2.5*np.log10(g[c]/b[c].median())
sig={n:mad(g[n][g.mjd<57600].dropna()) for n in('G','BP','RP')};R['gaia_scatter_mag']=sig
g['visit']=(g.mjd*2).round();v=g.groupby(g.mjd.round()).agg(mjd=('mjd','mean'),n=('G','size'),G=('G','mean'),BP=('BP','mean'),RP=('RP','mean'))
v['date']=[str((pd.Timestamp('1858-11-17')+pd.Timedelta(days=m)).date()) for m in v.mjd]
e=v[(v.mjd>57600)&(v.G>.03)];print(e.round(3).to_string());R['gaia_fadings']=e.round(4).to_dict('records')
q=e[(e.mjd<57850)].dropna()
def slope(x,y,sx,sy):   # y = k x through zero, errors on both
    k=1.
    for _ in range(30): w=1/(sy**2+k*k*sx**2);k=np.sum(w*x*y)/np.sum(w*x*x)
    return k,1/np.sqrt(np.sum(w*x*x))
n=np.sqrt(q.n.values)
k,s=slope(q.RP.values,q.BP.values,sig['RP']/n,sig['BP']/n);R['A_BP/A_RP_2017']=[k,s]
z=pd.read_csv(f'{D}/ztf_dr24.csv');z=z[(z.catflags==0)&(z.magerr<.05)];N={}
for f,l in((1,'g'),(2,'r')):
    x=z[z.fid==f];x=x[x.oid==x.oid.mode()[0]];h=x[(x.hmjd>59650)&(x.hmjd<60300)].mag;R[f'ztf_{l}_base']=[h.median(),mad(h)]
    N[l]=(x.mag-h.median()).groupby(x.hmjd.round()).median()
j=pd.concat(N,axis=1).dropna();j=j[(j.index>60750)&(j.index<60920)]
k2,s2=slope(j.r.values,j.g.values,R['ztf_r_base'][1],R['ztf_g_base'][1]);R['A_g/A_r_2025']=[k2,s2,len(j)]
i=j.g.idxmax();top=j[(j.index>60825)&(j.index<60865)];R['ztf_2025']=dict(deepest_mjd=float(i),deepest_year=round(yr(i),2),g=float(top.g.median()),r=float(top.r.median()),max_g=float(j.g.max()),max_r=float(j.r.max()))
p=lambda k,l1,l2:float(np.log(k)/np.log(l2/l1));R['power_index']=dict(gaia_2017=p(k,.5387,.7667),ztf_2025=p(k2,.4746,.6367),interstellar_gaia=p(1.002/.589,.5387,.7667))
w=pd.read_csv(f'{D}/neowise.csv');w=w[(w.qual_frame>0)&(w.qi_fact>=.5)&(w.saa_sep>0)];w['v']=(w.mjd-56600)//100
w=w.groupby('v').agg(mjd=('mjd','mean'),n=('mjd','size'),w1=('w1mpro','median'),w2=('w2mpro','median')).query('n>=5');w['yr']=yr(w.mjd);w['d1']=w.w1-w.w1.median();w['d2']=w.w2-w.w2.median();print(w.round(3).to_string());R['neowise']=dict(rows=w[['yr','d1','d2','n']].round(4).to_dict('records'),scatter_w1=mad(w.w1),scatter_w2=mad(w.w2))
ps=pd.read_csv(f'{D}/panstarrs_dr2.csv');ps['m']=-2.5*np.log10(ps.psfFlux)+8.9;R['panstarrs_2009_2014_scatter_mag']={'grizy'[f-1]:round(float(mad(x.m)),4) for f,x in ps.groupby('filterID')}
json.dump(R,open(f'{D}/results.json','w'),indent=1,default=float);print(json.dumps({k:v for k,v in R.items() if k not in('gaia_fadings','neowise')},indent=1,default=float))
