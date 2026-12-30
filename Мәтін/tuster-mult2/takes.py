"""Re-read weak lines several times, keep the take speech recognition understands best"""
import sys,json,wave,shutil,difflib,re,numpy as np
sys.path[:0]=['.claude/skills/matin-video/scripts','.claude/skills/montazh-kz/scripts']
import matin as T
from faster_whisper import WhisperModel
W='.matin/tuster2/';J=json.load(open(W+'timing.json'));m=WhisperModel('small',compute_type='int8',cpu_threads=2)
n=lambda s:re.sub(r'[^а-яәғқңөұүһі]','',s.lower())
for id in sys.argv[1:]:
    x=J['scenes'][int(id[0])]['lines'][int(id[1])]['text'];best=(-1,)
    for k,sp in enumerate((.88,.8,.95,.84,.88)):
        p=W+f'tk/{id}_{k}.wav';T.tts_piper(x,p,3,sp);w=wave.open(p);r=w.getframerate();a=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768
        b=np.interp(np.arange(int(len(a)*16000/r))/16000,np.arange(len(a))/r,a).astype(np.float32)
        h=' '.join(z.text for z in m.transcribe(b,language='kk',beam_size=1)[0]);s=difflib.SequenceMatcher(None,n(x),n(h)).ratio()
        if s>best[0]:best=(s,p,h)
    shutil.copy(best[1],W+f'best/l{id}.wav');print(id,x,'->',best[2],round(best[0],2),flush=True)
