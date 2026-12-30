import sys,os,shutil,difflib,re,wave,numpy as np
sys.path[:0]=['.claude/skills/matin-video/scripts','.claude/skills/montazh-kz/scripts',os.path.dirname(__file__)]
import matin as T;from plan import *
from faster_whisper import WhisperModel
m=WhisperModel('small',compute_type='int8',cpu_threads=1);n=lambda s:re.sub(r'[^а-яәғқңөұүһі]','',s.lower())
for x in TEXTS[int(sys.argv[1])::4]:
  for sp in (0,1):
    b=(-1,)
    for k,v in enumerate((.86,.8)):
        p=fn(x,sp)+f'_{k}.tmp';T.tts_piper(x.replace('«','').replace('»','').replace(' —',','),p,sp,v);w=wave.open(p);r=w.getframerate();a=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768
        a=np.interp(np.arange(int(len(a)*16000/r))/16000,np.arange(len(a))/r,a).astype(np.float32)
        h=' '.join(z.text for z in m.transcribe(a,language='kk',beam_size=1,max_new_tokens=60)[0]);s=difflib.SequenceMatcher(None,n(x),n(h)).ratio()
        if s>b[0]:b=(s,p,h)
        if s>.93:break
    shutil.copy(b[1],fn(x,sp)+'.wav');print(sp,round(b[0],2),x,'->',b[2],flush=True)
