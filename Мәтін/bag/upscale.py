import torch,cv2,numpy as np,time
from torch import nn;import torch.nn.functional as F
torch.set_num_threads(4)
class D(nn.Module):
    def __init__(s,n=64,g=32):
        super().__init__();[setattr(s,f'conv{i}',nn.Conv2d(n+(i-1)*g,g if i<5 else n,3,1,1)) for i in range(1,6)]
    def forward(s,x):
        c=[x]
        for i in range(1,5):c.append(F.leaky_relu(getattr(s,f'conv{i}')(torch.cat(c,1)),.2))
        return s.conv5(torch.cat(c,1))*.2+x
class R(nn.Module):
    def __init__(s):super().__init__();s.rdb1,s.rdb2,s.rdb3=D(),D(),D()
    def forward(s,x):return s.rdb3(s.rdb2(s.rdb1(x)))*.2+x
class N(nn.Module):
    def __init__(s):
        super().__init__();c=lambda a,b:nn.Conv2d(a,b,3,1,1);s.conv_first=c(3,64);s.body=nn.Sequential(*[R() for _ in range(23)]);s.conv_body=c(64,64);s.conv_up1=c(64,64);s.conv_up2=c(64,64);s.conv_hr=c(64,64);s.conv_last=c(64,3)
    def forward(s,x):
        f=s.conv_first(x);f=f+s.conv_body(s.body(f));l=lambda z:F.leaky_relu(z,.2)
        f=l(s.conv_up1(F.interpolate(f,scale_factor=2)));f=l(s.conv_up2(F.interpolate(f,scale_factor=2)));return s.conv_last(l(s.conv_hr(f)))
m=N();m.load_state_dict(torch.load('esr.pth',weights_only=True)['params_ema']);m.eval()
I=cv2.imread('src.png');h,w=I.shape[:2];x=torch.from_numpy(I[:,:,::-1].copy()).permute(2,0,1)[None].float()/255;O=np.zeros((h*4,w*4,3),np.float32);T=160;P=10;t=time.time()
with torch.no_grad():
    for y in range(0,h,T):
        for X in range(0,w,T):
            a,b=max(0,y-P),max(0,X-P);o=m(x[:,:,a:min(h,y+T+P),b:min(w,X+T+P)])[0].permute(1,2,0).numpy();yy,xx=min(T,h-y),min(T,w-X)
            O[y*4:(y+yy)*4,X*4:(X+xx)*4]=o[(y-a)*4:(y-a+yy)*4,(X-b)*4:(X-b+xx)*4]
        print(y,time.time()-t,flush=True)
cv2.imwrite('big.png',(O[:,:,::-1].clip(0,1)*255).round().astype(np.uint8))
