"""Produce registered track-centered empirical ZTF image stacks. Only the science-image pixel cubes enter these sky panels."""
import numpy as np, pandas as pd, matplotlib as mpl, matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from PIL import Image
from pathlib import Path
bg='#07131f';text='#f3f6fa';muted='#b7cbda';mint='#56e3c8';orange='#ffba65'
mpl.rcParams.update({'font.family':'DejaVu Sans','text.color':text,'axes.labelcolor':muted,'axes.edgecolor':'#365169','xtick.color':muted,'ytick.color':muted,'axes.facecolor':bg,'figure.facecolor':bg,'savefig.facecolor':bg})
q=pd.concat([pd.read_csv(k+'-used.csv').assign(stage=k) for k in ['S','BS']],ignore_index=True)
have_stamps=all(Path(k+'-stamps.npz').exists() for k in ['S','BS'])
if have_stamps: st=np.concatenate([np.load(k+'-stamps.npz')['cube'] for k in ['S','BS']])
old=set(pd.read_csv('used.csv').date)
r=pd.read_csv('robustness.csv').set_index('group')
palette=LinearSegmentedColormap.from_list('star',['#030712','#102444','#205581','#3e9ba5','#aaeacb','#fffbdd'])
def stack(mask):
 rows=np.clip(st[mask],-3.5,3.5)
 dates=q.date[mask].values
 return np.mean([np.mean(rows[dates==d],axis=0) for d in np.unique(dates)],axis=0)*np.sqrt(len(set(dates)))
def sky(ax,im,title,n):
 ax.imshow(im,origin='lower',extent=(-13,13,-13,13),cmap=palette,interpolation='bicubic',vmin=-2.25,vmax=6.25)
 ax.set_axis_off()
 for a,b in [(1,0),(-1,0),(0,1),(0,-1)]:
  ax.plot(np.array([2.7,4.2])*a,np.array([2.7,4.2])*b,lw=1.6,color=orange)
 ax.text(.045,.917,title,transform=ax.transAxes,ha='left',fontsize=12,weight='bold')
 ax.text(.96,.917,n,transform=ax.transAxes,ha='right',fontsize=10)
 ax.plot([-11.7,-6.7],[-11,-11],color=text,lw=1.3)
 ax.text(-9.2,-10.3,'5″',ha='center',fontsize=10)
 ax.text(.95,.059,'ZTF   /   2026',transform=ax.transAxes,ha='right',fontsize=10)
f=plt.figure(figsize=(12.4,8.15),dpi=135)
f.text(.046,.922,'GCT0010 in 90 additional ZTF exposures',fontsize=24,weight='bold')
f.text(.046,.872,'Each stack follows the same DECam prediction. Orange ticks mark its center. North is up and east is left.',color=muted,fontsize=12)
selections=[(q.band=='zg','g band','37 dates'),(q.band=='zr','r band','26 dates'),(~q.date.isin(old),'New dates only','18 dates')]
display=np.loadtxt('display.csv',delimiter=',').reshape(3,65,65)
images={name:display[j] for j,(_,name,_) in enumerate(selections)}
if have_stamps:
 for mask,name,_ in selections:
  np.testing.assert_allclose(stack(mask),images[name],atol=2e-5)
for j,(mask,name,detail) in enumerate(selections):
 a=f.add_axes([.046+.309*j,.416,.291,.431]);sky(a,images[name],name,detail)
a=f.add_axes([.27,.15,.66,.195]);a.spines[['top','left','right']].set_visible(False)
for j,(name,label) in enumerate([('S Stage B r','Held-out r band'),('S unseen dates','New dates only'),('S combined','All science images'),('D combined','All difference images')]):
 v=r.loc[name]
 y=3-j
 a.plot([0,v.max_ctrl],[y,y],lw=8,color='#426080',solid_capstyle='butt')
 a.scatter([v.score],[y],color=mint if v.beat==0 else orange,s=58,zorder=4)
 a.text(-.2,y,label,va='center',ha='right',fontsize=11.5)
 a.text(v.score+.13,y,f'{v.score:.2f}',color=text,va='center',fontsize=11,weight='bold')
a.set(yticks=[],xticks=range(8),xlim=(0,7.3),ylim=(-.5,3.6))
a.axvline(5,lw=1,color=muted,linestyle=':')
f.text(.046,.37,'Daily track score',weight='bold',fontsize=14)
f.text(.27,.37,'Dots show the predicted track. Bars reach the largest absolute score of 436 controls.',fontsize=11.1,color=muted)
f.text(.046,.067,'The difference images and science images share photons. Four controls beat the combined difference-image score.',fontsize=11.2)
f.text(.046,.026,'Zwicky Transient Facility  •  Caltech/IPAC IRSA     /     Disjoint exposures from one camera. The scores are empirical comparisons.',fontsize=10,color=mint)
from io import BytesIO
buf=BytesIO()
f.savefig(buf,format='png')
Image.open(buf).convert('RGB').save('comparison.webp',quality=89,method=6)
plt.close(f)
frames=[]
for mask,name,n in selections[:2]:
 f=plt.figure(figsize=(5.3,5.3),dpi=110);sky(f.add_axes([0,0,1,1]),images[name],name,n)
 f.canvas.draw();frames.append(Image.fromarray(np.asarray(f.canvas.buffer_rgba())[:,:,:3].copy()));plt.close(f)
frames[0].save('blink.webp',save_all=True,append_images=frames[1:],duration=1700,loop=0,quality=90,method=6)
f=Image.open('blink.webp');assert f.n_frames==2
