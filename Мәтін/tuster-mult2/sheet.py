import sys
from PIL import Image,ImageDraw,ImageFont
S=sys.argv[1]+'/';B=Image.new('RGB',(1880,2040),'#fff6e9');d=ImageDraw.Draw(B);R='Мәтін/tuster-mult2/Rubik.ttf'
f=ImageFont.truetype(R,36);f.set_variation_by_axes([700]);h=ImageFont.truetype(R,29);h.set_variation_by_axes([500])
n=[('1. Сәлемдесу','дыбыс: дзынь, балапан'),('2. Қызыл','дыбыс: поп-поп, ызың'),('3. Сары','дыбыс: пиу-пиу, дзынь'),('4. Көк','дыбыс: боинг-боинг'),('5. Жасыл','дыбыс: ква-ква, секіру'),('6. Ойын: қызыл қайда?','дыбыс: тик-так, та-дам!'),('7. Қоштасу','дыбыс: шапалақ')]
for i,(a,b) in enumerate(n):
  x=40+(i%4)*460+(230 if i>3 else 0);y=130+(i//4)*1000
  d.text((x,y-98),a,font=f,fill='#46302a');d.text((x,y-46),b,font=h,fill='#d0547a')
  B.paste(Image.open(S+f'g{i}.png').convert('RGB').resize((420,747)),(x,y))
B=B.crop((0,0,1880,1910));B.save('Раскадровка/tuster-mult2.png')
