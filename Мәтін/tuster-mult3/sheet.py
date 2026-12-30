import sys
from PIL import Image,ImageDraw,ImageFont
S=sys.argv[1]+'/';B=Image.new('RGB',(1960,1950),'#fff6e9');d=ImageDraw.Draw(B)
def F(z,w):f=ImageFont.truetype('Мәтін/tuster-mult3/Rubik.ttf',z);f.set_variation_by_axes([w]);return f
n=['1. Сәлемдесу','2. Қызыл','3. Сары','4. Би үзілісі ♪'.replace(' ♪',''),'5. Көк','6. Жасыл','7. Қызғылт сары','8. Күлгін','9. Ойын: қызыл қайда?','10. Ойын: жасыл қайда?','11. Ойын: сары қайда?','12. Кемпірқосақ, қоштасу']
for i,a in enumerate(n):
  x=40+(i%3)*640;y=100+(i//3)*465;d.text((x,y-52),a,font=F(36,700),fill='#46302a');B.paste(Image.open(S+f'h{i}.png').convert('RGB').resize((600,338)),(x,y))
B.save('Раскадровка/tuster-mult3.png')
