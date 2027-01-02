"""Offline checks of the Roman source and blind-filter prediction. For orbits see dynamical/check.py."""
import hashlib
from expand import expand
expand()
from within_exposure import *

def get(name):
    return pd.read_csv(root/(name+'.csv'),float_precision='round_trip')

def verify_footprints():
    for line in Path('forecast.txt').read_text().splitlines():
        code,path=line.split()
        if path.endswith('.py'):continue # Original working scripts have been made portable.
        assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==code,path
    w=reference()
    q=pd.read_csv('predictions/observed.csv').drop_duplicates('exp').set_index('exp').loc[w.exp]
    en=(q[['ra_psf','dec_psf']].to_numpy()-w[['ra','dec']].to_numpy())*3600.
    en[:,0]*=np.cos(np.deg2rad(w.dec.values))
    r=norm(en)
    assert np.max(abs(r-q.dist.values))<1e-5
    assert r[0]>2. and np.max(r[1:])<.018
    print('Held-out F158, F184 and F087 residuals (arcsec)',np.round(r[-3:],5))
    a=get('translation-tests').query('mode=="forward" & radius==.12').set_index('tag')
    assert a.loc['actual','all6']==1 and a.loc[['grid','F106'],'all6'].sum()==0
    print('Shifted matches in all six bands')
    print(a[['total','pair','late3','all6']].to_string())
    p=get('static')
    off=p[p.band!=p['at']]
    print(len(off),'checks at other visit positions, max |S/N|',round(abs(off.sn).max(),3))
    assert len(off)==42 and abs(off.sn).max()<2.7
    assert not (get('illumination').sn>4.).any()

def fit_profile(band,kind,psf,setup,stats,data):
    row=stats[(stats.band==band)&(stats.test==('nominal' if kind=='cal' else 'endpoint'))].iloc[0]
    d=data[(data.band==band)&(data.kind==kind)]
    p=profile(setup,d.u.values,d.v.values,c=(0.,0.),timing='nominal' if kind=='cal' else 'flat')
    assert np.allclose(p,d.profile,rtol=1.e-7,atol=1.e-8)
    X=np.column_stack((p,np.ones(len(d)),d.u,d.v))
    z=d.dnps.values
    variance=np.full(len(d),row.noise**2)
    for _ in range(3):
        C=np.linalg.inv((X.T/variance)@X)
        beta=C@((X.T/variance)@z)
        variance=row.noise**2+np.maximum(0.,p*beta[0])/(setup.step*96.*1.7)
    value=beta[0]*setup.conv
    score=beta[0]/np.sqrt(C[0,0])
    assert np.all(d.dq==0)
    assert np.isclose(value,row.F,atol=1.e-4) and np.isclose(score,row.sn,atol=1.e-6)
    return value,score

def verify_count_rates():
    stars=get('increment-stars')
    data=get('increment-cores')
    coeff=get('optics')
    stats=get('forced')
    core=get('profiles')
    measured=[]
    for row in get('coordinates').itertuples():
        band=row.band
        k=np.zeros((97,97))
        k[20:77,20:77]=coeff[coeff.band==band].sort_values('y').iloc[:,2:].values
        setup=NS(ns=(1,1,2,4,6,10,12,12,12,12,10,8,4,2,1),v=np.array([row.vx,row.vy])/96.,
                 step=3.16247,conv=row.conv,kernels=[None,k])
        R=response(setup)
        a=stars.query('band==@band and label==-1').iloc[0]
        field=stars.query('band==@band and label!=-1')
        y=data[data.band==band]
        z=NS(u=y.u.values,v=y.v.values,z=y[['early','late']].values.T,noise=[a.noise1,a.noise2])
        result=compare(k,R,z)
        p=project(pd.DataFrame([result]),R,field).iloc[0]
        assert abs(p.along-a.along)<.0002 and abs(p.across-a.across)<.0002
        assert not p.early_edge and not p.late_edge
        flux,sn=fit_profile(band,'cal',k,setup,stats,core)
        raw,snraw=fit_profile(band,'raw',k,setup,stats,core)
        measured.append(dict(band=band,cal_nJy=flux,cal_sn=sn,endpoint_sn=snraw,expected=p.expected,
                             along=p.along,across=p.across,field=len(field)))
    f=pd.DataFrame(measured)
    print('Independent fits of the two ramp increments, in native pixels')
    print(f.round(4).to_string(index=False))
    b=f.query('band!="f213"')
    assert len(b)==6 and min(b.along)>.0
    t=b[['expected','along','across']].mean()
    print('Means without F213',t.round(4).to_dict())
    tests=get('increment-adds').query('band!="f213"')
    trials=tests.groupby(['sign','trial'])[['along','across']].mean()
    original=get('increment-checks').set_index(['sign','trial'])
    assert np.max(np.abs(trials.values-original.values))<.00001
    for sign,d in trials.groupby(level=0):
        count=int(np.sum(d.along>=t.along))
        assert len(d)==256 and (count==0 if sign<=0 else count>0)
        print('Injected direction',sign,':',count,'out of',len(d),'at least as far along')


def orbit_checks():
    table=pd.read_csv('observations.csv')
    ground=table.query('site!=289')
    assert len(ground)==6 and len(table)==12
    print('Observation spans in days',np.ptp(ground.utc),np.ptp(table.utc))
    tab=pd.read_csv('dynamics/elements.csv')
    old=tab[(tab.role=='old')&(tab.center=='barycentric')].iloc[0]
    new=tab[(tab.role=='baseline')&(tab.center=='barycentric')].iloc[0]
    hel=tab[(tab.role=='baseline')&(tab.center=='heliocentric')].iloc[0]
    print('Barycentric semimajor axes at JD',old.epoch,old.a,new.a,'new heliocentric',hel.a)
    d=pd.read_csv('dynamics/checks.csv')
    print('Full data timing and centroid checks, largest change to heliocentric a',
          abs(d[d.withheld==0].a-hel.a).max())
    assert np.max(abs(d[d.withheld==0].a-hel.a))<.001
    p=pd.read_csv('dynamics/profile.csv')
    width=lambda role,limit='free':np.ptp(p[(p.role==role)&(p.delta==1.)&(p.limit==limit)].offset)
    print('2027 February projected width, standard',width('old'),width('baseline'))
    print('2027 February projected width, loose and bound',width('old-loose','bound'),width('loose'))
    a=pd.read_csv('dynamical/angles.csv')
    for test in ['forward','back']:
        g=a[(a.test==test)&(a.name=='ground')].iloc[0]
        b=a[(a.test==test)&a.ensemble]
        print(test,'11:3 total degrees for ground nominal orbit',g.c11_3_0_total,
              'minimum total turns for the joint ensemble',b.c11_3_0_total.min()/360.,
              'minimum 3:1 turns',b.c3_1_0_total.min()/360.)
        assert len(b)==52 and b.min11.min()>360. and b.min3.min()>360.
    w=pd.read_csv('dynamical/profile.csv')
    print('Fixed-axis chi-square penalties at a=71.5 au',w[w.A==71.5].set_index('label').delta.round(3).to_dict())
    # Check that the dynamical companion uses the same target measurements.
    companion=pd.read_csv('dynamical/points.csv')
    companion=companion[companion.source!='alternative'].sort_values('mjd')
    assert np.max(abs(companion.mjd.values-table.utc.values))<1.e-8
    assert np.max(abs(companion[['ra','dec']].values-table[['ra','dec']].values))<1.e-9
    astrometry=pd.read_csv('reviews/astrometry-list.csv')
    nearest=pd.read_csv('reviews/astrometry-near.csv').distance.min()
    print('Skydex ADES rows',astrometry.n.sum(),'nearest separation',nearest)
    print('VST nominal 16 February 2020 and translated comparisons')
    a=pd.read_csv('omega/tests.csv')
    t=a[(a['mode']=='forward')&(~a.loose)]
    v=t.iloc[0]
    print(v.central,'matched S/N,',sum(t.central.values[1:]>=v.central),'of',len(t)-1,'as large')
    print(v.peak,'after optimizing,',sum(t.peak.values[1:]>=v.peak),'as large')
    dec=pd.read_csv('decam/forced-summary.csv')
    print(dec[(dec.control=='sky')&(dec.group.str.startswith('20'))][['group','fixed','stronger','valid']].to_string(index=False))


if __name__=='__main__':
    verify_footprints()
    verify_count_rates()
    orbit_checks()
