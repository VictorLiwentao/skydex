"""Plot telescope images and errors from the exported tables."""
from pathlib import Path
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
from matplotlib.colors import LinearSegmentedColormap
import matplotlib.pyplot as plt
from PIL import Image
cmap=LinearSegmentedColormap.from_list('sky',['#040616','#101835','#253b5f','#5e91ae','#abdef4','#fcf9dc','#ffcf89'],256)
teal='#85ffdf';blue='#9cccee';bg='#071221';gold='#ffc472'
ids=['GCT0265','GCT0265','GCT0275'];dates=['16 Apr 2021','01 Mar 2024','11 Jan 2023']
plt.rcParams.update({'text.color':'white','axes.labelcolor':'white','xtick.color':blue,'ytick.color':blue,'font.family':'DejaVu Sans','axes.facecolor':bg,'figure.facecolor':bg})
def draw(fig):
 fig.canvas.draw();im=Image.fromarray(np.asarray(fig.canvas.buffer_rgba())).convert('RGB');plt.close(fig);return im
def field(ax,v,top=40,bottom=81):
 ax.imshow(np.arcsinh(v/2.3),cmap=cmap,interpolation='bicubic',vmin=-1.15,vmax=2.85)
 ax.set(xlim=(-.5,120.5),ylim=(bottom,top));ax.set_axis_off()
 for x,y in [(0,-1),(0,1),(1,0),(-1,0)]:ax.plot([60+7.5*x,60+11*x],[60+7.5*y,60+11*y],color=teal,lw=1.25)
frames=[]
for kind in ['decam','sky']:
 fig=plt.figure(figsize=(6,6.1),dpi=115)
 for i in range(3):
  v=np.loadtxt(f'panel-{i}.csv',delimiter=',').reshape(2,121,121)[int(kind=='sky')]
  a=fig.add_axes([0,1-(i+1)/3+.003,1,1/3-.006])
  field(a,v)
  opt=dict(size=11,transform=a.transAxes,va='top',weight='bold',bbox=dict(fc=bg,alpha=.77,ec='none',pad=3))
  a.text(.022,.94,ids[i],**opt)
  a.text(.978,.94,dates[i] if kind=='decam' else 'Pan-STARRS1',ha='right',color=teal if kind=='decam' else gold,**opt)
  if i==2:
   a.plot([92,92+5/.22],[76,76],lw=1.3,color='white');a.text(103,74,'5″',ha='center',size=10)
 frames.append(draw(fig))
frames[0].save('blink.webp',save_all=True,append_images=frames[1:],duration=[1800,1400],quality=81,method=6,loop=0)
fig=plt.figure(figsize=(12,7.5),dpi=125)
t=fig.text
t(.055,.921,'Can the images predict a different observing season?',size=21,weight='bold')
t(.056,.864,'The orbit fits below leave out the four test positions for each object. Those positions helped select the images.',color=blue,size=12)
r=pd.read_csv('orbit-tests.csv')
for i,(obj,date) in enumerate([('GCT0265','January 2026'),('GCT0275','2005 and 2006')]):
 sel=r[(r.obj==obj)&(r.sigma==.2)&(r.test=='ITF')].set_index('model')
 a=fig.add_axes([.26,.57-.36*i,.65,.166])
 labels=['S5','add both bands']
 t(.055,.767-.36*i,obj+'    /    '+date,size=15,weight='bold')
 for j,lab in enumerate(labels):
  e=sel.loc[lab].max_err;color=[gold,teal][j]
  a.barh(1-j,e,.48,color=color)
  a.text(e+.04,1-j,f'{e:.2f}″',va='center',size=14,weight='bold',color=color)
 a.set(xlim=(0,2.3),ylim=(-.5,1.5),yticks=[1,0],yticklabels=['Catalog alone','With extra images'],xticks=np.arange(0,2.1,.5))
 a.tick_params(length=0,pad=9,labelsize=12);a.set_axisbelow(True);a.grid(axis='x',color='#213551')
 for sp in a.spines.values():sp.set_visible(False)
t(.26,.102,'Largest angular error among the four predictions (arcseconds)',size=12)
t(.055,.041,'GCT0265 adds April 2021 and March 2024. GCT0275 adds January 2023. Both fits use a 0.20″ image error plus a nightly floor.',size=10,color=blue)
draw(fig).save('nights.webp',quality=89,method=6)
