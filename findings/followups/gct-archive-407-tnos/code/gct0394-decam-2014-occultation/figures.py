from pathlib import Path
import numpy as np,pandas as pd,matplotlib as mpl,matplotlib.pyplot as plt
from PIL import Image
from matplotlib.colors import LinearSegmentedColormap
bg='#08121e';text='#adc6d5';ink='#f4f8f9';aqua='#66e2ce';orange='#fdb274'
mpl.rcParams.update({'font.family':'DejaVu Sans','text.color':ink,'xtick.color':text,'ytick.color':text,'axes.labelcolor':text,'axes.edgecolor':'#426171','axes.facecolor':bg,'figure.facecolor':bg,'savefig.facecolor':bg})
imdata=np.load('twonights.npz')
cmap=LinearSegmentedColormap.from_list('sky',['#03070f','#0a1626','#22425b','#739bb3','#d2e5ed','#fff8da','#ffffff'])
def field(ax,j):
 v=imdata['im'][j];x,y=imdata['loc'][j];u=190.5*.263
 ax.imshow(v,origin='lower',vmin=-1.26,vmax=6.5,cmap=cmap,extent=(-u,u,-u,u),interpolation='bicubic')
 ax.set(xticks=[],yticks=[])
 for dx,dy in [[-1,0],[1,0],[0,-1],[0,1]]:
  ax.plot(x+np.array([2.4,4.7])*dx,y+np.array([2.4,4.7])*dy,c=orange,lw=1.6)
def blink():
 imgs=[]
 for j in [0,1]:
  fig=plt.figure(figsize=(6,6),dpi=116)
  ax=fig.add_axes([0,0,1,1]);field(ax,j)
  ax.axis('off')
  ax.text(.04,.93,['08 MAY 2014','09 MAY 2014'][j],color=ink,weight='bold',fontsize=13,transform=ax.transAxes)
  ax.text(.96,.93,'DECam  /  i',ha='right',transform=ax.transAxes,fontsize=12)
  ax.plot([-46,-36],[-44,-44],c=ink,lw=1.3)
  ax.text(-41,-42,'10″',ha='center',fontsize=11)
  fig.canvas.draw();imgs.append(Image.fromarray(np.asarray(fig.canvas.buffer_rgba())[:,:,:3].copy()));plt.close(fig)
 imgs[0].save('gct0394.gif',save_all=True,append_images=imgs[1:],loop=0,duration=1200)
def graphic():
 fig=plt.figure(figsize=(12,7.65),dpi=148)
 fig.text(.05,.927,'Two nights in 2014 could add five years to GCT0394’s arc',fontsize=22,weight='bold')
 fig.text(.05,.867,'The 29 published positions predict a moving source on both nights. All seven DECam images show positive residuals.',fontsize=11.8,color=text)
 for j in [0,1]:
  ax=fig.add_axes([.05+.26*j,.385,.24,.377]);field(ax,j)
  ax.set_title(['8 May 2014   /   3 images','9 May 2014   /   4 images'][j],loc='left',color=ink,fontsize=12,pad=10)
 ax=fig.add_axes([.637,.413,.315,.321])
 d=pd.read_csv('uncertainty.csv');d=d[(d.night_floor==.1)&(d.added_prior_floor==0.)]
 for k,label,col in [('published','Published arc',orange),('augmented','With 2014',aqua)]:
  z=d[d.which==k][['sigma27','sigma28','sigma30']].values[0]
  ax.plot([2027,2028,2030],z,'-o',c=col,lw=2.5,ms=6,label=label)
  for year,y in zip([2027,2028,2030],z):
   ax.text(year,y+.045,f'{y:.2f}″',color=col,ha='center',fontsize=10)
 ax.spines[['top','right']].set_visible(False)
 ax.set_xticks([2027,2028,2030]);ax.set_ylim(0,.94);ax.set_xlim(2026.77,2030.27)
 ax.grid(axis='y',alpha=.12);ax.legend(loc='upper left',frameon=False,fontsize=10)
 ax.set_title('Predicted position uncertainty',color=ink,loc='left',pad=17,fontsize=12)
 fig.text(.05,.31,'The two markers are 69.2″ apart. Both panels show the same sky area.',color=text,fontsize=11)
 fig.text(.638,.31,'June 1  ·  major axis  ·  formal 1σ',color=text,fontsize=11)
 fig.text(.05,.204,'6.19 years',fontsize=24,color=orange,weight='bold')
 fig.text(.05,.147,'Cerati’s published observations',fontsize=11)
 fig.text(.38,.204,'11.20 years',fontsize=24,color=aqua,weight='bold')
 fig.text(.38,.147,'With two candidate precovery nights',fontsize=11)
 fig.text(.732,.204,'5 of 7',fontsize=24,color=ink,weight='bold')
 fig.text(.732,.147,'Positions used in the two means',fontsize=11)
 fig.text(.05,.058,'Blanco 4 m / DECam   •   2014A-0035   •   Difference images, north up and east left   •   Conditional orbit fit',color=text,fontsize=10)
 fig.savefig('gct0394.png');plt.close(fig)
if __name__=='__main__':blink();graphic()
