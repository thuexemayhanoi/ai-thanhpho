"""Thu thoại tiếng Việt offline (VieNeu-TTS v3 Turbo, CPU) cho kịch bản, kèm khẩu hình và mốc từng chữ.
Kịch bản khai báo "loi": {"c1": ["GT02", "Lời thoại…"]}. Mỗi vai giữ một hồ sơ giọng cố định trong studio/voices.json.
  ~/.vieneu-tts/venv/bin/python tools/speak.py kich-ban/T10.json [--lai]   (cài một lần bằng skill vieneu-tts)"""
import sys,json,re,wave,subprocess,os,glob,hashlib
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
import mouth
kit=os.environ.get('VIENEU_KIT') or next(iter(glob.glob(str(Path.home()/'.claude/skills/**/vieneu-tts/scripts'),recursive=True)+glob.glob('tts-kit/cong-cu/vieneu/scripts')),'')
if kit:sys.path.insert(0,kit)
DOC={'Claude':'Clốt','ChatGPT':'Chát Gi Pi Ti','Muse':'Miu dơ','Grok':'Gróc','Gemini':'Giê mi nai','AI':'Ây Ai'}
def spoken(t):
    """từ hiển thị → số tiếng đọc; phụ đề giữ chữ gốc"""
    out,cnt=[],[]
    for w in mouth.words(t):
        k=re.sub(r'\W+$','',w);r=DOC.get(k,k)+w[len(k):];out.append(r);cnt.append(len(r.split()))
    return ' '.join(out),cnt
def main(files,force):
    X=json.loads((ROOT/'data/vai-giong.json').read_text())['them'];P={**json.loads((ROOT/'studio/voices.json').read_text()),**X};eng=None
    if '--mau' in sys.argv:files=[None]
    for f in files:
        k=json.loads(Path(f).read_text()) if f else dict(id='mẫu',loi={g:[g,v['line']] for g,v in X.items()});tap=k['id']
        for key,(g,text) in k.get('loi',{}).items():
            dst=ROOT/f'kich-ban/tieng/{tap}-{key}' if f else ROOT/f'voices/{g}';p=P[g];h=hashlib.sha1(json.dumps([g,text,p],ensure_ascii=False).encode()).hexdigest()[:12]
            js=dst.with_suffix('.json') if f else ROOT/f'data/mouth/{g}.json'
            if not force and js.exists() and json.loads(js.read_text()).get('ma')==h:continue
            if eng is None:
                import vieneu_tts as vt;eng=vt.Engine('auto',2)
            say,cnt=spoken(text);raw=eng.synth(say,eng.resolve(p['preset']),51825+int(g[2:]),.73,None);peak=np.max(abs(raw));assert peak>.002 and np.isfinite(raw).all()
            q=1+(p['pitch']-1)*.41;fl=f"asetrate={round(vt.SR*q)},aresample=24000,atempo={p['rate']/q:.5f},silenceremove=start_periods=1:start_threshold=-46dB:start_silence=0.05,afade=t=in:d=0.012,apad=pad_dur=0.12"
            if g in('GT17','GT22','GT24'):fl+=',highpass=f=290,lowpass=f=3250,aecho=0.9:0.95:27:0.15'
            subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(vt.SR),'-ac','1','-i','pipe:0','-af',fl,'-ac','1','-ar','24000',str(dst.with_suffix('.wav'))],input=(raw*.64/peak).astype('<f4').tobytes(),check=True)
            x,sr=mouth.read(dst.with_suffix('.wav'));t=mouth.track(x,sr,say);ws=mouth.words(text);tu,i=[],0
            for w,c in zip(ws,cnt):tu.append([t['tu'][i][0],t['tu'][i+c-1][1],w]);i+=c
            t.update(tu=tu,ma=h,giong=g);js.write_text(json.dumps(t,ensure_ascii=False,separators=(',',':')));print(tap,key,g,t['dai'],'s',text,flush=True)
if __name__=='__main__':main([a for a in sys.argv[1:] if not a.startswith('-')] or sorted(glob.glob(str(ROOT/'kich-ban/*.json'))),'--lai' in sys.argv)
