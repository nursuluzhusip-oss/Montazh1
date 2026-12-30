"""shard k of 4: several readings per line, keep the one speech recognition understands best"""
import sys,os,shutil,difflib,re,wave,numpy as np
sys.path[:0]=['.claude/skills/matin-video/scripts','.claude/skills/montazh-kz/scripts',os.path.dirname(__file__)]
import matin as T;from plan import *
from faster_whisper import WhisperModel
m=WhisperModel('small',compute_type='int8',cpu_threads=1);n=lambda s:re.sub(r'[^а-яәғқңөұүһі]','',s.lower())
for x in TEXTS[int(sys.argv[1])::4]:
    if os.path.exists(fn(x)+'.wav'):continue
    b=(-1,)
    for k,sp in enumerate((.88,.8,.93)):
        p=fn(x)+f'_{k}.tmp';T.tts_piper(x,p,3,sp);w=wave.open(p);r=w.getframerate();a=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768
        a=np.interp(np.arange(int(len(a)*16000/r))/16000,np.arange(len(a))/r,a).astype(np.float32)
        h=' '.join(z.text for z in m.transcribe(a,language='kk',beam_size=1,max_new_tokens=40)[0]);s=difflib.SequenceMatcher(None,n(x),n(h)).ratio()
        if s>b[0]:b=(s,p,h)
        if s>.93:break
    shutil.copy(b[1],fn(x)+'.wav');print(round(b[0],2),x,'->',b[2],flush=True)
