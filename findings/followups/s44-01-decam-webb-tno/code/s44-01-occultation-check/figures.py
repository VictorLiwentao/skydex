from pathlib import Path
import pandas as pd,numpy as np,sys
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator
from PIL import Image
root=Path(__file__).resolve().parent
out=Path(sys.argv[1]) if len(sys.argv)>1 else root
r=pd.read_csv(root/'ranking.csv',dtype={'id':str}).sort_values('time').reset_index(drop=True)
f=pd.read_csv(root/'forecast.csv',dtype={'id':str}).set_index(['model','id'])
labels=pd.to_datetime(r.time).dt.strftime('%d %b %Y')
bg='#08141f';teal='#80eed9';gold='#ffbe77';fg='#f5f9ff';dim='#c0d0e0';axisc='#294359'
plt.rcParams.update({'font.size':11,'font.family':'DejaVu Sans','text.color':fg,'axes.labelcolor':dim,'xtick.color':dim,'ytick.color':dim,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False})
fig=plt.figure(figsize=(13,8.5),dpi=125,facecolor=bg)
def text(x,y,t,s=12,c=fg,w='normal',**kw):fig.text(x,y,t,fontsize=s,color=c,weight=w,**kw)
text(.055,.92,'One Webb night changes all 13 predictions',24,w='bold')
text(.055,.865,'For each possible occultation by S44-01, the points show how close the shadow axis would come to Earth’s center.',12,dim)
ax=fig.add_axes([.152,.20,.425,.545],facecolor=bg)
y=np.arange(len(r))
for j,(k,c) in enumerate([('joint',teal),('ground',gold)]):
 q=f.loc[k].loc[r.id];a=(q.miss/q.earth).values
 if j==0:orig=a.copy()
 else:
  for i in y:ax.plot([orig[i],a[i]],[i,i],lw=1.2,c='#526c81',zorder=1)
 ax.scatter(a,y,s=45,c=c,edgecolors=bg,zorder=5)
ax.set_xscale('log');ax.axvspan(.045,1,color='#103c43');ax.axvline(1,c=teal,ls='--',lw=1)
ax.set(xlim=(min(.048,orig.min()*.8),max(a)*1.25),ylim=(12.5,-.5),yticks=y,yticklabels=labels,xlabel='Projected separation in Earth radii   •   log scale')
ax.set_xticks([v for v in [.05,.1,.25,.5,1,2,5,10,20,50] if ax.get_xlim()[0]<=v<=ax.get_xlim()[1]])
ax.xaxis.set_major_formatter(lambda x,p:f'{x:g}');ax.tick_params(which='both',length=0,pad=6)
text(.15,.78,'●  DECam + Webb',12,teal,'bold');text(.345,.78,'●  DECam alone',12,gold,'bold')
text(.635,.78,'6 May 2027    /    20:36 UTC',15,fg,'bold')
text(.635,.733,'Gaia DR3 4062475051288440960',11,dim)
text(.635,.637,'Cross-track orbital uncertainty',13,fg,'bold')
data=pd.read_csv(root/'multisite.csv',dtype={'id':str})
a=data[(data.id=='4062475051288440960')&(data.model=='joint')&(data.error==.05)&(data.n==3)]
bars=[('Current fit',float(a.initial_km.iloc[0])),('Three further positions',float(a[a.correlation==0].updated_km.iloc[0])),('With correlated errors',float(a[a.correlation==.5].updated_km.iloc[0]))]
for k,(lab,value) in enumerate(bars):
 h=.565-.11*k
 text(.636,h,lab,11,dim);text(.937,h,f'{value:,.0f} km',12,fg,'bold',ha='right')
 fig.add_artist(plt.Rectangle((.636,h-.039),.301,.016,transform=fig.transFigure,fc=axisc))
 fig.add_artist(plt.Rectangle((.636,h-.039),.301*value/650,.016,transform=fig.transFigure,fc=gold if k==0 else teal))
text(.636,.225,'Illustrative April observations at two sites.\nEach coordinate has a 50 mas error. The final\ncase uses a correlation of 0.5 across dates.',10.5,dim,va='center',linespacing=1.5)
text(.055,.060,'Selection uses the joint orbit. Shading marks a one-Earth-radius screen. No occultation has been observed.',11,dim)
fig.canvas.draw();Image.fromarray(np.asarray(fig.canvas.buffer_rgba())).convert('RGB').save(out/'uncertainty.webp',quality=90,method=6)
