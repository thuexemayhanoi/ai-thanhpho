"""Read vi-VN sample lines using shipped presets only. Outputs require listening before publication."""
from pathlib import Path
import sys, json, wave, subprocess
sys.path.insert(0,str(Path('tts-kit/cong-cu/vieneu/scripts').resolve()))
import vieneu_tts as vt
import numpy as np
e=vt.Engine('auto',3)
out=Path('takes')
out.mkdir(exist_ok=True)
profiles=json.loads(Path('studio/voices.json').read_text())
for i,(key,p) in enumerate(profiles.items()):
    v=e.resolve(p['preset'])
    raw=e.synth(p['line'],v,51825+i,0.73,None)
    peak=np.max(abs(raw))
    assert peak>0.002 and np.isfinite(raw).all()
    pitch=1+(p['pitch']-1)*.41
    filters=f"asetrate={round(vt.SR*pitch)},aresample=24000,atempo={p['rate']/pitch:.5f},afade=t=in:d=0.014,apad=pad_dur=0.15"
    if key in ('GT17','GT22','GT24'):
        filters+=',highpass=f=290,lowpass=f=3250,aecho=0.9:0.95:27:0.15'
    dest=out/(key+'.wav')
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(vt.SR),'-ac','1','-i','pipe:0','-af',filters,'-ac','1','-ar','24000',str(dest)],input=(raw*.64/peak).astype('<f4').tobytes(),check=True)
    with wave.open(str(dest),'rb') as f: duration=f.getnframes()/f.getframerate()
    print(key,v,round(duration,2),p['line'],flush=True)
    assert 0.55<duration<12
(out/'credits.txt').write_text(vt.AI_LABEL+'\n'+json.dumps(e.pins,indent=2))
