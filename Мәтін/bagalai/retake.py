"""weak lines of the chosen voice: four more readings each"""
import sys,os,shutil,difflib,re,wave,glob,numpy as np
sys.path[:0]=['.claude/skills/matin-video/scripts','.claude/skills/montazh-kz/scripts',os.path.dirname(__file__)]
import matin as T;from plan import *
from faster_whisper import WhisperModel
sc={}
for f in glob.glob('.matin/bagalai/r?.txt'):
    for l in open(f):
        a=re.match(r'0 ([\d.]+) (.*?) ->',l)
        if a:sc[a[2]]=float(a[1])
weak=[x for x in TEXTS if sc.get(x,0)<.8]
m=WhisperModel('small',compute_type='int8',cpu_threads=1);n=lambda s:re.sub(r'[^а-яәғқңөұүһі]','',s.lower())
for x in weak[int(sys.argv[1])::4]:
    b=(sc.get(x,0),None,'')
    for k,v in enumerate((.86,.9,.82,.78,.86)):
        p=fn(x,0)+f'_r{k}.tmp';T.tts_piper(x.replace('«','').replace('»','').replace(' —',','),p,0,v);w=wave.open(p);r=w.getframerate();a=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768
        a=np.interp(np.arange(int(len(a)*16000/r))/16000,np.arange(len(a))/r,a).astype(np.float32)
        h=' '.join(z.text for z in m.transcribe(a,language='kk',beam_size=1,max_new_tokens=60)[0]);s=difflib.SequenceMatcher(None,n(x),n(h)).ratio()
        if s>b[0]:b=(s,p,h)
        if s>.93:break
    if b[1]:shutil.copy(b[1],fn(x,0)+'.wav')
    print(sc.get(x),'=>',round(b[0],2),x,'|',b[2],flush=True)
