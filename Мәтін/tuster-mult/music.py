"""Own tune (no copyright): soft marimba + bass + shaker, ducked under the voice, pops on colour words"""
import json,wave,numpy as np
W='.matin/tuster/';T=json.load(open(W+'timing.json'));sr=44100;N=int(T['total']*sr);mu=np.zeros(N+sr*3);fx=np.zeros(N+sr*3)
def add(b,s,a):
    i=int(s*sr);a=a[:max(0,len(b)-i)];b[i:i+len(a)]+=a
def bell(m,d=.7,g=1):
    f=440*2**((m-69)/12);t=np.arange(int(d*sr))/sr
    return g*np.minimum(1,t/.004)*(np.sin(2*np.pi*f*t)*np.exp(-t*6)+.28*np.sin(2*np.pi*4*f*t)*np.exp(-t*18)+.12*np.sin(4*np.pi*f*t)*np.exp(-t*9))
rng=np.random.default_rng(1);q=60/108;ch=[(48,[60,64,67]),(45,[57,60,64]),(53,[60,65,69]),(55,[59,62,67])]
mel=[[72,0,76,79,0,76,72,0],[76,0,72,69,0,72,76,0],[77,0,81,79,77,0,76,0],[74,76,74,71,0,74,79,0],[79,0,76,72,0,76,79,0],[81,0,79,76,0,72,76,0],[77,76,74,0,77,0,81,0],[79,0,74,0,72,0,0,0]]
s=0;k=0
while s<T['total']:
    r,c=ch[k%4]
    for h in range(4):
        if h%2==0:add(mu,s+h*q,bell(r if h==0 else r+7,.9,.55))
        else:[add(mu,s+h*q,bell(n,.5,.16)) for n in c]
    for e in range(8):
        n=mel[k%8][e]
        if n:add(mu,s+e*q/2,bell(n,.8,.38))
        t=np.arange(int(.05*sr))/sr;add(mu,s+e*q/2,rng.normal(size=len(t))*np.exp(-t*90)*(.05 if e%2 else .025))
    s+=4*q;k+=1
for i,j in((1,2),(2,1),(3,1)):
    sc=T['scenes'][i];b=sc['t0']+sc['lines'][j]['start']-.06
    for z,n in enumerate((84,88,91)):add(fx,b+z*.07,bell(n,.6,.22))
for sc in T['scenes'][1:]:
    t=np.arange(int(.3*sr))/sr;add(fx,sc['t0']-.12,np.sin(2*np.pi*(300*t+900*t*t))*np.sin(np.pi*t/.3)**2*.16)
w=wave.open(W+'voice.wav');vs=w.getframerate();v=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768
v=np.interp(np.arange(N)/sr,np.arange(len(v))/vs,v)
on=np.zeros(N)
for sc in T['scenes']:
    for l in sc['lines']:on[int((sc['t0']+l['start']-.15)*sr):int((sc['t0']+l['start']+l['dur']+.15)*sr)]=1
n=int(.2*sr);cs=np.cumsum(np.r_[np.zeros(n),on]);on=(cs[n:]-cs[:-n])/n
mu=mu[:N]/abs(mu).max()*(.30-.19*on);f=int(1.2*sr);mu[-f:]*=np.linspace(1,0,f)
x=v*.95+mu+fx[:N];x=np.tanh(x)*.95
o=wave.open(W+'mix.wav','wb');o.setparams((1,2,sr,0,'NONE',''));o.writeframes((x*32767).astype(np.int16).tobytes())
