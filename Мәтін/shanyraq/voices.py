"""three female voices read the same line, so the user can pick"""
import sys,subprocess
sys.path[:0]=['.claude/skills/matin-video/scripts','.claude/skills/montazh-kz/scripts']
import matin as T
from PIL import Image,ImageDraw,ImageFont
W='.matin/shanyraq/';L=[]
for k,s in enumerate((2,3,4,5),1):
    T.tts_piper('Отбасы деген, бір адамның ғана күресі емес. Екі адамның да еңбегі.',W+f'a{k}.wav',s,.8)
    im=Image.new('RGB',(720,720),'#1d120b');d=ImageDraw.Draw(im);f=ImageFont.truetype('Мәтін/shanyraq/PTSerifBold.ttf',120)
    d.text((360,340),f'Дауыс {k}',font=f,fill='#ffc96b',anchor='mm');im.save(W+f'a{k}.png')
    subprocess.run(['ffmpeg','-v','error','-y','-loop','1','-i',W+f'a{k}.png','-i',W+f'a{k}.wav','-af','adelay=600:all=1,apad=pad_dur=0.8,loudnorm=I=-16,aresample=48000','-shortest','-r','25','-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac','-shortest','-ac','2',W+f'a{k}.mp4'],check=True);L.append(f"file 'a{k}.mp4'")
    print(k,s,T.pitch_hz(W+f'a{k}.wav'))
open(W+'l.txt','w').write('\n'.join(L));subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-i',W+'l.txt','-c','copy','Раскадровка/shanyraq_дауыстар.mp4'],check=True)
