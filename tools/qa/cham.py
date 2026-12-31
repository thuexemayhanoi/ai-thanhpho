"""Chấm điểm từ số liệu đo thật (qa-tam/*.json) và nhận xét soi hình (production/qa/soi-hinh.json).
python tools/qa/cham.py            → production/qa/diem.json, diem.csv
Không có điểm mặc định: mã nào thiếu số liệu hoặc chưa soi hình thì để trống và xếp THIẾU ĐO.
Thang 0–10 cho từng tiêu chí; trọng số: hình 25, chuyển động 25, biểu cảm 15, cảnh–sáng–máy 15, âm thanh 10, dùng lại–hiệu năng 10.
Tiêu chí không áp dụng cho loại tài sản thì bỏ và chia lại trọng số. Lỗi nghiêm trọng → HOLD dù trung bình đạt."""
import json,csv,sys,os,re,glob,hashlib,wave
from pathlib import Path
import numpy as np,cv2
ROOT=Path(__file__).resolve().parents[2];OUT=Path(os.environ.get('QA_OUT',ROOT/'qa-tam'));Q=ROOT/'production/qa';Q.mkdir(parents=True,exist_ok=True)
A={a['id']:a for a in json.loads((ROOT/'data/assets.json').read_text())};BS=ROOT/'data/bo-sung.json'
if BS.exists():
    for a in json.loads(BS.read_text()):A[a['id']]=a
TRAN=8.5   # số đo chỉ chứng minh không có lỗi kỹ thuật, không chứng minh đẹp, nên máy cho tối đa 8,5
TS={'hinh':25,'dong':25,'mat':15,'canh':15,'am':10,'dung':10};NG=6.5
load=lambda n:json.loads((OUT/f'{n}.json').read_text()) if (OUT/f'{n}.json').exists() else {}
def L(x,a,b):
    """Nội suy: x=a → 0 điểm, x=b → 10 điểm."""
    return float(np.clip((x-a)/(b-a),0,1)*TRAN)
def ma(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def goc_anh(i):
    t=json.loads((ROOT/'data/tiles.json').read_text()).get(i)
    if t:im=cv2.imread(str(ROOT/t['file']),cv2.IMREAD_COLOR);return im[t['y']:t['y']+t['h'],t['x']:t['x']+t['w']]
    for d in('cast','sets','props','bo-sung'):
        p=ROOT/f'art/{d}/{i}.webp'
        if p.exists():return cv2.imread(str(p),cv2.IMREAD_COLOR)
def ncc(a,b,m):
    a=a[m].astype(np.float64);b=b[m].astype(np.float64);a=a-a.mean(0);b=b-b.mean(0);d=np.sqrt((a*a).sum()*(b*b).sum());return float((a*b).sum()/d) if d>0 else 0
def net(im,m):
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32);return float(np.abs(cv2.Laplacian(g,cv2.CV_32F))[m].mean())
# ---------- âm thanh ----------
def wav(p):
    with wave.open(str(p)) as w:n=w.getnframes();x=np.frombuffer(w.readframes(n),np.int16).reshape(-1,w.getnchannels()).astype(np.float32)/32768;return x.mean(1),w.getframerate()
def tieng(p):
    x,sr=wav(p);pk=float(np.abs(x).max());rms=float(np.sqrt((x**2).mean()));clip=float((np.abs(x)>=.999).mean());dc=float(abs(x.mean()));f=max(1,sr//100);e=np.sqrt((x[:len(x)//f*f].reshape(-1,f)**2).mean(1));im=float((e<.002).mean());return dict(giay=round(len(x)/sr,3),sr=sr,dinh=round(pk,4),rms=round(rms,4),vo=round(clip,6),dc=round(dc,5),im=round(im,3))
def khop_mieng(w,j):
    """Tương quan giữa độ mở miệng và năng lượng giọng, cho phép lệch ±120 ms; trả (hệ số, độ lệch ms)."""
    x,sr=wav(w);T=json.loads(Path(j).read_text());k=np.array([q[:6] for q in T['k']],float);n=int(len(x)/sr*100);t=np.arange(n)/100;mo=np.interp(t,k[:,0],k[:,1])+.35*np.interp(t,k[:,0],k[:,2])+.3*np.interp(t,k[:,0],k[:,3]);f=sr//100;e=np.sqrt((x[:n*f].reshape(-1,f)**2).mean(1));e=np.convolve(e,np.ones(7)/7,'same');mo=np.convolve(mo,np.ones(5)/5,'same');best=(-1,0)
    for d in range(-12,13):
        a=mo[max(0,d):n+min(0,d)];b=e[max(0,-d):n-max(0,d)];c=np.corrcoef(a,b)[0,1]
        if c>best[0]:best=(float(c),d*10)
    return round(best[0],3),best[1],round(float(len(T['tu'])),0)
# ---------- từng nhóm: trả (điểm tiêu chí, lỗi nặng, số đo) ----------
BR={'CD30','CD31','CD32','CD33','CD34','CD35'}
def vai(i,r):
    g=goc_anh(i);im=cv2.imread(str(OUT/'hinh'/r['hinh']),-1);W,H=r['kich'];g=cv2.resize(g,(W,H),interpolation=cv2.INTER_AREA);m=cv2.erode((im[...,3]>0).astype(np.uint8),np.ones((3,3)))>0
    c=ncc(im[...,:3],g,m);nt=net(im[...,:3],m)/max(1e-3,net(g,m))
    if c<.75:                                                          # vai bay lơ lửng hoặc đung đưa lệch vài phần trăm: dò lại vị trí khớp nhất
        q=int(.12*max(W,H));v=cv2.matchTemplate(cv2.copyMakeBorder(g,q,q,q,q,cv2.BORDER_REPLICATE),im[...,:3],cv2.TM_CCOEFF_NORMED,mask=np.repeat(m[...,None].astype(np.uint8),3,2));c=max(c,float(np.nanmax(np.where(np.isfinite(v),v,-1))))
    k1=L(c,.45,.93)*.75+L(nt,.35,.95)*.25;hs={};nang=[];D=r['dong'];cau=r['loai']=='cau';hop=[d for d in D if (d in BR)==cau] if r['loai'] in('nguoi','cau') else [d for d in D if d not in BR]
    gi=[D[d]['giat'] for d in hop];bi=[D[d]['bien'] for d in hop];tr=[D[d]['truot'] for d in hop if D[d]['truot'] is not None];sa=min([D[d]['san'] for d in hop if D[d]['san']<8] or [0]);nan=sum(D[d]['nan'] for d in D)
    mem=L(np.percentile(gi,95),.11,.02);act=L(np.median(bi),.004,.035 if not cau else .02);tru=L(max(tr or [0]),.008,.0005);lo=max(r['lo'],*[v[1] for v in r['goc'].values()]);quay=np.mean([L(v[0],.45,.8) for v in r['goc'].values()]);k2=mem*.4+act*.3+tru*.15+quay*.15
    M=r['mat'];b=[v for q,v in M['bieu'].items() if q!='BC01'];kh=sorted(M['khau'].values())[::-1];kin=M['chop']==0 and kh[2]==0;k3=L(np.median(b),.01,.12)*.4+L(M['khacNhau'],.003,.03)*.2+L(np.mean(kh[:3]),.005,.09)*.4;k4=L(r['bong'],.004,.02)*.5+L(1-r['dem'],.03,.16)*.5
    V=json.loads((ROOT/'data/vai-giong.json').read_text())['vai'];k5=None;km=None
    if i in V:
        w,j=ROOT/f'voices/{V[i]}.wav',ROOT/f'data/mouth/{V[i]}.json'
        if w.exists() and j.exists():km=khop_mieng(w,j);k5=L(km[0],.1,.62)*.7+L(-abs(km[1]),-120,-20)*.3
    kb=sum(p.stat().st_size for p in (ROOT/f'rig/{i}').iterdir())/1024;k6=L(-kb,-6000,-900)*.4+L(-r['tamGiac'],-90000,-20000)*.3+L(-r['capNhat'],-3,-.3)*.3
    if nan:nang.append('toạ độ lỗi NaN')
    if c<.4:nang.append('lệch hẳn hình gốc')
    if sa<-.02:nang.append('chân xuyên sàn')
    if max(gi)>.2:nang.append('khớp giật mạnh')
    if r['loi_trang']if'loi_trang'in r else r.get('loiTrang'):nang.append('lỗi trang')
    hs=dict(khop_hinh=round(c,3),net=round(nt,2),giat95=round(float(np.percentile(gi,95)),4),giat_max=round(max(gi),4),bien_do=round(float(np.median(bi)),4),truot=max(tr or [0]),lo_thung=lo,bieu_cam=round(float(np.median(b)),3),khau_hinh=round(float(np.mean(kh[:3])),3),khop_mieng=km,kb=round(kb),tam_giac=int(r['tamGiac']),xuong=r['xuong'],dong_tac=len(hop),mat_kin=bool(kin))
    return dict(hinh=k1,dong=k2,mat=k3,canh=k4,am=k5,dung=k6),nang,hs
def canh(i,r):
    g=goc_anh(i);W,H=r['kich'];rd=lambda k:cv2.imread(str(OUT/'hinh'/r[k]),-1)[...,:3];im=rd('hinh');g=cv2.resize(g,(W,H),interpolation=cv2.INTER_AREA);m=np.ones((H,W),bool);c=ncc(im,g,m);nt=net(im,m)/max(1e-3,net(g,m));a,b=[cv2.cvtColor(rd(k),cv2.COLOR_BGR2GRAY) for k in('trai','phai')]
    fl=cv2.calcOpticalFlowFarneback(a,b,None,.5,4,31,4,7,1.5,0)[...,0];sp=float(np.percentile(np.abs(fl),92)-np.percentile(np.abs(fl),8))/W;toi=max(v for k,v in r['toi'].items() if not k.startswith('can') and not k.startswith('trung'));den=max(0,toi-r['toi']['nha0']);sang=np.mean(list(r['sang'].values()))
    k1=L(c,.6,.96)*.8+L(nt,.35,.9)*.2;k2=L(sp,.003,.042);k4=L(-den,-.2,-.01)*.4+L(r['bong'],.002,.012)*.25+L(1-r['demSo'],.08,.35)*.35;kb=sum(p.stat().st_size for p in (ROOT/f'rig/sets/{i}').iterdir())/1024;k6=L(-kb,-9000,-1500)*.6+L(-r['ve'],-900,-150)*.4;nang=[]
    if den>.25:nang.append('hở nền đen khi đổi góc máy')
    if c<.5:nang.append('lệch hẳn hình gốc')
    if sp<.007:nang.append('không có thị sai, phông phẳng')
    return dict(hinh=k1,dong=k2,mat=None,canh=k4,am=None,dung=k6),nang,dict(khop_hinh=round(c,3),net=round(nt,2),thi_sai=round(sp,4),ho_den=round(den,3),dem=round(r['demSo'],2),lop=r['lop'],kb=round(kb),ms_khung=round(r['ve']))
def dao_cu(i,r):
    im=cv2.imread(str(OUT/'hinh'/r['hinh']),-1);g=goc_anh(i);c=None;nt=None
    if g is not None:
        k=240/max(g.shape[:2]);big=cv2.resize(g,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC);h0,w0=im.shape[:2];top=min(big.shape[1]/w0,big.shape[0]/h0)
        def thu(sc):
            w,h=int(round(w0*sc)),int(round(h0*sc))
            if min(w,h)<10 or w>big.shape[1] or h>big.shape[0]:return -1
            t=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA);m=(t[...,3]>200).astype(np.uint8);e=cv2.erode(m,np.ones((3,3)));m=e if e.sum()>80 else m
            if m.sum()<40:return -1
            v=cv2.matchTemplate(big,t[...,:3],cv2.TM_CCOEFF_NORMED,mask=np.repeat(m[...,None],3,2));v=v[np.isfinite(v)];return float(np.clip(v,-1,1).max()) if v.size else -1
        best=max((thu(sc),sc) for sc in np.linspace(.35,1,17)*top);best=max([best]+[(thu(sc),sc) for sc in best[1]*np.array([.955,.97,.985,1.015,1.03]) if sc<=top])
        c=float(best[0])
    k1=L(c,.35,.9) if c is not None else None;k2=L(r['bien'],.02,.35)*.6+L(-abs(r['xoay']-.82),-.45,-.08)*.25+L(-r['loXoay'],-.25,-.02)*.15;k4=L(-r['lechTay'],-.12,-.01)*.5+(TRAN if r["dung"] and r['sanMin']>-.02 else 0)*.5;kb=(ROOT/f"rig/props/{i}.webp").stat().st_size/1024;k6=L(-kb,-600,-90);nang=[]
    if c is not None and c<.3:nang.append('tách nền sai vật')
    if r['bien']<.008:nang.append('không có phần động')
    if r['phu']<.06:nang.append('hình gần như trống')
    return dict(hinh=k1,dong=k2,mat=None,canh=k4,am=None,dung=k6),nang,dict(khop_hinh=None if c is None else round(c,3),kieu=r['mo'],doi_hinh=round(r['bien'],3),xoay=round(r['xoay'],2),lech_tay_cm=round(r['lechTay']*100,2),nam_san=r['dung'],kb=round(kb))
def ky_xao(i,r):
    p=np.array(r['phu']);nang=[];k1=L(np.max(p),.01,.12);k2=L(np.mean(r['dong']),.04,.4);par=[r['mau'],r['co'],r['cho'],r['chu']];so=sum(v>.02 for v in par);k4=L(so,.5,3);k6=L(-r['ms'],-60,-8)
    if p.max()<.004:nang.append('không vẽ ra gì')
    if np.mean(r['dong'])<.01 and not i.startswith('KD'):nang.append('không chuyển động')
    if i.startswith('KD') and r['chu']<.005:nang.append('không thay được chữ')
    return dict(hinh=k1,dong=k2,mat=None,canh=k4,am=None,dung=k6),nang,dict(phu=round(float(p.max()),3),dong=round(float(np.mean(r['dong'])),3),mau=round(r['mau'],3),co=round(r['co'],3),vi_tri=round(r['cho'],3),noi_dung=round(r['chu'],3),ms=round(r['ms'],1))
def dong_tac(i,V):
    cau=i in BR;U=[(v,r['dong'][i]) for v,r in V.items() if not r.get('loi') and (r['loai']=='cau')==cau];gi=[d['giat'] for _,d in U];bi=sorted(d['bien'] for _,d in U)[::-1];tr=[d['truot'] for _,d in U if d['truot'] is not None];sa=min([d['san'] for _,d in U if d['san']<8] or [0]);top=float(np.mean(bi[:max(1,len(bi)//2)]));nang=[]
    nho=i in{'CD01','CD25','CD10','CD14','CD24','CD39'} or cau;k2=L(np.percentile(gi,90),.12,.02)*.45+L(top,.001 if nho else .004,.012 if nho else .04)*.4+L(max(tr or [0]),.008,.0005)*.15;k4=L(sa,-.03,-.003);k6=L(len(U),0 if cau else 5,1 if cau else 35)
    if sum(d['nan'] for _,d in U):nang.append('toạ độ lỗi NaN')
    if np.percentile(gi,90)>.16:nang.append('giật mạnh')
    if top<.0006:nang.append('gần như đứng yên')
    return dict(hinh=None,dong=k2,mat=None,canh=k4,am=None,dung=k6),nang,dict(dien_vien_hop=len(U),giat90=round(float(np.percentile(gi,90)),4),bien_do=round(top,4),truot=max(tr or [0]),san=sa)
def bieu_cam(i,V):
    U=[r['mat']['bieu'][i] for r in V.values() if not r.get('loi')];kn=[r['mat']['khacNhau'] for r in V.values() if not r.get('loi')];md=float(np.median(U));n=sum(u>.03 for u in U);nang=[]
    k3=TRAN*min(1,md/.12) if i!='BC01' else L(-md,-.08,-.01);k6=L(n if i!='BC01' else len(U),8,38)
    if i!='BC01' and md<.02:nang.append('gần như không đổi nét mặt')
    return dict(hinh=None,dong=None,mat=k3*.7+L(np.median(kn),.003,.03)*.3,canh=None,am=None,dung=k6),nang,dict(doi_net_mat=round(md,3),dien_vien_doc_ro=n,khac_bieu_cam_khac=round(float(np.median(kn)),3))
def am(i):
    p=ROOT/('voices' if i.startswith('GT') else 'audio')/f'{i}.wav'
    if not p.exists():return None
    t=tieng(p);nang=[];k=L(t['dinh'],.05,.5)*.25+L(-t['vo'],-.002,-.00001)*.25+L(t['rms'],.004,.05)*.25+L(-t['dc'],-.02,-.002)*.1+L(-t['im'],-.95,-.5)*.15;km=None
    if t['dinh']<.02:nang.append('gần như câm')
    if t['vo']>.005:nang.append('vỡ tiếng')
    if i.startswith('GT'):
        j=ROOT/f'data/mouth/{i}.json'
        if j.exists():km=khop_mieng(p,j);k=k*.5+(L(km[0],.1,.62)*.7+L(-abs(km[1]),-120,-20)*.3)*.5
        else:nang.append('chưa có mốc khẩu hình')
    return dict(hinh=None,dong=None,mat=None,canh=None,am=k,dung=L(-p.stat().st_size/1024,-1500,-300)),nang,{**t,'khop_mieng':km}
def tron():
    """Trộn thử 64 tiếng theo từng cụm 4 lớp, mỗi lớp −9 dB rồi hạn chế đỉnh; đo vỡ tiếng."""
    ids=sorted(i for i in A if i.startswith('AT'));o=[]
    for k in range(len(ids)):
        S=[wav(ROOT/f'audio/{ids[(k+j*7)%len(ids)]}.wav') for j in range(4)];n=max(len(x)*48000//sr for x,sr in S);y=np.zeros(n+1)
        for x,sr in S:z=np.interp(np.arange(int(len(x)*48000/sr))*sr/48000,np.arange(len(x)),x)*.355;y[:len(z)]+=z
        o.append(float(np.abs(y).max()))
    return dict(cum=len(o),dinh_lon_nhat=round(max(o),3),vo=int(sum(v>=1 for v in o)))
def canh_thu():
    KB=load('kich-ban');S=json.loads((Q/'soi-kich-ban.json').read_text()) if (Q/'soi-kich-ban.json').exists() else {};o={}
    for i,r in sorted(KB.items()):
        if r.get('loi'):o[i]=dict(ten=i,trang_thai='HOLD',diem=None,loi=[r['loi']]);continue
        k=json.loads((ROOT/f'kich-ban/{i}.json').read_text());loi=[];co=[]
        for t in r['tieng']:
            p=ROOT/(t+'.wav' if '/' in t else f"{'voices' if t.startswith('GT') else 'audio'}/{t}.wav")
            if not p.exists():loi.append('thiếu tiếng '+t);continue
            j=p.with_suffix('.json') if '/' in t else ROOT/f'data/mouth/{t}.json'
            if j.exists():co.append(khop_mieng(p,j)[0])
        dv=float(np.median(r['doi'])) if r['doi'] else 0
        if r['nan']:loi.append('NaN')
        if r['toi']:loi.append('khung đen')
        if min(r['doi'] or [0])<.002:loi.append('đứng hình')
        if r.get('loiTrang'):loi.append('lỗi trang')
        may=np.mean([L(dv,.02,.3),L(min(r['doi']),.0,.04),L(np.mean(co),.1,.62) if co else TRAN]);s=S.get(i,{});d=round(float(may*.4+s['diem']*.6),2) if s else None
        o[i]=dict(ten=k['ten'],giay=r['dai'],trang_thai='HOLD' if loi else 'CHƯA SOI HÌNH' if d is None else 'PASS' if d>=NG else 'DƯỚI CHUẨN',diem=d,may=round(float(may),2),soi=s.get('diem'),khop_mieng=round(float(np.mean(co)),3) if co else None,doi_khung=round(dv,3),loi=loi,ghi_chu=s.get('ghi',''))
    return o
def tong(k):
    c={a:v for a,v in k.items() if v is not None};w=sum(TS[a] for a in c);return round(sum(v*TS[a] for a,v in c.items())/w,2) if w else None
def main():
    V,C,P,F=load('vai'),load('canh'),load('dao-cu'),load('ky-xao');M=json.loads((Q/'soi-hinh.json').read_text()) if (Q/'soi-hinh.json').exists() else {};R={}
    for i,a in A.items():
        p=i[:2];x=None
        try:
            if p in('NV','VT'):x=vai(i,V[i]) if i in V and not V[i].get('loi') else None
            elif p in('BM','C0','NĐ'):x=canh(i,C[i]) if i in C and not C[i].get('loi') else None
            elif p in('DC','DK','CT','BS'):x=dao_cu(i,P[i]) if i in P and not P[i].get('loi') else None
            elif p in('FX','KD'):x=ky_xao(i,F[i]) if i in F else None
            elif p=='CD':x=dong_tac(i,V) if V else None
            elif p=='BC':x=bieu_cam(i,V) if V else None
            elif p in('AT','GT'):x=am(i)
        except Exception as e:x=None;print(i,'lỗi chấm',repr(e)[:200])
        s=M.get(i,{});rec=dict(id=i,ten=a['ten'],nhom=a['nhom'])
        if x is None:rec.update(trang_thai='THIẾU ĐO',diem=None,loi=['chưa có số liệu đo']);R[i]=rec;continue
        k,nang,hs=x;may={a:None if v is None else round(v,2) for a,v in k.items()}
        # điểm soi hình (người máy nhìn khung dựng thật) kéo tiêu chí tương ứng: lấy trung bình với số đo
        ket=dict(may)
        for t in TS:
            if s.get(t) is not None:ket[t]=round(s[t] if ket[t] is None else ket[t]*.5+s[t]*.5,2)
        nang=nang+s.get('hold',[]);d=tong(ket);can=p not in('AT','GT') and not s
        rec.update(tieu_chi=ket,may=may,soi={t:s[t] for t in TS if t in s},diem=d,do=hs,loi=nang,ghi_chu=s.get('ghi',''),trang_thai='HOLD' if nang else 'CHƯA SOI HÌNH' if can else 'PASS' if d>=NG else 'DƯỚI CHUẨN');R[i]=rec
    T=tron();KB=canh_thu();print({i:(r['trang_thai'],r['diem']) for i,r in KB.items()});ex=dict(nguong=NG,trong_so=TS,tron_am=T,canh_thu=KB,tong={},ma=R)
    for r in R.values():ex['tong'][r['trang_thai']]=ex['tong'].get(r['trang_thai'],0)+1
    (Q/'diem.json').write_text(json.dumps(ex,ensure_ascii=False,indent=0));print(ex['tong'],T)
    with open(Q/'diem.csv','w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(['ma','ten','nhom','trang_thai','diem','hinh','chuyen_dong','bieu_cam','canh_sang_may','am_thanh','dung_lai_hieu_nang','loi','so_do','ghi_chu'])
        for r in R.values():k=r.get('tieu_chi',{});w.writerow([r['id'],r['ten'],r['nhom'],r['trang_thai'],r['diem'],*[k.get(t) for t in TS],'; '.join(r['loi']),json.dumps(r.get('do',{}),ensure_ascii=False),r.get('ghi_chu','')])
    g={}
    for r in R.values():
        if r['diem'] is not None:g.setdefault(r['nhom'],[]).append((r['diem'],r['id']))
    for n,v in g.items():v.sort();print(f"{n}: {len(v)} mã, thấp {v[0]}, giữa {v[len(v)//2][0]}, cao {v[-1]}")
if __name__=='__main__':main()
