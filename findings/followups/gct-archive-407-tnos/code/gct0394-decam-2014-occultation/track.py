"""Conditional geometric shadow center and cross-track sensitivity, not local circumstances."""
from geometry import *
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
def path():
 d=pd.read_csv('passages.csv',dtype={'source_id':str})
 o=pd.read_csv('forecast-tests.csv',dtype={'id':str})
 t=d[d.source_id=='4064105283421045760'].iloc[0]
 out=[]
 for key,q in [('late',[-1,0,1]),('gct',[0]),('with_separate_2025',[0])]:
  a=o[(o.id==t.source_id)&(o.model==key)].iloc[0]
  x=np.linspace(a.mjd-.025,a.mjd+.025,51)
  f=CubicSpline(x,geocentric(key,x))
  rate=unit(measure(f,a.mjd+.001,t)-measure(f,a.mjd-.001,t))
  normal=np.array([-rate[1],rate[0]])
  for dev in q:
   for s in np.arange(-300,301,2):
    tm=a.mjd+s/86400
    dx=measure(f,tm,t)+dev*a.sig*normal
    row=dict(mjd=tm,r=f(tm)[3],east=dx[0],north=dx[1])
    w=location(row,t)
    out.append(dict(model=key,dev=dev,seconds_from_closest=s,**row,**w))
 r=pd.DataFrame(out)
 r.to_csv('june-track.csv',index=False)
 for (k,j),g in r.dropna().groupby(['model','dev']):
  print(k,j,g.iloc[[0,len(g)//2,-1]][['seconds_from_closest','lat','lon','sun_alt']].round(1).values.tolist())
 return r
def graph(d):
 bg='#08121e';water='#102535';ink='#f4f8f9';text='#b2c7d5';aqua='#66e2ce';orange='#fdb274'
 fig=plt.figure(figsize=(12,7.2),dpi=146,facecolor=bg)
 fig.text(.057,.908,'Where GCT0394 could pass in front of a bright star',fontsize=24,weight='bold',color=ink)
 fig.text(.057,.854,'14 June 2027   /   Gaia DR3 4064105283421045760   /   G = 9.36   /   Model comparison',color=text,fontsize=13)
 ax=fig.add_axes([.065,.246,.875,.544],facecolor=water)
 proj=lambda x:(x+320)%360-320
 for ft in json.loads(Path('land.json').read_bytes())['features']:
  reg=ft['geometry'];blocks=reg['coordinates'] if reg['type']=='MultiPolygon' else [reg['coordinates']]
  for poly in blocks:
   a=np.array(poly[0]);x=proj(a[:,0]);y=a[:,1]
   if x.max()<-225 or x.min()>-49 or y.max()<-65 or y.min()>10:continue
   for off in [-360,0,360]:
    ax.fill(np.degrees(np.unwrap(np.radians(x)))+off,y,color='#45616c',lw=0)
 ax.set(xlim=(-246,-46),ylim=(-65,8));ax.grid(color='#8099aa',alpha=.2)
 ax.set_xticks([-240,-210,-180,-150,-120,-90,-60]);ax.xaxis.set_major_formatter(FuncFormatter(lambda x,p:('180°' if x==-180 else (f'{int(x+360)}°E' if x<-180 else f'{int(-x)}°W'))))
 ax.yaxis.set_major_formatter(FuncFormatter(lambda y,p:f'{int(abs(y))}°S' if y<0 else '0°'))
 for s in ax.spines.values():s.set_visible(False)
 ax.tick_params(colors=text,labelsize=9)
 for key,j,lw,ls,col,lab in [('gct',0,1.9,'-',orange,'Published positions'),('late',0,2.4,'-',aqua,'With 2014'),('late',1,1.1,'--',aqua,'±1 formal cross-track σ'),('late',-1,1.1,'--',aqua,None)]:
  g=d[(d.model==key)&(d.dev==j)].dropna()
  ax.plot(proj(g.lon),g.lat,color=col,ls=ls,lw=lw,label=lab)
  if j==0:
   row=g[g.seconds_from_closest==0].iloc[0]
   ax.scatter(proj(row.lon),row.lat,s=34,c=col,zorder=3,edgecolor=bg)
 ax.legend(loc='upper center',bbox_to_anchor=(.5,.99),ncol=3,frameon=True,facecolor=bg,edgecolor=bg,labelcolor=ink,fontsize=10)
 fig.text(.057,.137,'Dots mark closest approach to Earth’s center. Adding the two nights moves the prediction 4 min 41 s later, to 10:21 UTC.',color=ink,fontsize=11.7)
 fig.text(.057,.081,'The cross-track uncertainty is about 700 km. The dashed curves show uncertainty in the centerline, far wider than the body.',color=text,fontsize=10.8)
 fig.text(.057,.035,'Screening forecast only. No local contact times. Land outlines from Natural Earth.',fontsize=9.5,color=text)
 fig.savefig('june.png');plt.close(fig)
if __name__=='__main__':graph(path())
