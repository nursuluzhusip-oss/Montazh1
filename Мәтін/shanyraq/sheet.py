import sys
from PIL import Image,ImageDraw,ImageFont
S=sys.argv[1]+'/';B=Image.new('RGB',(2460,1420),'#17110d');d=ImageDraw.Draw(B)
def F(z,w):f=ImageFont.truetype('Мәтін/shanyraq/Rubik.ttf',z);f.set_variation_by_axes([w]);return f
n=['1. Үнсіздік: әйел','1. Үнсіздік: бөтендік','1. Ауыр сөздер','2. Өкініш: ер адам','2. Той күні','2. Бақытты күндер','3. Түсінісу: бір кесе шай','3. Ашық әңгіме','3. Демеу болу','4. Үміт: қол ұстасу','4. Жылы отбасы','5. Қорытынды']
for i,a in enumerate(n):
    x=40+(i%6)*403;y=80+(i//6)*690;d.text((x,y-46),a,font=F(28,600),fill='#ffd9a0');B.paste(Image.open(S+f'k{i}.png').convert('RGB').resize((350,622)),(x,y))
B.save('Раскадровка/shanyraq.png')
