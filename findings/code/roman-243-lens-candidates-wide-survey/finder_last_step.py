# third round: a small second network on the 256 numbers the finder computes for each picture, trained on my own grades (5 folds, so every graded object also gets an honest score)
import sys;sys.path.insert(0,'.')
import os;None
import numpy as np,torch,pickle,torch.nn as nn,torch.nn.functional as F
from net1 import Net
torch.set_num_threads(2);net=Net();net.load_state_dict(torch.load('data/n2.pt'));net.eval()
def emb(P):
    o=[]
    with torch.no_grad():
        for i in range(0,len(P),256): x=net.f(torch.from_numpy(np.asarray(P[i:i+256],'f4')));o.append(torch.cat([x.mean((2,3)),x.amax((2,3))],1))
    return torch.cat(o).numpy()
class Head(nn.Module):
    def __init__(s,m,d): super().__init__();s.m=nn.Parameter(torch.tensor(m),False);s.d=nn.Parameter(torch.tensor(d),False);s.a=nn.Linear(256,48);s.b=nn.Linear(48,1);s.dr=nn.Dropout(.3)
    def forward(s,x): return s.b(s.dr(F.silu(s.a(s.dr((x-s.m)/s.d)))))[:,0]
def fit(E,y,w,seed=0,n=1500):
    torch.manual_seed(seed);h=Head(E.mean(0),E.std(0)+1e-3);o=torch.optim.AdamW(h.parameters(),2e-3,weight_decay=.1);rng=np.random.default_rng(seed);p=w/w.sum();T=torch.from_numpy(E);Y=torch.from_numpy(y.astype('f4'))
    for i in range(n):
        k=rng.choice(len(y),256,p=p);l=F.binary_cross_entropy_with_logits(h(T[k]),Y[k]);o.zero_grad();l.backward();o.step()
    return h.eval()
if __name__=='__main__':
    z=np.load('data/hard2.npz');X=z['X'];y=z['y'];E=emb(X);np.savez('data/emb_h2.npz',E=E,y=y);print(E.shape,flush=True)
    m=np.load('data/tr_meta.npz');g=m['g'];rng=np.random.default_rng(1);tr=np.load('data/tr_0.npy',mmap_mode='r');k=np.sort(np.r_[rng.choice(np.where(np.isin(g,['A','B']))[0],2500,False),rng.choice(np.where(~np.isin(g,['A','B']))[0],2500,False)]);Ee=emb(np.stack([tr[i] for i in k]));ye=m['y'][k];np.savez('data/emb_e.npz',E=Ee,y=ye);print('ok')
