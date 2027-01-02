import torch,torch.nn as nn,torch.nn.functional as F
class B(nn.Module):
    def __init__(s,a,b,st):
        super().__init__();s.c1=nn.Conv2d(a,b,3,st,1,bias=False);s.b1=nn.BatchNorm2d(b);s.c2=nn.Conv2d(b,b,3,1,1,bias=False);s.b2=nn.BatchNorm2d(b)
        s.d=nn.Sequential(nn.AvgPool2d(st,ceil_mode=True) if st>1 else nn.Identity(),nn.Conv2d(a,b,1,bias=False),nn.BatchNorm2d(b)) if (a!=b or st>1) else nn.Identity()
        s.se=nn.Sequential(nn.AdaptiveAvgPool2d(1),nn.Conv2d(b,b//4,1),nn.SiLU(),nn.Conv2d(b//4,b,1),nn.Sigmoid())
    def forward(s,x):
        y=F.silu(s.b1(s.c1(x)));y=s.b2(s.c2(y));y=y*s.se(y);return F.silu(y+s.d(x))
class Net(nn.Module):
    def __init__(s,w=16):
        super().__init__()
        s.f=nn.Sequential(nn.Conv2d(3,w,5,2,2,bias=False),nn.BatchNorm2d(w),nn.SiLU(),B(w,w*2,1),B(w*2,w*3,2),B(w*3,w*3,1),B(w*3,w*5,2),B(w*5,w*5,1),B(w*5,w*8,2),B(w*8,w*8,1))
        s.dr=nn.Dropout(.3);s.o=nn.Linear(w*16,1)
    def forward(s,x):
        x=s.f(x);x=torch.cat([x.mean((2,3)),x.amax((2,3))],1);return s.o(s.dr(x))[:,0]
