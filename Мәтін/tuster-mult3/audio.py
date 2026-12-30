"""Timing, effects, songs and mix. All sounds are synthesised here."""
import os,sys,json,wave,numpy as np
sys.path.insert(0,os.path.dirname(__file__))
from plan import *
W='.matin/tuster3/';sr=44100;rng=np.random.default_rng(2)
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
def cut(p):
    w=wave.open(p);r=w.getframerate();a=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768
    a=np.interp(np.arange(int(len(a)*sr/r))/sr,np.arange(len(a))/r,a);k=np.where(abs(a)>.015)[0];a=a[max(0,k[0]-1200):k[-1]+2600].copy();a[-800:]*=np.linspace(1,0,800);return a*.8/abs(a).max()

F=dict(shine=shine,crunch=crunch,chomp=chomp,buzz=buzz,cheep=cheep,slide=slide,slidedown=lambda:slide(0),squeak=squeak,flut=flut,tick=tick,tada=tada,clap=clap,pop=pop,boing=boing,
 cheep2=cheep,boing2=lambda:seq((0,boing()),(.45,boing()*.6)),croak2=lambda:seq((0,croak()),(.52,croak())),peepup=lambda:seq((0,tone(880,.12,12)*.5),(.14,tone(1320,.2,9)*.5)))
q=60/112;bar=4*q;sc=[];V=[];FX=[];t0=0;dn=0
for i,(id,ls) in enumerate(P):
    o=dict(id=id,t0=round(t0,4),lines=[],pops=[],wt=0,mv=[],arc=[]);c={'dance':0,'hi':.7}.get(id,.85)
    if id=='dance':o['wt']=.05
    if id.startswith('game'):o['pops']=[.35,.6,.85]
    if id=='bow':o['pops']=[None]*6
    if id=='bye':o['pops']=[.3,.5]
    for j,(x,ev,fxn,gap) in enumerate(ls):
        a=cut(fn(x)+'.wav');d=len(a)/sr
        if id=='dance':c=[.12,2*bar+.05,4*bar+.05][j]
        if isinstance(ev,int):o['pops'].append(round(c-.3,3));FX.append((t0+c-.3,pop()*.6))
        elif ev=='word':o['wt']=round(c,3)
        elif ev=='found':o['found']=round(c,3)
        elif ev and ev.startswith('arc'):
            z=int(ev[3]);o['arc'].append(round(c,3));o['pops'][[0,1,2,3,4,5][z]]=round(c,3)
        elif ev:o['mv'].append([round(c,3),ev])
        V.append((t0+c,a,id));o['lines'].append(dict(text=x,start=round(c,3),dur=round(d,3)))
        if fxn:FX.append((t0+c+d+(.2 if fxn=='tick' else .02),F[fxn]()*.55))
        c+=d+gap
    n=6 if id=='dance' else int(np.ceil((c-.25)/bar));o['bars']=n;o['dur']=n*bar
    for p in o['pops'] if id[:4]=='game' or id=='bye' else []:FX.append((t0+p,pop()*.5))
    if i:FX.append((t0-.2,slide()*.2))
    t0+=o['dur'];sc.append(o)
N=int(t0*sr)
def mk(L):
    b=np.zeros(N+4*sr)
    for s,a in L:i=int(s*sr);b[i:i+len(a)]+=a
    return b[:N]
v=mk([(s,a) for s,a,_ in V]);fx=mk(FX)
n=int(t0*30+.5);e=np.array([np.sqrt(np.mean(v[int(k/30*sr):int((k+1)/30*sr)]**2)) if int(k/30*sr)<N-10 else 0 for k in range(n)]);e=np.minimum(1,e/e.max()*1.5)
json.dump(dict(scenes=sc,env=[round(float(x),3) for x in e],total=t0),open(W+'timing.json','w'),ensure_ascii=False)
B=lambda m,d,g,dec=6,h=.2:tone(440*2**((m-69)/12),d,dec,h)*g
def kick():t=tt(.2);return tone(50+110*np.exp(-t*32),.2,12,0)*.9
hat=lambda:noise(.04,6000,15000)*np.exp(-tt(.04)*90)*.16
clp=lambda:noise(.12,900,5000)*np.exp(-tt(.12)*34)*.45
CH={'C':(48,(60,64,67)),'F':(53,(60,65,69)),'G':(55,(59,62,67)),'A':(57,(60,64,69)),'D':(50,(62,65,69))}
SOFT=('C F G C A F G G'.split(),['72 0 76 0 79 76 72 0','77 0 81 0 77 0 76 0','74 0 79 0 83 79 74 0','76 0 72 0 79 0 0 0','81 0 76 0 72 76 81 0','77 0 81 84 81 0 77 0','79 0 74 0 79 83 79 0','74 76 77 0 74 0 71 0'])
SONG=[('C G A F C G'.split(),['79 79 76 79 84 0 79 0','83 83 79 83 86 0 83 0','84 0 81 84 88 0 84 81','81 81 84 0 81 79 77 0','79 79 76 79 84 0 88 0','86 0 83 0 84 0 0 0']),
      ('F G C A F G'.split(),['81 0 77 81 0 84 81 0','83 0 79 83 0 86 83 0','84 88 84 79 76 0 79 0','81 84 81 76 72 0 76 0','77 79 81 0 84 0 81 0','83 81 79 0 84 0 0 0']),
      ('C F C G F G'.split(),['84 0 84 83 84 0 79 0','81 0 81 79 81 0 77 0','79 81 83 84 88 0 84 0','86 0 83 0 79 0 83 0','84 84 81 84 89 0 84 0','86 88 86 83 84 0 91 0'])]
S1=[];S2=[];rngs=0;k=0;dn=0
for o in sc:
    dance_=o['id']=='dance'
    for b in range(o['bars']):
        s=o['t0']+b*bar
        if dance_:
            c,me=SONG[dn];r,ch=CH[c[b]]
            for z,m in enumerate(map(int,me[b].split())):
                if m:S2.append((s+z*q/2,B(m,.45,.36,4.5,.5)));S2.append((s+z*q/2,B(m-12,.4,.16,6,.6)))
                S2.append((s+z*q/2,hat()));S2.append((s+z*q/2,B(r-12+(12 if z%2 else 0),.25,.42,7,.6)))
            for h in range(4):
                S2.append((s+h*q,kick()))
                if h%2:S2.append((s+h*q,clp()))
                for z in ch:S2.append((s+(h+.5)*q,B(z,.2,.13,9,.4)))
        else:
            r,ch=CH[SOFT[0][k%8]]
            for h in range(4):S1+=[(s+h*q,B(r-(0 if r<55 else 12)+(7 if h==2 else 0),.7,.5))] if h%2==0 else [(s+h*q,B(z,.35,.15)) for z in ch]
            for z,m in enumerate(map(int,SOFT[1][k%8].split())):
                if m:S1.append((s+z*q/2,B(m-(12 if o['id'] in('blue','green','orange','purple') and k%16>7 else 0),.7,.32)))
                S1.append((s+z*q/2,rng.normal(size=2000)*np.exp(-np.arange(2000)/450)*(.04 if z%2 else .02)))
            k+=1
    dn+=dance_
s1=mk(S1);s1/=abs(s1).max();s2=mk(S2);s2=np.tanh(s2/np.percentile(abs(s2[abs(s2)>.01]),99))
def env(L):
    on=np.zeros(N)
    for s,d,g in L:i=slice(max(0,int((s-.1)*sr)),int((s+d+.1)*sr));on[i]=np.maximum(on[i],g)
    w=int(.18*sr);cs=np.cumsum(np.r_[np.zeros(w),on]);return (cs[w:]-cs[:-w])/w
gs=[(o['t0']+o['lines'][0]['start']+o['lines'][0]['dur'],3.3,.9) for o in sc if o['id'][:4]=='game']
on=env([(s,len(a)/sr,1) for s,a,_ in V]+gs)
mu=s1*(.24-.16*on)+s2*(.60-.36*on);f=int(1.5*sr);mu[-f:]*=np.linspace(1,0,f)
x=np.tanh(v*.95+mu+fx*.8)*.95
o=wave.open(W+'mix.wav','wb');o.setparams((1,2,sr,0,'NONE',''));o.writeframes((x*32767).astype(np.int16).tobytes())
print('total',round(t0,1),[(s['id'],round(s['dur'],1)) for s in sc])
r=lambda i,y:np.sqrt(np.mean(y[int(sc[i]['t0']*sr):int((sc[i]['t0']+sc[i]['dur'])*sr)]**2))
print('rms verse/dance',r(1,x),r(3,x),'nan',np.isnan(x).any())
