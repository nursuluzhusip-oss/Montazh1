"""Timing, piano score and ambience (all synthesised), mix"""
import os,sys,json,wave,textwrap,numpy as np
sys.path.insert(0,os.path.dirname(__file__))
from plan import *
W='.matin/bagalai/';sr=44100;rng=np.random.default_rng(4);tt=lambda d:np.arange(int(d*sr))/sr
def cut(p):
    w=wave.open(p);r=w.getframerate();a=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768
    a=np.interp(np.arange(int(len(a)*sr/r))/sr,np.arange(len(a))/r,a);k=np.where(abs(a)>.012)[0];a=a[max(0,k[0]-1500):k[-1]+3500].copy();a[-1500:]*=np.linspace(1,0,1500);return a*.75/np.percentile(abs(a),99.7)
def noise(d,lo,hi):
    n=int(d*sr);F=np.fft.rfft(rng.normal(size=n));q=np.fft.rfftfreq(n,1/sr);F*=1/(1+(lo/np.maximum(q,1))**4)/(1+(q/hi)**4);x=np.fft.irfft(F,n);return x/x.std()*.2
def rich(x,hl):
    ws=(hl or '').split();return ' '.join(f'*{w}*' if any(w.strip('.,!?«»')==h.strip('.,!?«»') for h in ws) else w for w in x.split())
def wrap(x,hl):
    n=len(x);k=1 if n<=25 else 2 if n<=50 else 3;w=n//k+3
    for w in range(max(12,n//k),30):
        l=textwrap.wrap(x,w,break_long_words=False,break_on_hyphens=False)
        if len(l)<=k:break
    hs=set(h.strip('.,!?«»') for h in (hl or '').split())
    return [' '.join(f'*{z}*' if z.strip('.,!?«»') in hs else z for z in q.split()) for q in l]
sc=[];V=[];t0=0
for id,ls in P:
    c=1.3 if id=='door1' else 2.4;o=dict(id=id,t0=round(t0,4),lines=[])
    for x,gap,hl in ls:
        a=cut(fn(x,0)+'.wav');d=len(a)/sr;V.append((t0+c,a))
        o['lines'].append(dict(start=round(c,3),dur=round(d,3),sub=wrap(x,hl) if hl is not None else []));c+=d+gap*1.33
    o['dur']=round(c*24)/24;t0+=o['dur'];sc.append(o)
N=int(t0*sr);by={o['id']:o for o in sc}
def mk(L):
    b=np.zeros(N+12*sr)
    for s,a in L:i=int(s*sr);b[i:i+len(a)]+=a
    return b[:N]
def piano(m,d,g):
    f=440*2**((m-69)/12);t=tt(d);x=sum(np.sin(2*np.pi*f*k*(1+.0004*k*k)*t+k)*np.exp(-t*(.55+.45*k)*(f/260)**.5)*a for k,a in enumerate((1,.5,.26,.13,.07,.04),1))
    return x*np.minimum(1,t/.006)*np.minimum(1,(d-t)/.3)*g
def pad(ms,d,g):
    t=tt(d);x=0
    for m in ms:
        f=440*2**((m-69)/12)
        for det in(-.6,.5):x=x+sum(np.sin(2*np.pi*(f*k+det*k*.6)*t+rng.uniform(0,6))/k**1.7 for k in(1,2,3,4))
    return x*np.minimum(1,t/1.6)*np.minimum(1,(d-t)/1.6)*g/len(ms)
q=60/63;bar=4*q
SAD=[(45,(57,60,64),'76 0 0 72 0 0 71 72'),(41,(57,60,65),'69 0 0 0 72 0 69 0'),(48,(55,60,64),'67 0 0 72 0 0 76 0'),(43,(55,59,62),'74 0 0 71 0 0 0 0'),
     (45,(57,60,64),'76 0 0 81 0 0 79 76'),(41,(57,60,65),'77 0 0 76 0 72 0 0'),(38,(57,62,65),'74 0 0 77 0 0 76 74'),(40,(56,59,64),'71 0 0 0 68 0 71 0')]
HOPE=[(48,(55,60,64),'79 0 0 76 0 0 72 76'),(43,(55,59,62),'79 0 0 0 74 0 0 0'),(45,(57,60,64),'76 0 0 81 0 0 79 76'),(41,(57,60,65),'77 0 0 0 81 0 84 0'),
      (48,(55,60,64),'84 0 0 79 0 0 76 79'),(43,(55,59,62),'83 0 0 79 0 0 74 0'),(41,(57,60,65),'81 0 0 77 0 0 81 84'),(48,(55,60,64),'79 0 0 0 0 0 0 0')]
PI=[];PD=[];s=0;k=0;th=by['call']['t0'];kh=None
quiet=(by['leave']['t0']+by['leave']['lines'][0]['start']+by['leave']['lines'][0]['dur']+.4,by['alone']['t0']+1.2)
while s<t0-1:
    hope=s>=th-.5
    if hope and kh is None:kh=k
    r,ch,me=HOPE[(k-kh)%8] if hope else SAD[k%8];g=.8 if not hope else 1
    if not quiet[0]-1.5<s<quiet[1]:
        PI.append((s,piano(r,5,.42*g)));arp=(ch[0],ch[1],ch[2],ch[1])*2
        for e in range(1,8):PI.append((s+e*q/2+rng.uniform(0,.015),piano(arp[e],2.6,(.13+.03*(e%2==0))*g)))
        for e,m in enumerate(map(int,me.split())):
            if m and (s>8 or e==0):PI.append((s+e*q/2+rng.uniform(0,.02),piano(m,3.6,.34*g)))
        PD.append((s,pad((r+12,)+ch+((ch[2]+12,) if hope else ()),bar+1.4,.10 if not hope else .19)))
    s+=bar;k+=1
mu=mk(PI);mu/=abs(mu).max();pd=mk(PD);pd/=abs(pd).max();mu=mu*.8+pd*.35
ir=rng.normal(size=int(2.6*sr))*np.exp(-tt(2.6)*2.3);ir/=np.sqrt((ir**2).sum());n=1<<int(np.ceil(np.log2(N+len(ir))));wet=np.fft.irfft(np.fft.rfft(mu,n)*np.fft.rfft(ir,n),n)[:N]
mu=mu+wet*.30;mu/=abs(mu).max()
fx=np.zeros(N);rain=noise(20,900,6500)
for id,g in(('sofa',.10),('argue',.13),('leave',.20),('alone',.07),('cups',.12),('regret',.12)):
    o=by[id];i=int(o['t0']*sr);n=int(o['dur']*sr);r=np.resize(rain,n)*(1+.15*np.sin(np.arange(n)/sr*1.3));e=np.minimum(1,np.minimum(np.arange(n),np.arange(n)[::-1])/(.7*sr));fx[i:i+n]+=(r*e*g)[:N-i]
def put(s,a):i=int(s*sr);a=a[:N-i];fx[i:i+len(a)]+=a
t=tt(3.2);thun=noise(3.2,25,150)*np.minimum(1,t/.15)*np.exp(-t*1.2)*1.3
A=by['argue'];put(A['t0']+.3,thun);put(A['t0']+A['lines'][2]['start']-1,thun*.7)
slam=quiet[0];t=tt(1.3);put(slam,(np.sin(2*np.pi*(48+40*np.exp(-t*25))*t)*np.exp(-t*7)*.8+noise(1.3,80,900)*np.exp(-t*16)*1.8));put(slam+.17,noise(.06,1500,5000)*np.exp(-tt(.06)*60)*.8)
K=by['call'];c=K['lines'][1];b=K['t0']+c['start']+c['dur']+.1;t=tt(.7);put(b,np.sin(2*np.pi*425*t)*np.minimum(1,np.minimum(t,.7-t)/.03)*.05)
v=mk(V);on=np.zeros(N)
for s,a in V:on[max(0,int((s-.2)*sr)):int((s+len(a)/sr+.25)*sr)]=1
w=int(.5*sr);cs=np.cumsum(np.r_[np.zeros(w),on]);on=(cs[w:]-cs[:-w])/w
end=np.ones(N);f=int(3*sr);end[-f:]=np.linspace(1,0,f)**1.3
x=(v+mu*(.46-.25*on)+fx*.8)*end;x=np.tanh(x*.95)
o=wave.open(W+'mix.wav','wb');o.setparams((1,2,sr,0,'NONE',''));o.writeframes((x*32767).astype(np.int16).tobytes())
json.dump(dict(scenes=sc,total=t0,slam=slam-by['leave']['t0']),open(W+'timing.json','w'),ensure_ascii=False)
print('total',round(t0,1),[(s['id'],round(s['dur'],1)) for s in sc]);print([l['sub'] for s in sc for l in s['lines']])
