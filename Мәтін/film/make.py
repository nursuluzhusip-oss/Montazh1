"""Joins the five clips into one film. python3 make.py [preview]"""
import sys,subprocess,wave,json,numpy as np,cv2,soundfile as sf
from PIL import Image,ImageDraw,ImageFont
W='.matin/film/';R='Мәтін/film/';FPS=24;sr=44100
def rd(c,a,b,extra=''):
    vf=f'trim={a}:{b},setpts=PTS-STARTPTS,{extra}scale=1080:1920:flags=lanczos,unsharp=5:5:0.45'
    p=subprocess.run(['ffmpeg','-v','error','-i',W+f'{c}.mp4','-vf',vf,'-r','24','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True,check=True).stdout
    return np.frombuffer(p,np.uint8).reshape(-1,1920,1080,3)
slow=lambda k:f'setpts={k}*PTS,minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,'
# (clip, in, out, transition into it: 'cut'|'black'|'mix', seconds, slow factor)
CL=[(1,0,10,'cut',0,1),(2,0,9.7,'black',.5,1),(4,0,7.04,'mix',.5,1),(3,0,10,'mix',.5,1),(5,0,9.8,'black',.4,1),(4,7.2,8.62,'mix',.6,1.7),(4,8.8,10.0,'cut',0,2.4)]
HOLD=9.6;st=[];t=0
for i,(c,a,b,tr,d,k) in enumerate(CL):
    t+=d if tr=='black' else -d if tr=='mix' else 0;st.append(t);t+=(b-a)*k
hold=t;TOTAL=t+HOLD
SUB=[(0,.9,2.75,['Сен бұл отбасыға','*лайық емессің!*']),(0,2.95,4.7,['Мен шаршадым.','*Бәрі бітті!*']),(0,6.8,9.3,['Біздің сезімдеріміз','*қайда кетті?*']),
(1,0,2.2,['Жалғыздық','*өте қиын екен*']),(1,2.75,5.45,['*Кешірші мені,*','үлгірмедім']),(1,6.85,9,['Қайтарып алсамшы','*бәрін...*']),
(2,.55,3.3,['Мен сенен *мінсіз болуды*','сұрамаймын']),(2,4.5,7,['Мен де бәрін','*қайта бастағым келеді*']),(3,6.65,8.6,['Бәлкім, бізге *тағы бір*','*мүмкіндік* берерміз?']),(3,8.65,9.95,['Иә, *мүмкіндік берейік*']),
(4,.1,3.95,['Білесің бе? Кейде біз','бір-бірімізді','*жақсы көріп тұра,*']),(4,4,6.6,['бір-біріміздің жанымызды','*ауыртып аламыз*']),(4,6.65,9.2,['Бірақ менің саған','*айтарым бар*'])]
SUB=[(st[i]+a,st[i]+b,l) for i,a,b,l in SUB]
def txt(lines):  # [(y, text, size)] -> premultiplied overlay
    from PIL import ImageFilter
    im=Image.new('RGBA',(1080,1920),(0,0,0,0));sh=im.copy();d=ImageDraw.Draw(im);e=ImageDraw.Draw(sh)
    for y,s,z in lines:
        f=ImageFont.truetype(R+'PTSerifBold.ttf',z);x=540-f.getlength(s.replace('*',''))/2
        for k,p in enumerate(s.split('*')):
            e.text((x,y+4),p,font=f,fill=(0,0,0,255),anchor='ls',stroke_width=5,stroke_fill=(0,0,0,255));d.text((x,y),p,font=f,fill=(255,201,107,255) if k%2 else (255,246,230,255),anchor='ls');x+=f.getlength(p)
    o=np.array(Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)),im)).astype(np.float32);a=o[...,3:]/255;ys=np.where(a.any((1,2)))[0];y0,y1=ys[0],ys[-1]+1
    return y0,y1,o[y0:y1,:,2::-1]*a[y0:y1],a[y0:y1]
def put(f,o,al):
    y0,y1,c,a=o;f[y0:y1]=(f[y0:y1]*(1-a*al)+c*al).clip(0,255).astype(np.uint8)
e=lambda v:0 if v<=0 else 1 if v>=1 else v*v*(3-2*v)
SO=[txt([(1500+k*84 if len(l)>1 else 1540,s,66) for k,s in enumerate(l)]) for *_,l in SUB]
END=[(560,'*Отбасыңды сақта.*',98),(690,'Сүйген адамыңды бағала.',74),(960,'Кейде бір жылы сөз',68),(1050,'*бүтін бір шаңырақты*',72),(1140,'сақтап қалады.',68)]
EO=[txt([x]) for x in END[:3]]+[txt(END[3:])]
# narration
def cutw(p):
    a,r=sf.read(p);a=np.interp(np.arange(int(len(a)*sr/r))/sr,np.arange(len(a))/r,a);k=np.where(abs(a)>.012)[0];a=a[max(0,k[0]-1500):k[-1]+3500].copy();a[-1500:]*=np.linspace(1,0,1500);return a*.6/np.percentile(abs(a),99.7)
NV=[];c=st[6]+1.2;NT=[]
for i,g in enumerate((.75,1.0,.3,0)):
    a=cutw(W+f'e{i}_3_0.wav');NV.append((c,a));NT.append(c);c+=len(a)/sr+g
print('starts',[round(x,2) for x in st],'hold',round(hold,2),'total',round(TOTAL,2),'narr',[round(x,1) for x in NT],round(c,1))
def audio():
    src=open('Мәтін/bagalai/audio.py').read();ns=dict(np=np,sr=sr,rng=np.random.default_rng(4),tt=lambda d:np.arange(int(d*sr))/sr)
    exec(src[src.index('def piano('):src.index('PI=[];')],ns);piano,pad,q,bar=ns['piano'],ns['pad'],ns['q'],ns['bar']
    N=int(TOTAL*sr)
    def mk(L):
        b=np.zeros(N+12*sr)
        for s,a in L:i=int(s*sr);b[i:i+len(a)]+=a
        return b[:N]
    PI=[];PD=[];s=0;k=0;kh=None
    while s<TOTAL-2:
        hope=s>=st[3]-1
        if hope and kh is None:kh=k
        r,ch,me=ns['HOPE'][(k-kh)%8] if hope else ns['SAD'][k%8];arp=(ch[0],ch[1],ch[2],ch[1])*2
        PI.append((s,piano(r,5,.4)));PI+=[(s+z*q/2,piano(arp[z],2.6,.13+.03*(z%2==0))) for z in range(1,8)]
        PI+=[(s+z*q/2,piano(m,3.6,.32)) for z,m in enumerate(map(int,me.split())) if m];PD.append((s,pad((r+12,)+ch,bar+1.4,.12 if not hope else .2)));s+=bar;k+=1
    mu=mk(PI);mu/=abs(mu).max();pd=mk(PD);pd/=abs(pd).max();mu=mu*.8+pd*.35
    ir=ns['rng'].normal(size=int(2.4*sr))*np.exp(-ns['tt'](2.4)*2.4);ir/=np.sqrt((ir**2).sum());n=1<<int(np.ceil(np.log2(N+len(ir))));mu=mu+.3*np.fft.irfft(np.fft.rfft(mu,n)*np.fft.rfft(ir,n),n)[:N];mu/=abs(mu).max()
    vo=np.zeros(N);am=np.zeros(N);on=np.zeros(N)
    for i,(c,a,b,tr,d,k) in enumerate(CL[:5]):
        v,_=sf.read(W+f'v{c}.wav');r,_=sf.read(W+f'r{c}.wav');v=v.mean(1)[int(a*sr):int(b*sr)].copy();r=r.mean(1)[int(a*sr):int(b*sr)].copy()
        pk=np.percentile(abs(v[abs(v)>.02]),95);v*=.42/pk;f=int(.06*sr);g=int(.4*sr)
        for x in(v,r):x[:f]*=np.linspace(0,1,f);x[-g:]*=np.linspace(1,0,g)
        j=int(st[i]*sr);vo[j:j+len(v)]+=v;am[j:j+len(r)]+=r
    for s,a in NV:j=int(s*sr);vo[j:j+len(a)]+=a[:N-j]
    for s,t,_ in SUB:on[max(0,int((s-.15)*sr)):int(t*sr)]=1
    for s,a in NV:on[int((s-.15)*sr):int(s*sr)+len(a)]=1
    w=int(.5*sr);cs=np.cumsum(np.r_[np.zeros(w),on]);on=(cs[w:]-cs[:-w])/w
    x=vo+am*.35+mu*(.40-.22*on);f=int(2.2*sr);x[-f:]*=np.linspace(1,0,f)**1.2;sf.write(W+'mix.wav',np.tanh(x*.95),sr)
    print('levels vo/amb/mu',[round(float(np.sqrt(np.mean(z**2))),3) for z in(vo,am*.35,mu*(.40-.22*on))])
def frames(only=None):
    S={}
    def clip(i):
        if i not in S:
            for k in [k for k in S if k<i-1]:del S[k]
            c,a,b,_,_,k=CL[i];S[i]=rd(c,a,b,slow(k) if k>1 else '')
        return S[i]
    G=lambda i,t:clip(i)[min(len(clip(i))-1,max(0,int((t-st[i])*FPS+.01)))]
    last=None
    lut=np.array([255*np.clip((x/255-.5)*1.05+.502,0,1) for x in range(256)]).astype(np.uint8)
    for n in(only or range(int(TOTAL*FPS))):
        t=n/FPS;i=max(k for k in range(len(CL)) if t>=st[k]-1e-6);
        c,a,b,tr,d,k=CL[i];f=G(i,t)
        if i and tr=='mix' and t<st[i]+d:f=cv2.addWeighted(G(i-1,t),1-e((t-st[i])/d),f,e((t-st[i])/d),0)
        f=f.copy()
        if tr=='black':f=(f*e((t-st[i]+.05)/.3)).astype(np.uint8)
        nx=CL[i+1] if i+1<len(CL) else None
        if nx and nx[3]=='black':
            en=st[i]+(b-a)*k;f=(f*(1-e((t-en+.35)/.35))).astype(np.uint8)
        if t>=NT[0]-1.2:
            u=e((t-NT[0]+1.2)/1.6);z=1+.012*max(0,t-hold)
            if z>1:M=cv2.getRotationMatrix2D((540,900),0,z);f=cv2.warpAffine(f,M,(1080,1920),flags=cv2.INTER_LINEAR)
            bl=cv2.resize(cv2.GaussianBlur(cv2.resize(f,(270,480),interpolation=cv2.INTER_AREA),(0,0),1.6),(1080,1920),interpolation=cv2.INTER_CUBIC);f=cv2.addWeighted(f,1-u,cv2.convertScaleAbs(bl,alpha=.6),u,0)
        f=cv2.LUT(f,lut)
        for (s,x,_),o in zip(SUB,SO):
            al=min(e((t-s)/.25+.3),e((x-t)/.2))
            if s-.05<=t<=x:put(f,o,al)
        for s,o in zip(NT,EO):
            if t>s-.2:put(f,o,e((t-s+.2)/.8))
        if t>TOTAL-1.3:f=(f*(1-e((t-TOTAL+1.3)/1.2))).astype(np.uint8)
        yield n,f
if __name__=='__main__':
    audio()
    if 'preview' in sys.argv:
        T=[.4,2,4,8.2,10.2,st[1]+1,st[1]+4,st[2]+.25,st[2]+6,st[3]+2.4,st[3]+8,st[3]+9.4,st[4]+2.5,st[4]+5,st[5]+1.2,st[6]+1,NT[1]+1,TOTAL-2.2]
        im=[cv2.resize(f,(216,384),interpolation=cv2.INTER_AREA) for _,f in frames(sorted(int(x*FPS) for x in T))]
        cv2.imwrite(W+'pv.jpg',np.vstack([np.hstack(im[:9]),np.hstack(im[9:])]))
    else:
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','24','-i','-','-i',W+'mix.wav','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-crf','17','-preset','fast','-maxrate','9000k','-bufsize','18000k','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-af','loudnorm=I=-15:TP=-1.5:LRA=12,aresample=48000','-c:a','aac','-b:a','192k','-ac','2','-shortest','-movflags','+faststart','Дайын/otbasy_v1.mp4'],stdin=subprocess.PIPE)
        for _,f in frames():p.stdin.write(f.tobytes())
        p.stdin.close();print('rc',p.wait())
        c=rd(4,7.9,8.0)[0].copy();g=np.linspace(0,1,1920)[:,None,None];c=(c*(1-.55*np.exp(-((g-.2)/.16)**2))).astype(np.uint8);put(c,txt([(330,'*Отбасыңды*',150),(480,'*сақта*',150),(590,'Бір жылы сөз жетеді',72)]),1);cv2.imwrite('Дайын/otbasy_обложка.jpg',c,[1,94])
