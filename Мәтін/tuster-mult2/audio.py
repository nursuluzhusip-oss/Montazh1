"""Voice, timing, effects (all synthesised here) and music for the one-minute episode"""
import os,sys,json,wave,numpy as np
sys.path[:0]=['.claude/skills/matin-video/scripts','.claude/skills/montazh-kz/scripts']
import matin as T
W='.matin/tuster2/';sr=44100;SPK=3;rng=np.random.default_rng(2)
tt=lambda d:np.arange(int(d*sr))/sr
def tone(f,d,dec=6,h=.25):  # f: number or array (Hz)
    t=tt(d);f=np.broadcast_to(f,t.shape);p=2*np.pi*np.cumsum(f)/sr
    return np.minimum(1,t/.006)*np.exp(-t*dec)*(np.sin(p)+h*np.sin(2*p))*np.minimum(1,(d-t)/.02)
def seq(*xs):
    n=max(int(s*sr)+len(a) for s,a in xs);o=np.zeros(n)
    for s,a in xs:i=int(s*sr);o[i:i+len(a)]+=a
    return o
def noise(d,lo,hi):
    n=int(d*sr);F=np.fft.rfft(rng.normal(size=n));q=np.fft.rfftfreq(n,1/sr);F[(q<lo)|(q>hi)]=0;x=np.fft.irfft(F,n);return x/abs(x).max()
def pop():t=tt(.13);return tone(380+900*(t/.13)**.6,.13,14,.1)
def boing():t=tt(.6);return tone(210+90*np.sin(2*np.pi*(9*t-4*t*t))*np.exp(-t*3)+60*t,.6,4.5,.5)
def peep():t=tt(.13);return tone(2300+900*np.sin(np.pi*t/.13),.13,5,.15)*.6
def croak():
    def one(d,f):t=tt(d);return noise(d,250,1300)*.5*(.5+.5*np.sign(np.sin(2*np.pi*38*t)))*np.sin(np.pi*t/d)+tone(f+60*t/d,d,2,.8)*.6*(.55+.45*np.sin(2*np.pi*38*t))
    return seq((0,one(.17,170)),(.2,one(.24,230)))
def buzz():t=tt(.75);return tone(210+35*np.sin(2*np.pi*3*t),.75,.4,.7)*np.sin(np.pi*t/.75)*(.7+.3*np.sin(2*np.pi*27*t))*.6
def shine():return seq(*[(k*.06,tone(f,.6,7,.1)*.45) for k,f in enumerate((1568,1976,2349,3136))])
def slide(up=1):t=tt(.45)/.45;return tone(420+700*(t if up else 1-t),.45,1,.1)*np.sin(np.pi*t)*.8
def crunch():return seq(*[(k*.13,noise(.08,900,6000)*np.exp(-tt(.08)*45)*.8) for k in range(3)])
def chomp():return seq((0,pop()),(.14,pop()*.9),(.28,pop()*.8))
def flut():return seq(*[(k*.09,noise(.07,600,2600)*np.sin(np.pi*tt(.07)/.07)*.3) for k in range(5)],(0,shine()*.5))
def tick():return seq(*[(k*.5,tone(1100 if k%2 else 1500,.06,50,.3)*.8) for k in range(6)])
def tada():c=(523,659,784);return seq(*[(0,tone(f,.2,5,.5)*.4) for f in c],*[(.2,tone(f*2,.9,3.2,.4)*.36) for f in c],(.25,shine()*.6))
def clap():return seq(*[(s,noise(.05,800,4500)*np.exp(-tt(.05)*70)*g) for s,g in zip(np.sort(rng.uniform(0,1.5,46)),rng.uniform(.15,.5,46))])
def squeak():t=tt(.3);return tone(900+500*np.sin(2*np.pi*6*t),.3,3,.3)*.55
cheep=lambda:seq((0,peep()),(.18,peep()),(.42,peep()))
# line = (text, item to pop with it or None, effect right after it, pause after it)
def col(a,b,c,w):return [(f'Мынау — {x}.',k,s,1.05) for k,(x,s) in enumerate((a,b,c))]+[(w,'word',shine,.9)]
P=[[("Сәлем, достар!",None,None,.6),("Бүгін түстерді үйренеміз!",0,cheep,1.0)],
 col(('алма',crunch),('құлпынай',chomp),('қоңыз',buzz),'Бәрі қызыл!'),
 col(('балапан',cheep),('банан',lambda:slide(0)),('күн',shine),'Бәрі сары!'),
 col(('доп',lambda:seq((0,boing()),(.45,boing()*.6))),('шар',squeak),('көбелек',flut),'Бәрі көк!'),
 col(('бақа',lambda:seq((0,croak()),(.52,croak()))),('қияр',crunch),('жапырақ',slide),'Бәрі жасыл!'),
 [("Қызыл зат қайда?",'word',tick,3.4),("Міне, қызыл алма!",'found',tada,1.6)],
 [("Қызыл, сары, көк, жасыл!",None,None,.5),("Жарайсың!",'hop',clap,1.7),("Сау бол!",None,None,1.7)]]
sc=[];V=[];FX=[];t0=0
def cut(p):
    w=wave.open(p);r=w.getframerate();a=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768
    a=np.interp(np.arange(int(len(a)*sr/r))/sr,np.arange(len(a))/r,a);k=np.where(abs(a)>.015)[0];a=a[max(0,k[0]-1200):k[-1]+2600].copy();a[-800:]*=np.linspace(1,0,800);return a*.8/abs(a).max()
for i,ls in enumerate(P):
    c=.85;o=dict(t0=round(t0,4),lines=[],pops=[],wt=0)
    if i==5:o['pops']=[.3,.5,.7]
    if i==6:o['pops']=[.35,.5,.65,.8]
    for p in o['pops']:FX.append((t0+p,pop()*.5))
    for j,(x,ev,fx,gap) in enumerate(ls):
        b=W+f'best/l{i}{j}.wav'
        if not os.path.exists(b):b=W+f'l{i}{j}.wav';T.tts_piper(x,b,SPK,.88)
        a=cut(b);d=len(a)/sr
        if isinstance(ev,int):o['pops'].append(round(c-.3,3));FX.append((t0+c-.3,pop()*.6))
        elif ev=='word':o['wt']=c
        elif ev:o[ev]=c
        V.append((t0+c,a));o['lines'].append(dict(text=x,start=round(c,3),dur=round(d,3)))
        if fx:FX.append((t0+c+d+(.2 if fx is tick else .02),fx()*.55))
        c+=d+gap
    o['dur']=round(c*30)/30;t0+=o['dur'];sc.append(o)
    if i<6:FX.append((t0-.15,slide()*.22))
N=int(t0*sr);mk=lambda L:(lambda b:[b.__setitem__(slice(int(s*sr),int(s*sr)+len(a)),b[int(s*sr):int(s*sr)+len(a)]+a) for s,a in L] and b[:N])(np.zeros(N+3*sr))
v=mk(V);fx=mk(FX)
n=int(t0*30+.5);e=np.array([np.sqrt(np.mean(v[int(k/30*sr):int((k+1)/30*sr)]**2)) if int(k/30*sr)<N-10 else 0 for k in range(n)]);e=np.minimum(1,e/e.max()*1.5)
json.dump(dict(scenes=sc,env=[round(float(x),3) for x in e],total=t0),open(W+'timing.json','w'),ensure_ascii=False)
B=lambda m,d,g:tone(440*2**((m-69)/12),d,6,.2)*g
q=60/112;ch=[(48,(60,64,67)),(53,(60,65,69)),(55,(59,62,67)),(48,(60,64,67)),(45,(57,60,64)),(53,(60,65,69)),(55,(59,62,67)),(55,(59,62,65))]
mel=['72 0 76 0 79 76 72 0','77 0 81 0 77 0 76 0','74 0 79 0 83 79 74 0','76 0 72 0 79 0 0 0','81 0 76 0 72 76 81 0','77 0 81 84 81 0 77 0','79 0 74 0 79 83 79 0','74 76 77 0 74 0 71 0']
M=[];s=0;k=0
while s<t0:
    r,c=ch[k%8]
    for h in range(4):M+=[(s+h*q,B(r+(7 if h==2 else 0),.7,.5))] if h%2==0 else [(s+h*q,B(z,.35,.15)) for z in c]
    for z,m in enumerate(map(int,mel[k%8].split())):
        if m:M.append((s+z*q/2,B(m,.7,.32)))
        M.append((s+z*q/2,rng.normal(size=2000)*np.exp(-np.arange(2000)/450)*(.04 if z%2 else .02)))
    s+=4*q;k+=1
M=[(s,a) for s,a in M if s<t0];mu=mk(M);mu/=abs(mu).max()
on=np.zeros(N)
def mark(s,d,g):i=slice(max(0,int((s-.12)*sr)),int((s+d+.12)*sr));on[i]=np.maximum(on[i],g)
for s,a in V:mark(s,len(a)/sr,1)
g5=sc[5];mark(g5['t0']+g5['lines'][0]['start']+g5['lines'][0]['dur'],3.3,.9)
w=int(.2*sr);cs=np.cumsum(np.r_[np.zeros(w),on]);on=(cs[w:]-cs[:-w])/w
mu*=.24-.16*on;f=int(1.3*sr);mu[-f:]*=np.linspace(1,0,f)
x=np.tanh(v*.95+mu+fx*.8)*.95
o=wave.open(W+'mix.wav','wb');o.setparams((1,2,sr,0,'NONE',''));o.writeframes((x*32767).astype(np.int16).tobytes())
print('total',round(t0,2),[s['dur'] for s in sc]);print('peaks v/fx',abs(v).max(),abs(fx).max())
