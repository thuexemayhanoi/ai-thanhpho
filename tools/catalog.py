"""Build the offline catalogue from QA results or verify the current shipment.
Run after tools/check.cjs. Requires only the Python standard library."""
import sys, json, hashlib, math, wave, array, csv, io
from collections import Counter
from pathlib import Path
from functools import lru_cache
P=Path
mode=sys.argv[1]
assert mode in ('build','verify')
def check(x,why):
    if not x: raise ValueError(why)
def output(f,src):
    data=src.encode('utf8')
    if mode=='verify': check(P(f).read_bytes()==data,'Outdated '+f)
    else:P(f).write_bytes(data)
def j(p):return json.loads(P(p).read_text())
def as_json(d):return json.dumps(d,ensure_ascii=False,separators=(',',':'))
def sheet(f,rows):
    s=io.StringIO()
    w=csv.DictWriter(s,list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    output('production/'+f+'.csv','\ufeff'+s.getvalue())
@lru_cache(None)
def sha(f):return hashlib.sha256(P(f).read_bytes()).hexdigest()
assets=j('data/assets.json')
eps=j('data/episodes.json')
scenes=j('data/scenes.json')
tiles=j('data/tiles.json')
test=j(P(sys.argv[2])/'qa.json')
audio=j('audio/index.json')
voices=j('studio/voices.json')
ids={x['id'] for x in assets}
check(len(ids)==len(assets)==563,'ID')
check([x['id'] for x in eps]==[f'AI{i:03}' for i in range(1,251)],'episodes')
check(len(scenes)==len(set((s['tap'],s['canh']) for s in scenes))==24,'scenes')
check(set(test)|set(audio)|set(voices)==ids,'missing results')
check(len(tiles)==239,'tiles')
for s in scenes:
    check(set(s['ids'])<=ids,s)
    for k in s['ids']:check(int(s['tap'][2:]) in next(x for x in assets if x['id']==k)['taps'],k)
rows=[];catalog=[]; hashes=set();times=Counter()
for x in sorted(assets,key=lambda x:x['id']):
    i=x['id'];g=i[:2];m=test.get(i,{})
    a=audio.get(i,{});v=voices.get(i,{})
    t=tiles.get(i)
    sec=0
    measure=''
    if g in ['AT','GT']:
        path=('audio/' if a else 'voices/')+i+'.wav'
        with wave.open(path,'rb') as wav:
            check((wav.getframerate(),wav.getsampwidth(),wav.getnchannels())==(24000,2,1),path)
            samples=array.array('h',wav.readframes(wav.getnframes()))
            sec=round(len(samples)/24000,3)
            check(sec>=.13 and len(samples)==wav.getnframes(),i)
            rms=math.sqrt(sum(n*n for n in samples)/len(samples))
            peak=max(map(abs,samples))
            check(120<rms and peak<32767,i)
            measure=f'{sec}s · đỉnh {20*math.log10(peak/32768):.1f} dBFS'
            times[g]+=sec
            digest=hashlib.sha256(samples.tobytes()).hexdigest()
        if a:check(a['sha256']==sha(path) and a['size']==P(path).stat().st_size and a['duration']==sec,path)
    else:
        path=m.get('path') or ('studio/motion.js' if g=='CD' else 'studio/effects.js')
        digest=m['hash']
        if 'w' in m:measure=str(m['w'])+'×'+str(m['h'])
        else:measure='101 mốc × 2 tỉ lệ' if g=='CD' and not 30<=int(i[2:])<=35 else '101 mốc' if g=='CD' else '12 khung thử'
    check(digest not in hashes and len(digest)==64,'duplicate '+i);hashes.add(digest)
    # Two editorial scores (match, clarity), plus measured integrity, portability and reuse.
    note='';kind='';deps=''
    if g=='CD':
        kind='Động tác khung xương'
        note='Khung cầu riêng, cần nối vào NV13.' if 30<=int(i[2:])<=35 else 'Đã chạy trên hai tỉ lệ khung thử. Cần gắn khớp nhân vật và căn điểm chạm.'
        deps='studio/preview.js'
        grades=[2,1,2,1,1]
        if i in 'CD01 CD04 CD05 CD08 CD10 CD12 CD13 CD30 CD31 CD32 CD34 CD42 CD46 CD49 CD53 CD58'.split():grades[1]=2
    elif g in ('FX','KD'):
        kind='Lớp kỹ xảo' if g=='FX' else 'Mẫu dựng'
        note='Thay ảnh đầu vào khi đổi cảnh. Thử cả khung ngang và dọc.' if g=='FX' else 'Thông số chữ, số hoặc hình cần thay theo tập.'
        if i in ('KD06','KD08','KD09'):note='Bố cục tĩnh. Đã thử thay nội dung.'
        grades=[1 if i in 'FX01 FX05 FX10 FX14 FX22 FX24 FX42 FX44'.split() else 2,1 if i in 'FX01 FX06 FX08 FX15 FX23 FX33 FX35 FX41 FX45'.split() else 2,2,2,1]
    elif g=='BC':
        kind='Nét mặt và thông số'
        deps='studio/face.js'
        grades=[2,2,2,1,1]
        note='Chân dung mẫu ChatGPT và 13 thông số. Cần nối từng khuôn mặt.'
    elif g in ('NV','VT'):
        kind='Tạo hình nhân vật'
        grades=[2,2,2,1,1]
        if i in ('NV08','NV09','VT12','VT22'):grades[1]=1
        note='Ảnh tham chiếu. Chưa tách lớp, chưa gắn khớp.'
        if i=='NV13':note='Góc ngang của cầu có mắt và chân máy. Cần ghép với C01.';deps='C01'
        if i in ('NV08','NV09','VT12','VT22'):note+=' Mép khung hẹp.'
    elif g in ('DC','DK','CT'):
        kind='Đạo cụ 2D'
        grades=[1 if i in 'DK62 DK18 CT089 CT072 CT159 CT174 CT228 CT230 CT205 CT114 CT213 CT119 CT138 CT031 CT222'.split() else 2,1 if t and min(t['w'],t['h'])<266 else 2,2,2,1]
        note='Dùng ở cỡ nhỏ, có nền. Cần bản riêng cho cận cảnh.' if t else 'Ảnh có nền. Tách lớp khi cần tương tác.'
        if i=='DK05':note='Ảnh gia đình có vết nứt ở sát Claude. Cần tách lớp nếu chia đôi Mít.';grades[0]=1
        if i=='DK62':note='Hai khung dự báo của Gemini, chưa có càng kính.'
    elif g=='GT':
        kind='Giọng mẫu'
        deps='studio/voices.json'
        grades=[2,2 if i not in ['GT09','GT10','GT17','GT18','GT22'] else 1,2,2,1]
        note='VieNeu-TTS. '+v['tone']+'. Cần thu lời theo cảnh.'
        if i=='GT10':note='Đọc rõ, chưa đủ lực quát lớn. Cần tăng biểu cảm khi thu cảnh.'
    elif g=='AT':
        kind='Âm thanh'
        grades=[1 if i in 'AT03 AT04 AT06 AT14 AT16 AT20 AT27 AT28 AT31 AT35 AT55 AT60 AT63'.split() else 2,1 if i in 'AT05 AT11 AT17 AT20 AT27 AT28 AT35 AT38 AT44 AT52 AT60 AT63'.split() else 2,2,2,1]
        note='Âm thanh từ Sound, đã nghe mẫu.' if a['source']=='Sound' else 'Tổng hợp âm thanh hoạt hình. Phát một lần.'
    else:
        check(x['nhom']=='Bối cảnh',x)
        grades=[2,2,2,2,1]
        kind='Phông cảnh 2D'
        note='Phông ngang một lớp. Dùng làm ảnh nền và đối chiếu ánh sáng.'
    score=sum(grades)
    check(0<=score<=10,i)
    res={'id':i,'name':x['ten'],'group':x['nhom'],'kind':kind,'file':path,'score':score,'note':note,'size':measure,'episodes':x['taps']}
    if t:res['crop']=[t[k] for k in ('x','y','w','h','W','H')]
    if v:res['line']=v['line']
    if sec:res['seconds']=sec
    if i in ('NV01','NV02','NV03','NV04','NV05','NV06','NV07','NV08','NV09','NV10','NV11','NV12','NV13'):res['detail']=x['mota']
    catalog.append(res)
    scenes_used=' '.join(s['tap']+'-'+str(s['canh']) for s in scenes if i in s['ids'])
    rows.append(dict(id=i,ten=x['ten'],nhom=x['nhom'],pham_vi=kind,dot=x['dot'],tap=' '.join('AI%03d'%k for k in x['taps']),canh=scenes_used,tep=path,vi_tri=' '.join(map(str,res.get('crop',[]))),kem_theo=deps,thong_so=measure,bytes=P(path).stat().st_size,sha256_tep=sha(path),sha256_mau=digest,dung_y=grades[0],ro_net=grades[1],nap=grades[2],dinh_dang=grades[3],dung_lai=grades[4],diem=score,ghi_chu=note))
sheet('assets',rows)
support=[];links=[]
for num,x in enumerate(eps,1):
    k=x['id']
    sc=[s for s in scenes if s['tap']==k]
    use=sorted({y['id'] for y in assets if num in y['taps']}|set(x['canh'])|{x['mau_noi_bat']})
    check(set(use)<=ids and len(sc) in (0,8),k)
    support.append(dict(tap=k,tieu_de=x['ten'],so_canh=len(sc),so_ma=len(use),danh_sach=' '.join(use),trang_thai='Có 8 cảnh, cần thử ghép' if sc else 'Đề cương, cần chốt thoại và phân cảnh'))
    links.append(dict(id=k,name=x['ten'],items=use,sceneCount=len(sc)))
sheet('episodes',support)
output('production/catalog.js','window.LibraryAI='+as_json({'items':catalog,'episodes':links})+';\n')
summary=dict(muc_tieu=563,so_ma_co_mau=len(rows),nguong=7,duoi_nguong=[x["id"] for x in rows if x["diem"]<7],diem_theo_pham_vi=dict(sorted(Counter(x['diem'] for x in rows).items())),so_tap=len(eps),so_canh=len(scenes),theo_nhom=Counter(x['pham_vi'] for x in rows),so_giay={k:round(v,3) for k,v in sorted(times.items())},anh_da_gan_khop=0,canh_phim_da_duyet=0,tap_can_phan_canh=[x['tap'] for x in support if not x['so_canh']],can_lam=['Tách lớp và gắn khớp cho 41 tạo hình.','Căn vị trí tay, đạo cụ, mắt, miệng và điểm chạm trong 24 cảnh trước khi duyệt diễn xuất.','Kiểm tra C01 với NV13 trong cùng một cảnh.','Chốt kịch bản chi tiết 247 tập còn lại.'])
output('production/checkpoint.json',json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
print(mode, {k:v for k,v in summary.items() if k not in ['tap_can_phan_canh','can_lam']})
