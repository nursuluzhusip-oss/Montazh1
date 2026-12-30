import subprocess
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
W='.matin/film/';R='Мәтін/film/'
P=[('1. Суық тыныштық',1,.6,[]),('1. Ренжіту',1,2.1,['Сен бұл отбасыға','*лайық емессің!*']),('1. Соңғы сөз',1,3.7,['Мен шаршадым.','*Бәрі бітті!*']),('1. Сағыныш',1,6.8,['Біздің сезімдеріміз','*қайда кетті?*']),
('2. Жалғыздық',2,1.0,['Жалғыздық','*өте қиын екен*']),('2. Өкініш',2,3.9,['*Кешірші мені,*','үлгірмедім']),('4а. Әйел',4,2.4,['Мен сенен *мінсіз болуды*','сұрамаймын']),('4а. Ер адам',4,6.0,['Мен де бәрін','*қайта бастағым келеді*']),
('3. Естеліктер',3,2.4,[]),('3. Кездесу',3,8.1,['Бәлкім, бізге *тағы бір*','*мүмкіндік* берерміз?']),('5. Шын әңгіме',5,5.2,['Бір-біріміздің жанымызды','*ауыртып аламыз*']),('4б. Соңғы сөз',4,9.6,None)]
B=Image.new('RGB',(2460,1420),'#17110d');d=ImageDraw.Draw(B)
h=ImageFont.truetype(R+'Rubik.ttf',28);h.set_variation_by_axes([600]);S=lambda z:ImageFont.truetype(R+'PTSerifBold.ttf',z)
def line(im,y,s,z,base='#fff6e6'):
    dd=ImageDraw.Draw(im);f=S(z);x=540-f.getlength(s.replace('*',''))/2
    for k,p in enumerate(s.split('*')):
        dd.text((x+3,y+4),p,font=f,fill='#000',anchor='ls',stroke_width=3,stroke_fill='#000');dd.text((x,y),p,font=f,fill='#ffc96b' if k%2 else base,anchor='ls');x+=f.getlength(p)
for i,(a,c,t,sub) in enumerate(P):
    o=W+f'b{i}.png';subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',W+f'{c}.mp4','-frames:v','1','-vf','scale=1080:1920:flags=lanczos',o],check=True);im=Image.open(o).convert('RGB')
    if sub is None:
        im=ImageEnhance.Brightness(im.filter(ImageFilter.GaussianBlur(5))).enhance(.62)
        for y,s,z in((560,'*Отбасыңды сақта.*',98),(690,'Сүйген адамыңды бағала.',74),(960,'Кейде бір жылы сөз',68),(1050,'*бүтін бір шаңырақты*',72),(1140,'сақтап қалады.',68)):line(im,y,s,z)
    else:
        for k,s in enumerate(sub):line(im,1500+k*84,s,66)
    x=40+(i%6)*403;y=80+(i//6)*690;d.text((x,y-46),a,font=h,fill='#ffd9a0');B.paste(im.resize((350,622),Image.LANCZOS),(x,y))
B.save('Раскадровка/film.png')
