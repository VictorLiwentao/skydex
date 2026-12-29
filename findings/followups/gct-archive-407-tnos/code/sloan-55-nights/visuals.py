from pathlib import Path
import pandas as pd,numpy as np
from PIL import Image
import matplotlib.pyplot as plt, io,sys
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import MaxNLocator
root=Path(__file__).resolve().parent
asset=Path(sys.argv[1]) if len(sys.argv)>1 else root
asset.mkdir(exist_ok=True,parents=True)
plt.rcParams.update({'font.size':12,'font.family':'DejaVu Sans','text.color':'#eef6fe','axes.labelcolor':'#b6cadd','xtick.color':'#92aec6','ytick.color':'#92aec6','axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False})
cmap=LinearSegmentedColormap.from_list('sky',['#030610','#0c1629','#1a3650','#447296','#8dbde1','#e7f8ff','#fff9da'],256)
teal='#80eed9';orange='#ffbc74';light='#b5cce3';bg='#08121e'
d=pd.read_csv(root/'display.csv',header=None)
def read(t,k):
 return d[(d[0]==t)&(d[1]==k)].values[0,2:].astype(float).reshape((81,81))
def toimage(f):
 f.canvas.draw();r=Image.fromarray(np.asarray(f.canvas.buffer_rgba())).convert('RGB');plt.close(f);return r
names=['GCT0290','GCT0275']
frames=[]
for k in ['moving','control']:
 f=plt.figure(figsize=(6,6),dpi=110,facecolor=bg)
 for i,n in enumerate(names):
  ax=f.add_axes([0,.505-.505*i,1,.495]);v=read(n,k)
  ax.imshow(np.arcsinh(v/2.2),cmap=cmap,vmin=-1.15,vmax=2.9,interpolation='bicubic',extent=[-.5,80.5,80.5,-.5])
  ax.set(xlim=(-.5,80.5),ylim=(60,20));ax.set_axis_off()
  for x,y in [(0,-1),(0,1),(1,0),(-1,0)]:ax.plot([40+4.7*x,40+7*x],[40+4.7*y,40+7*y],color=teal,lw=1.3)
  tx=dict(transform=ax.transAxes,size=12,weight='bold',va='top',bbox={'color':bg,'alpha':.75,'pad':3,'lw':0})
  ax.text(.035,.94,n,**tx)
  ax.text(.965,.94,('ON TRACK' if k=='moving' else 'OTHER DATES'),color=teal if k=='moving' else orange,ha='right',**tx)
  if i==1:
   ax.plot([65,65+5/.396],[55,55],c='white',lw=1.3);ax.text(71.3,54,'5″',ha='center',size=11)
 frames.append(toimage(f))
frames[0].save(asset/'blink.webp',save_all=True,append_images=frames[1:],duration=[1550,1250],loop=0,quality=84,method=6)
f=plt.figure(figsize=(12,7.5),dpi=125,facecolor=bg)
def txt(x,y,t,s=12,c='white',w='normal',**kw):f.text(x,y,t,fontsize=s,color=c,weight=w,**kw)
txt(.056,.927,'Two objects beyond Neptune in Sloan images',24,w='bold')
txt(.057,.872,'Each point combines two exposures from one night. The gray band spans the middle 95% of shifted tracks.',12,light)
a=pd.read_csv(root/'paired.csv')
ctrl=pd.read_csv(root/'night-bands.csv')
for i,(n,color) in enumerate(zip(names,[teal,orange])):
 y=.55-i*.335
 ax=f.add_axes([.085,y,.635,.215],facecolor=bg)
 v=ctrl[(ctrl.target==n)&(ctrl['sample']=='other')].copy()
 txt(.083,y+.246,n+'    /    '+str(len(v))+' nights',15,color,'bold')
 times=pd.to_datetime(v.date)
 for yr,c in v.groupby(times.dt.year):
  x=(pd.to_datetime(c.date)-pd.Timestamp(str(yr)+'-08-01')).dt.days+(yr-2005)*128
  ax.fill_between(x,c.p025,c.p975,facecolor='#344659',alpha=.86)
  ax.scatter(x,c.response,color=color,s=21,edgecolors=bg,lw=.6,zorder=4)
  bad=c.flagged
  ax.scatter(x[bad],c.response[bad],s=62,facecolors='none',edgecolors='white',lw=1,zorder=5)
 ax.axhline(0,color='#8ca8bf',lw=.75)
 for j in [128,256]:ax.axvline(j,c='#35485a',lw=.7,ls='--')
 ax.set_ylim(-3.2,5);ax.set_xlim(0,384);ax.set_xticks([64,192,320],['2005','2006','2007']);ax.set_yticks([-2,0,2,4]);ax.tick_params(length=0,pad=6,labelsize=11)
 ax.set_ylabel('Paired response',size=10)
 for j,k in enumerate(['moving','control']):
  ax=f.add_axes([.755+j*.114,y+.033,.108,.173],facecolor=bg)
  ax.imshow(np.arcsinh(read(n,k)[21:60,21:60]/2.2),cmap=cmap,vmin=-1.15,vmax=2.9,interpolation='bicubic')
  ax.axis('off')
  txt(.809+j*.114,y+.228,'On track' if j==0 else 'Other dates',11,light,ha='center')
 txt(.867,y-.005,'39 clean nights' if i==0 else '33 clean nights',11,color,ha='center')
txt(.055,.093,'Hollow rings mark two nights with a bright source on other dates. The image stacks omit those nights.',11,light)
txt(.055,.049,'SDSS Stripe 82   /   r and i filters   •   Each annual axis spans 1 August to 7 December. Responses are in local noise units.',10,'#90abc2')
toimage(f).save(asset/'nights.webp',quality=90,method=6)
