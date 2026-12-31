"""Instagram carousel (1080x1350 @2x) of two traditional outfits. Run from the repo root."""
import cv2,numpy as np,math,subprocess,os
W='.matin/kiim/';R='Мәтін/kiim/'
from PIL import ImageFont
FN=ImageFont.truetype(R+'Rubik.ttf',32);FN.set_variation_by_axes([500])
sz={}
for k in 'LR':
    b=cv2.imread(W+f'big{k}.png').astype(np.float32);m=cv2.imread(W+f'm{k}.png',0).astype(np.float32)/255
    m=np.clip((m-.5)/.42,0,1)
    if k=='R':  # lining between the robe's edges belongs to the robe
        h,w=m.shape;m=np.maximum(m,cv2.morphologyEx((m>.5).astype(np.uint8),cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(17,17))).astype(np.float32));p=np.array([(.52,.09),(.73,.10),(.745,.40),(.735,.89),(.545,.89),(.53,.45)]);cv2.fillPoly(m,[(p*[w,h]).astype(np.int32)],1.)
    m=cv2.GaussianBlur(cv2.erode(m,np.ones((3,3))),(0,0),1.1);s=(m>.97).astype(np.float32);f=cv2.blur(b*s[...,None],(21,21))/(cv2.blur(s,(21,21))[...,None]+1e-3);b=np.where(s[...,None]>0,b,f)
    b=(((b/255-.5)*1.06+.5)*(1.12 if k=='R' else 1.04)).clip(0,1)*255;y,x=np.where(m>.1);b=np.dstack([b,m*255])[y.min():y.max()+1,x.min():x.max()+1].astype(np.uint8);cv2.imwrite(W+f'cut{k}.png',b);sz[k]=b.shape[1]/b.shape[0]
def horn(sg):  # one ram's-horn curl as a tapering spiral
    A=[];B=[]
    for i in range(61):
        u=i/60;a=math.pi*(1+2.55*u);r=30*(1-u)**.8+3;w=6.2*(1-u)**.7+1.6;x,y=32+r*math.cos(a),-30+r*math.sin(a);A.append((sg*(x+w*math.cos(a)),y+w*math.sin(a)));B.append((sg*(x-w*math.cos(a)),y-w*math.sin(a)))
    P=[(0,34),(sg*2,0)]+A+B[::-1]+[(sg*12,14)]
    return 'M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in P)+'Z'
ORN=f'<symbol id="o" viewBox="-75 -75 150 150" overflow="visible"><path d="{horn(1)}"/><path d="{horn(-1)}"/><path d="M0 -66L11 -46L0 -26L-11 -46Z"/><path d="M0 24L15 46L0 68L-15 46Z"/></symbol>'
def use(x,y,s,r=0,o=1):return f'<use href="#o" x="{-s/2}" y="{-s/2}" width="{s}" height="{s}" transform="translate({x} {y}) rotate({r})" opacity="{o}"/>'
def band(y,n=15,s=52):
    return ''.join(use(36+i*(1008/(n-1)),y,s,180*(i%2)) for i in range(n))+f'<rect x="0" y="{y-40}" width="1080" height="3"/><rect x="0" y="{y+37}" width="1080" height="3"/>'
def arch(x,w,t,b,f='url(#n)'):
    r=w/2;d=lambda g:f'M{x-r+g} {b-g}V{t+r}C{x-r+g} {t+r*.45} {x-r*.35} {t+r*.28+g} {x} {t+g}C{x+r*.35} {t+r*.28+g} {x+r-g} {t+r*.45} {x+r-g} {t+r}V{b-g}Z'
    return f'<path d="{d(0)}" fill="{f}" stroke="url(#g)" stroke-width="6"/><path d="{d(15)}" fill="none" stroke="url(#g)" stroke-width="2"/>'
def cloth(k,x,bot,h):
    w=h*sz[k];return f'<ellipse cx="{x}" cy="{bot+6}" rx="{w*.42}" ry="17" fill="#3a1c08" opacity=".42" filter="url(#bl)"/><image href="../../{W}cut{k}.png" x="{x-w/2}" y="{bot-h}" width="{w}" height="{h}" filter="url(#ds)"/>'
def T(x,y,s,z,c='#5a1a1f',f='S',a='middle',e=''):return f'<text x="{x}" y="{y}" font-family="{f}" font-size="{z}" fill="{c}" text-anchor="{a}" {e}>{s}</text>'
def tag(tx,ty,px,py,s):  # label with a leader line to the garment
    a='start' if tx<540 else 'end';w=FN.getlength(s)+4;x=tx+w if tx<540 else tx-w
    return f'<path d="M{x+(12 if tx<540 else -12)} {ty-9}L{px} {py}" stroke="#a9781f" stroke-width="2.5" fill="none"/><circle cx="{px}" cy="{py}" r="8" fill="#fff6e0" stroke="#a9781f" stroke-width="3.5"/>'+T(tx,ty,s,32,'#5a1a1f','U',a)
def page(body):
    return f'''<!DOCTYPE html><meta charset=utf8><style>@font-face{{font-family:S;src:url(PTSerifBold.ttf)}}@font-face{{font-family:U;src:url(Rubik.ttf);font-weight:300 900}}*{{margin:0}}svg{{display:block}}text{{font-weight:500}}</style><svg width="1080" height="1350" viewBox="0 0 1080 1350"><defs>{ORN}
<linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e9c873"/><stop offset=".5" stop-color="#a9781f"/><stop offset="1" stop-color="#e2bc62"/></linearGradient>
<radialGradient id="b" cx=".5" cy=".45" r=".8"><stop offset="0" stop-color="#fbf3e1"/><stop offset="1" stop-color="#e6cfa3"/></radialGradient>
<linearGradient id="n" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fffaf0"/><stop offset=".8" stop-color="#f3e2c0"/><stop offset="1" stop-color="#dcc08c"/></linearGradient>
<filter id="bl" x="-20%" width="140%" y="-250%" height="600%"><feGaussianBlur stdDeviation="11"/></filter><filter id="ds" x="-20%" width="140%"><feDropShadow dx="9" dy="12" stdDeviation="11" flood-color="#3a1c08" flood-opacity=".38"/></filter></defs>
<rect width="1080" height="1350" fill="url(#b)"/><g fill="#a9781f">{''.join(use(90+x*180+(y%2)*90,130+y*150,96,0,.07) for y in range(9) for x in range(7))}</g>
<rect width="1080" height="76" fill="#5a1a1f"/><rect y="1274" width="1080" height="76" fill="#5a1a1f"/><g fill="url(#g)" style="fill:#d9ae52">{band(38)}{band(1312)}</g>{body}</svg>'''
P=[T(540,180,'Қазақтың ұлттық киімі',82)+f'<g fill="#a9781f">{use(540,232,54)}</g><rect x="300" y="231" width="195" height="3" fill="#a9781f"/><rect x="585" y="231" width="195" height="3" fill="#a9781f"/>'
 +arch(284,456,285,1170)+arch(796,456,285,1170)+cloth('L',284,1138,765)+cloth('R',790,1138,765)+T(284,1236,'Қамзол мен көйлек',38)+T(796,1236,'Шапан мен бас киім',38),
 T(540,172,'Қыздың сәні',84)+T(540,226,'Қамзол мен көйлек',36,'#8a5d14','U')+arch(540,640,262,1240)+cloth('L',540,1204,880)
 +tag(40,560,425,590,'Қамзол')+tag(1040,440,548,408,'Түйреуіш')+tag(1040,690,556,595,'Белдік')+tag(40,900,470,870,'Көйлек')+tag(1040,1000,665,1000,'Шашақ'),
 T(540,172,'Жігіттің сәні',84)+T(540,226,'Шапан мен бас киім',36,'#8a5d14','U')+arch(540,640,262,1240)+cloth('R',522,1204,835)
 +tag(40,500,345,556,'Бас киім')+tag(1040,620,672,592,'Шапан')+tag(1040,1020,665,996,'Кестелі ою')+tag(40,960,539,905,'Ақ жиек')]
js="const{chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:2});for(const i of [1,2,3]){await p.goto('file://'+process.cwd()+'/Мәтін/kiim/p'+i+'.html');await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:'Дайын/kiim_'+i+'.jpg',quality:93,type:'jpeg'})}await b.close()})()"
for i,b in enumerate(P,1):open(R+f'p{i}.html','w').write(page(b))
subprocess.run(['node','-e',js],check=True)
for i in(1,2,3):os.remove(R+f'p{i}.html')
cv2.imwrite(W+'pv.jpg',np.hstack([cv2.resize(cv2.imread(f'Дайын/kiim_{i}.jpg'),(860,1075),interpolation=cv2.INTER_AREA) for i in(1,2,3)]))
