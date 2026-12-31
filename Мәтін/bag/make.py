"""Brings a painted bag photo to life. python3 make.py [preview]"""
import sys,os,subprocess,numpy as np,cv2,soundfile as sf
from multiprocessing import Pool
cv2.setNumThreads(1)
W='.matin/bag/';FPS=30;DUR=15.0;VW,VH=1080,1920;PAD=300
def clean(b):
    # brand stamp: inpaint only the light letters; clasp engraving: blend the metal across it
    b=b.copy();x0,x1,y0,y1=975,1115,982,1034;c=b[y0:y1,x0:x1];g=c.astype(np.float32).min(2);g=g-cv2.GaussianBlur(g,(0,0),14)
    m=np.zeros(b.shape[:2],np.uint8);m[y0:y1,x0:x1]=cv2.dilate((g>9).astype(np.uint8)*255,np.ones((7,7)));b=cv2.inpaint(b,m,6,cv2.INPAINT_TELEA)
    n=np.random.default_rng(1).normal(0,5,b.shape[:2]).astype(np.float32);n=cv2.GaussianBlur(n,(0,0),1.1)*2;b=np.where(m[...,None]>0,b+n[...,None],b).clip(0,255).astype(np.uint8)
    X0,X1=1668,1796;u=np.linspace(0,1,X1-X0)[:,None]
    for y in range(1223,1244):
        l=b[y,X0-6:X0].mean(0);r=b[y+1,X1:X1+6].mean(0);k=min(1,(y-1222)/3,(1244-y)/3);b[y,X0:X1]=b[y,X0:X1]*(1-k)+(l*(1-u)+r*u)*k
    return b
def cover(f):
    from PIL import Image,ImageDraw,ImageFont,ImageFilter
    i=Image.fromarray(f[:,:,::-1]).convert('RGBA');F='Мәтін/film/PTSerifBold.ttf';sh=Image.new('RGBA',i.size,(0,0,0,0));L=[(330,'Гүлдеген',165,(255,246,230)),(500,'сөмке',165,(255,205,115))]
    d=ImageDraw.Draw(sh)
    for y,s,z,c in L:d.text((540,y+6),s,font=ImageFont.truetype(F,z),fill=(0,0,0,220),anchor='ms')
    i=Image.alpha_composite(i,sh.filter(ImageFilter.GaussianBlur(12)));d=ImageDraw.Draw(i)
    for y,s,z,c in L:d.text((540,y),s,font=ImageFont.truetype(F,z),fill=c,anchor='ms')
    i.convert('RGB').save('Дайын/somke_обложка.jpg',quality=94)
def load():
    b=clean(cv2.imread(W+'big.png')).astype(np.float32);m=cv2.imread(W+'mask.png',0).astype(np.float32)/255
    m=np.clip((m-.45)/.5,0,1);cv2.fillPoly(m,[np.array([(200,1060),(1100,980),(2000,1010),(2045,1900),(2085,2325),(1300,2328),(215,2322),(165,2290),(195,1900)],np.int32)],1.);m=cv2.GaussianBlur(cv2.erode(m,np.ones((9,9))),(0,0),1.8)
    solid=(m>.97).astype(np.float32);k=(41,41);f=cv2.blur(b*solid[...,None],k)/(cv2.blur(solid,k)[...,None]+1e-3);b=np.where(solid[...,None]>0,b,f)
    b=np.clip((b/255-.5)*1.0+.485,0,1)*255
    b=cv2.copyMakeBorder(np.dstack([b*m[...,None],m*255]),PAD,PAD,PAD,PAD,cv2.BORDER_CONSTANT,value=0).clip(0,255).astype(np.uint8)
    h,w=b.shape[:2];p=np.zeros((h//8,w//8),np.float32);q=lambda *a:(np.array(a,np.float32)+PAD)/8
    cv2.fillPoly(p,[q((215,1075),(1000,1000),(1980,1030),(2030,2290),(200,2290)).astype(int)],1);p=cv2.GaussianBlur(cv2.erode(p,np.ones((7,7))),(0,0),5)
    st=np.zeros_like(p)
    for x0,y0,x1,y1 in((690,960,890,1375),(1250,960,1455,1375),(245,1155,580,1305),(970,1130,1180,1490),(1575,1120,1930,1310)):
        a,c=q(x0,y0),q(x1,y1);cv2.rectangle(st,tuple(map(int,a)),tuple(map(int,c)),1,-1)
    st=cv2.GaussianBlur(cv2.dilate(st,np.ones((3,3))),(0,0),2.2);p*=np.clip(1-1.5*st,0,1)
    return b,cv2.resize(b,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),p
def sprites(b):
    L=[];src=[(1080,2050),(1350,2130),(1800,1950),(1720,1410),(660,1520),(270,1530),(1590,2000),(1500,1230)]
    for i,(x,y) in enumerate(src):
        c=b[y+PAD-60:y+PAD+60,x+PAD-60:x+PAD+60,:3].astype(np.float32);yy,xx=np.mgrid[-1:1:120j,-1:1:120j];r=np.sqrt((xx/(.42+.3*(1-yy)/2+.05*np.sin(yy*5+i)))**2+(yy/.95)**2)
        a=np.clip((1-r)*14,0,1);sh=(1.18-.35*np.abs(xx)-.12*yy)[...,None];L.append(np.dstack([np.clip(c*sh+np.array([26,8,6]),0,255)*a[...,None],a*255]).astype(np.uint8))
    x,y=1790,1990;c=b[y+PAD-130:y+PAD+130,x+PAD-130:x+PAD+130,:3].astype(np.float32);wing=np.zeros((260,260),np.uint8)
    up=np.array([(0,140),(20,70),(90,10),(190,4),(236,40),(214,110),(120,146)],np.int32);lo=np.array([(0,142),(110,146),(176,170),(170,226),(110,250),(50,216)],np.int32)
    for q in(up,lo):cv2.fillPoly(wing,[q],255)
    a=cv2.GaussianBlur(wing,(0,0),7);a=np.clip((a.astype(np.float32)/255-.5)*9,0,1);ed=cv2.GaussianBlur((a>.5).astype(np.float32),(0,0),9);c=c*np.clip(ed*1.7-.45,.12,1.15)[...,None]+np.array([38,14,8]);
    for z in((195,34),(214,60),(140,220)):cv2.circle(c,z,8,(235,240,250),-1)
    return L,np.dstack([c.clip(0,255)*a[...,None],a*255]).astype(np.uint8)
def backdrop(b):
    c=b[1500+PAD:2250+PAD,300+PAD:1950+PAD,:3];c=cv2.resize(c,(270,480),interpolation=cv2.INTER_AREA);c=cv2.GaussianBlur(c,(0,0),26).astype(np.float32)
    yy,xx=np.mgrid[0:480,0:270].astype(np.float32);g=np.exp(-(((xx-135)/120)**2+((yy-225)/170)**2));t=np.array([74,60,16],np.float32)
    o=(c*.30+t*.45)*(.55+.75*g[...,None])+np.array([128,176,196])*g[...,None]*.80
    return cv2.resize(o,(VW,VH),interpolation=cv2.INTER_CUBIC)
e=lambda v:0. if v<=0 else 1. if v>=1 else v*v*(3-2*v)
KEY=[(0,1.42,1078,1290),(2.6,1.18,1070,1420),(5.4,.98,1500,1780),(9.2,.445,1124,1270),(15,.475,1124,1290)]
def cam(t):
    for (a,s0,x0,y0),(b,s1,x1,y1) in zip(KEY,KEY[1:]):
        if t<=b:
            u=e((t-a)/(b-a)) if b<15 else 1-(1-(t-a)/(b-a))**1.6;s=np.exp(np.log(s0)*(1-u)+np.log(s1)*u);return s,x0+(x1-x0)*u,y0+(y1-y0)*u
CY=930
def over(f,o,x,y):
    h,w=o.shape[:2];x,y=int(x-w/2),int(y-h/2);a,b,c,d=max(0,y),min(VH,y+h),max(0,x),min(VW,x+w)
    if a>=b or c>=d:return
    q=o[a-y:b-y,c-x:d-x].astype(np.float32);f[a:b,c:d]=f[a:b,c:d]*(1-q[...,3:]/255)+q[...,:3]
def xf(o,sx,sy,rot,blur=0):
    h,w=o.shape[:2];n=int(np.hypot(w*abs(sx),h*abs(sy)))+8;n=max(n,6);c,s=np.cos(rot),np.sin(rot);sx=np.sign(sx or 1)*max(abs(sx),.04)
    M=np.array([[c*sx,-s*sy,0],[s*sx,c*sy,0]],np.float32);M[:,2]=n/2-M[:,:2]@np.array([w/2,h/2]);r=cv2.warpAffine(o,M,(n,n),flags=cv2.INTER_AREA if abs(sy)<.6 else cv2.INTER_LINEAR);return cv2.GaussianBlur(r,(0,0),blur) if blur else r
rg=np.random.default_rng(11)
PET=[dict(t=4.3+rg.uniform(0,8.2),x=rg.uniform(350,1950),y=rg.uniform(1450,2150),vx=rg.uniform(-150,150),vy=-rg.uniform(200,430),k=int(rg.integers(8)),s=rg.uniform(.42,.85),w=rg.uniform(1.5,4),p=rg.uniform(0,6),life=rg.uniform(4,6.5)) for _ in range(64)]
NEAR=[dict(t=rg.uniform(4.8,12.5),y=rg.uniform(200,1700),d=rg.choice([-1,1]),k=int(rg.integers(8)),s=rg.uniform(1.7,2.7),w=rg.uniform(1,2),p=rg.uniform(0,6)) for _ in range(8)]
FLY=[dict(t=5.0,x=1720,y=1420,ax=560,ay=900,s=.95,p=0),dict(t=7.0,x=680,y=1540,ax=-560,ay=820,s=.8,p=2),dict(t=8.6,x=1330,y=2100,ax=430,ay=1650,s=.7,p=4)]
GL=[(1.0,1040,1185),(2.2,1075,1370),(9.8,1745,1205),(10.5,470,1215),(11.6,1040,1185),(13.3,1745,1205)]
G={}
def init():
    b,h,p=load();G.update(b=b,h=h,p=p,bg=backdrop(b));G['pet'],G['wing']=sprites(b);G['yy'],G['xx']=np.mgrid[0:VH,0:VW].astype(np.float32)
def star(f,x,y,r,a):
    yy,xx=np.mgrid[-r:r+1,-r:r+1].astype(np.float32)/r;d=np.hypot(xx,yy);g=np.exp(-d*d*26)+.9*np.exp(-(xx/.018)**2-(yy/.42)**2)+.9*np.exp(-(yy/.018)**2-(xx/.42)**2)+.35*np.exp(-d*d*5)
    x,y=int(x),int(y);a0,b0,c0,d0=max(0,y-r),min(VH,y+r+1),max(0,x-r),min(VW,x+r+1)
    if a0<b0 and c0<d0:f[a0:b0,c0:d0]+=g[a0-y+r:b0-y+r,c0-x+r:d0-x+r,None]*np.array([150,205,245])*a*.62
def frame(n):
    t=n/FPS;s,fx,fy=cam(t);p=G['p'];ph,pw=p.shape;yy,xx=np.mgrid[0:ph,0:pw].astype(np.float32);x,y=xx*8,yy*8;w=2*np.pi;am=e(t/2.5)
    dx=p*am*(20*np.sin(w*t/3.1+x/310+y/620)+9*np.sin(w*t/1.9-x/170+y/260));dy=p*am*(9*np.sin(w*t/2.7+x/230-y/330)+5*np.sin(w*t/1.6+y/150))
    rot=.010*np.sin(w*t/6)*e((t-7)/2);X,Y=G['xx']-VW/2,G['yy']-CY;c,q=np.cos(rot),np.sin(rot)
    def samp(Yv):
        bx=((X*c+Yv*q)/s+fx+PAD).astype(np.float32);by=((-X*q+Yv*c)/s+fy+PAD).astype(np.float32)
        ox=cv2.remap(dx,bx/8,by/8,cv2.INTER_LINEAR);oy=cv2.remap(dy,bx/8,by/8,cv2.INTER_LINEAR);bx,by=bx-ox,by-oy
        if s<.75:return cv2.remap(G['h'],bx/2,by/2,cv2.INTER_LINEAR),bx,by
        return cv2.remap(G['b'],bx,by,cv2.INTER_CUBIC if s>1.05 else cv2.INTER_LINEAR),bx,by
    f=G['bg'].copy();floor=CY+(2338-fy)*s
    if floor<VH+40:
        # table, reflection, contact shadow
        v=np.clip((G['yy']-floor+70*s)/60,0,1)[...,None];f=f*(1-v*.35)
        r,_,_=samp(2*(floor-CY)-Y-2);k=(np.clip(1-(G['yy']-floor)/(520*s),0,1)*(G['yy']>=floor-3)*.30)[...,None];r=cv2.GaussianBlur(r,(0,0),3).astype(np.float32);f=f*(1-r[...,3:]/255*k)+r[...,:3]*k
        f*=(1-.62*np.exp(-(X/(930*s))**4-((G['yy']-floor)/(58*s))**2))[...,None]
    o,bx,by=samp(Y);a=o[...,3:].astype(np.float32)/255;b=o[...,:3].astype(np.float32)
    for t0,d in((.5,2.0),(9.4,1.9),(12.4,1.8)):
        u=(t-t0)/d
        if 0<u<1:b+=np.exp(-(((bx-PAD)+.45*(by-PAD)-(-200+u*3700))/150)**2)[...,None]*np.array([150,178,190])*.17*a
    b*=1+.035*np.sin(w*t/3.1+bx/310+by/620)[...,None]
    f=f*(1-a)+np.minimum(b,255*a)
    P=lambda x,y:((x-fx)*s*c-(y-fy)*s*q+VW/2,(x-fx)*s*q+(y-fy)*s*c+CY)
    for z in PET:
        u=t-z['t']
        if 0<u<z['life']:
            k=min(1,u/.7);x=z['x']+z['vx']*u+70*np.sin(z['w']*u+z['p']);y=z['y']+z['vy']*u*(1-.02*u);i=xf(G['pet'][z['k']],z['s']*s*1.8*k*np.cos(z['w']*u+z['p']),z['s']*s*1.8*k,z['p']+u*.9);i=(i*min(1,(z['life']-u)/1)).astype(np.uint8);over(f,i,*P(x,y))
    for z in FLY:
        u=t-z['t']
        if u>0:
            k=e(u/.8);g=1-np.exp(-u*.42);x=z['x']+z['ax']*g*1.15+110*np.sin(u*1.7+z['p'])*g;y=z['y']-z['ay']*g*1.1+75*np.sin(u*2.6+z['p'])*g;fl=.28+.72*abs(np.cos(u*8.5+z['p']));tl=.35*np.sin(u*1.3+z['p']);S=z['s']*s*1.05*k;X0,Y0=P(x,y)
            for sg in(1,-1):
                i=xf(G['wing'],sg*S*fl,S,tl);h=130*S*fl;over(f,i,X0+sg*h*np.cos(tl),Y0+sg*h*np.sin(tl)-10*S)
            d=np.array([-np.sin(tl),np.cos(tl)]);A=(X0,Y0)-d*42*S;B=(X0,Y0)+d*70*S;cv2.line(f,tuple(map(int,A)),tuple(map(int,B)),(26,14,12),max(2,int(13*S)),cv2.LINE_AA)
    for z in NEAR:
        u=(t-z['t'])/3.2
        if 0<u<1:over(f,xf(G['pet'][z['k']],z['s']*np.cos(z['w']*u*4+z['p']),z['s'],z['p']+u*2.4,9),VW/2-z['d']*(VW/2+190)*(1-2*u),z['y']-260*u+40*np.sin(u*6))
    for t0,x,y in GL:
        u=(t-t0)/.95
        if 0<u<1:star(f,*P(x,y),int(150+120*min(s,1)),np.sin(np.pi*u)**1.4)
    r2=((G['xx']-VW/2)/900)**2+((G['yy']-VH/2)/1350)**2;f*=(1-.42*np.clip(r2-.12,0,1))[...,None]
    f*=max(.0,e((t+.5)/1.0))*(1-e((t-DUR+.75)/.7));return f.clip(0,255).astype(np.uint8)
def music():
    sr=44100;src=open('Мәтін/bagalai/audio.py').read();ns=dict(np=np,sr=sr,rng=np.random.default_rng(4),tt=lambda d:np.arange(int(d*sr))/sr);exec(src[src.index('def piano('):src.index('q=60/63')],ns);piano,pad,tt=ns['piano'],ns['pad'],ns['tt']
    N=int(DUR*sr);L=[];PD=[];q=60/96;bar=3*q
    CH=[(48,(55,64,67),'79 0 83 0 84 0'),(45,(57,60,64),'88 0 0 84 83 0'),(41,(57,60,65),'81 0 84 0 88 0'),(43,(55,59,65),'86 0 0 83 79 0'),(48,(55,64,67),'84 0 88 0 91 0'),(45,(57,60,64),'93 0 91 88 84 0'),(41,(57,60,65),'89 0 88 84 81 0'),(48,(60,64,67),'84 0 0 0 0 0')]
    harp=lambda m,d,g:sum(np.sin(2*np.pi*440*2**((m-69)/12)*k*tt(d))/k**1.6 for k in(1,2,3))*np.exp(-tt(d)*3.2)*np.minimum(1,tt(d)/.003)*g
    for k,(r,c,me) in enumerate(CH):
        s=k*bar;L.append((s,piano(r,4,.42)))
        for z,m in enumerate((c+(c[0]+12,c[1]+12,c[2]+12))):L.append((s+z*q/2,harp(m,1.6,.20)))
        for z,m in enumerate(map(int,me.split())):
            if m:L.append((s+z*q/2,piano(m,3,.30)))
        PD.append((s,pad((r+12,)+c+(c[2]+12,),bar+1.2,.2)))
    for t0,_,_ in GL:L+=[(t0+.12+i*.05,harp(m,1.2,.10)) for i,m in enumerate((96,100,103,108))]
    L+=[(4.3+i*.055,harp(m,1.4,.13)) for i,m in enumerate((60,64,67,72,76,79,84,88,91,96))]
    def mk(Q):
        b=np.zeros(N+8*sr)
        for s,a in Q:i=int(s*sr);b[i:i+len(a)]+=a
        return b[:N]
    x=mk(L);x/=abs(x).max();p=mk(PD);x=x*.8+p/abs(p).max()*.3;ir=ns['rng'].normal(size=int(2.4*sr))*np.exp(-tt(2.4)*2.3);ir/=np.sqrt((ir**2).sum());n=1<<int(np.ceil(np.log2(N+len(ir))));x+=.32*np.fft.irfft(np.fft.rfft(x,n)*np.fft.rfft(ir,n),n)[:N]
    f=int(1.4*sr);x[-f:]*=np.linspace(1,0,f);sf.write(W+'mix.wav',x/abs(x).max()*.85,sr)
if __name__=='__main__':
    music()
    if 'preview' in sys.argv:
        with Pool(4,init) as P:im=P.map(frame,[int(x*FPS) for x in(.6,2.4,4.4,5.8,7,8.2,9.8,11,12.6,13.8)])
        cv2.imwrite(W+'pv.jpg',np.vstack([np.hstack([cv2.resize(x,(378,672),interpolation=cv2.INTER_AREA) for x in im[i:i+5]]) for i in(0,5)]))
    else:
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-i',W+'mix.wav','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-crf','17','-preset','fast','-maxrate','14000k','-bufsize','28000k','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-af','loudnorm=I=-15:TP=-1.5,aresample=48000','-c:a','aac','-b:a','192k','-ac','2','-shortest','-movflags','+faststart','Дайын/somke_v1.mp4'],stdin=subprocess.PIPE)
        with Pool(4,init) as P:
            for i,f in enumerate(P.imap(frame,range(int(DUR*FPS)),chunksize=2)):
                p.stdin.write(f.tobytes())
                if i==int(12*FPS):cover(f)
        p.stdin.close();print('rc',p.wait())
