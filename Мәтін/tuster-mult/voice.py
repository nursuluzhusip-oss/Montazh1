"""Voice every line, choose the female speaker by measured pitch, write lines + timing.json"""
import sys,json,wave,numpy as np
sys.path[:0]=['.claude/skills/matin-video/scripts','.claude/skills/montazh-kz/scripts']
import matin as T
W='.matin/tuster/'
L=[["Сәлем, достар!","Бүгін түстерді үйренеміз!"],["Мынау — алма.","Алма қандай түсті?","Қызыл!"],["Қарашы, балапан!","Балапан сап-сары!"],["Ал мынау — шар.","Шар көк түсті!"],["Қызыл, сары, көк!","Жарайсың!","Келесіде кездескенше!"]]
hz={}
for sid,n in T.piper_speakers():
    T.tts_piper(T.SAMPLE,W+f's{sid}.wav',sid); hz[sid]=float(T.pitch_hz(W+f's{sid}.wav'))
print(hz); spk=max(hz,key=hz.get)
def rd(p):
    w=wave.open(p); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)/32768; return a,w.getframerate()
out=[];sr=0;tot=[];t=0
for i,s in enumerate(L):
    c=1.0 if i==0 else .9; it=[]
    for j,x in enumerate(s):
        p=W+f'l{i}{j}.wav';T.tts_piper(x,p,spk,.88);a,sr=rd(p)
        k=np.where(abs(a)>.015)[0];a=a[max(0,k[0]-600):k[-1]+1500]
        it.append(dict(text=x,start=round(c,3),dur=round(len(a)/sr,3)));tot.append((t+c,a))
        c+=len(a)/sr+(1.5 if x.endswith('?') else .55)
    d=c+(1.6 if i==4 else .75);d=round(d*30)/30;out.append(dict(t0=round(t,4),dur=d,lines=it));t+=d
v=np.zeros(int(t*sr)+sr)
for s,a in tot:v[int(s*sr):int(s*sr)+len(a)]+=a
v=v[:int(t*sr)];v*=.8/abs(v).max()
n=int(t*30);env=[float(np.sqrt(np.mean(v[int(k/30*sr):int((k+1)/30*sr)]**2))) if int(k/30*sr)<len(v) else 0 for k in range(n)]
m=max(env);env=[round(min(1,e/m*1.5),3) for e in env]
w=wave.open(W+'voice.wav','wb');w.setparams((1,2,sr,0,'NONE',''));w.writeframes((v*32767).astype(np.int16).tobytes())
json.dump(dict(scenes=out,env=env,total=t,spk=spk),open(W+'timing.json','w'),ensure_ascii=False)
print('speaker',spk,'total',t);[print(o) for o in out]
