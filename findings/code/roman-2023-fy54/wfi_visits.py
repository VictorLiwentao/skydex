from archivevisits import *
from groundsearch import request
from scipy.spatial import ConvexHull
base='https://mast.stsci.edu/search/roman_wfi/api/v0.1/search'
root=Path('archive')
def query(name,a,b,radius):
    opts={'target':[f'{a:.7f} {b:.7f}'],'radius':round(radius,3),'radius_units':'arcminutes','limit':4000,
      'select_cols':['program','fileSetName','ra','dec','pass','exposure_start_time','detector','optical_element','exposure_time','s_region']}
    if request(name+'.json','POST',base,json=opts):
        d=json.loads((root/(name+'.json')).read_text())
        print(name,'catalog rows',len(d.get('results',[])),str(d.get('messages',''))[:200],flush=True)
        if len(d.get('results',[]))>=4000:return False
        return True
    return False
def visits():
    t=Time(np.arange(61165.,61406.),format='mjd',scale='utc')
    d=forecast(t)
    d['date']=t.utc.isot
    print(d.iloc[::30][['date','pta','ptd']].to_string(index=False))
    if not query('wfi-center',156.74221,9.65234,.5):return
    m=d[['pta','ptd']].mean()
    a,b=m.values
    w=np.array([np.cos(np.deg2rad(b)),1.])*60.
    R=norm((d[['pta','ptd']].values-m.values)*w).max()+3.
    for i in range(0,len(d),42):
        p=d.iloc[i:i+42][['pta','ptd']].values
        x,y=p.mean(axis=0)
        r=norm((p-[x,y])*w).max()+3.
        if not query('wfi-chunk'+str(i),x,y,r):break
def screen():
    rec=[]
    for n in sorted(root.glob('wfi-*.json')):
        t=json.loads(n.read_text())
        rec+=t.get('results',[])
    if not rec:return
    d=pd.DataFrame(rec).drop_duplicates('fileSetName').sort_values('exposure_start_time')
    print('unique',len(d),d.program.value_counts(),flush=True)
    print(d.iloc[0].to_string()[:450])
    d.to_csv('archive/wfi-inventory.csv',index=False)
if __name__=='__main__':visits();screen()
