import sys
from PIL import Image,ImageDraw,ImageFont
S=sys.argv[1]+'/';B=Image.new('RGB',(2060,2060),'#17110d');d=ImageDraw.Draw(B)
f=ImageFont.truetype('Мәтін/bagalai/Rubik.ttf',30);f.set_variation_by_axes([600])
n=['1. Бақытты кез','2. Бөлек өмір','3. Телефон','4. Ашу','5. Есік жабылды','6. Тыныштық','7. Екінші кесе','8. Анамның сөзі','9. Өкініш','10. «Кешірші мені»','11. Кешірім','12. Отбасы','13. Соңғы сөз, обложка']
for i,a in enumerate(n):
    r=i//5;x=40+(i%5)*400+(200*(5-3) if r==2 else 0);y=80+r*670;d.text((x,y-48),a,font=f,fill='#ffd9a0');B.paste(Image.open(S+f'b{i}.png').convert('RGB').resize((340,604)),(x,y))
B.save('Раскадровка/bagalai.png')
