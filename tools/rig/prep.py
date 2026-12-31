"""Chuẩn bị ảnh gốc cho phim trường: phóng nét x4, tách nền, lọc viền, đo độ sâu. Chạy offline bằng CPU.
Ảnh gốc trong art/ không bị ghi đè. Kết quả trung gian nằm ở thư mục cache (ngoài Git).
  python tools/rig/prep.py cast NV01 NV02 ...   |  sets  |  scenes  |  props
Mô hình (đều mã nguồn mở, tải một lần vào $PT_MODELS): Real-ESRGAN general-x4v3 (BSD-3),
IS-Net general-use (Apache-2.0), Depth Anything V2 Small (Apache-2.0)."""
import os,sys,time
from pathlib import Path
import numpy as np, cv2
ROOT=Path(__file__).resolve().parents[2]
MODELS=Path(os.environ.get('PT_MODELS',ROOT.parent/'models'))
CACHE=Path(os.environ.get('PT_CACHE',ROOT.parent/'pt-cache'));CACHE.mkdir(parents=True,exist_ok=True)
_s={}
def imread(p):
    from PIL import Image
    return np.asarray(Image.open(p).convert('RGB'))
def upscaler():
    if 'up' in _s:return _s['up']
    import torch,torch.nn as nn
    class SRVGG(nn.Module):
        def __init__(s,nf=64,nc=32,up=4):
            super().__init__();s.up=up
            b=[nn.Conv2d(3,nf,3,1,1),nn.PReLU(nf)]
            for _ in range(nc):b+=[nn.Conv2d(nf,nf,3,1,1),nn.PReLU(nf)]
            b+=[nn.Conv2d(nf,3*up*up,3,1,1)];s.body=nn.ModuleList(b);s.ps=nn.PixelShuffle(up)
        def forward(s,x):
            o=x
            for m in s.body:o=m(o)
            return s.ps(o)+nn.functional.interpolate(x,scale_factor=s.up,mode='nearest')
    a=torch.load(MODELS/'realesr-general-x4v3.pth',map_location='cpu')['params']
    b=torch.load(MODELS/'realesr-general-wdn-x4v3.pth',map_location='cpu')['params']
    m=SRVGG();m.load_state_dict({k:.35*a[k]+.65*b[k] for k in a});m.eval()
    def run(im,tile=256,pad=12):
        H,W=im.shape[:2];out=np.zeros((H*4,W*4,3),np.float32)
        x=im.astype(np.float32)/255
        with torch.inference_mode():
            for y0 in range(0,H,tile):
                for x0 in range(0,W,tile):
                    y1,x1=min(H,y0+tile),min(W,x0+tile)
                    a0,b0,a1,b1=max(0,y0-pad),max(0,x0-pad),min(H,y1+pad),min(W,x1+pad)
                    t=torch.from_numpy(x[a0:a1,b0:b1].transpose(2,0,1)[None].copy())
                    r=m(t)[0].numpy().transpose(1,2,0)
                    out[y0*4:y1*4,x0*4:x1*4]=r[(y0-a0)*4:(y1-a0)*4,(x0-b0)*4:(x1-b0)*4]
        return (np.clip(out,0,1)*255+.5).astype(np.uint8)
    _s['up']=run;return run
def ort(name):
    if name not in _s:
        import onnxruntime as o
        so=o.SessionOptions();so.intra_op_num_threads=os.cpu_count();so.enable_cpu_mem_arena=False;so.enable_mem_pattern=False
        _s[name]=o.InferenceSession(str(MODELS/name),so,providers=['CPUExecutionProvider'])
    return _s[name]
def matte(im):
    s=ort(os.environ.get('PT_MATTE','isnet.onnx'));H,W=im.shape[:2]
    L=max(H,W);p=np.zeros((L,L,3),np.float32)+im[:8].reshape(-1,3).mean(0)
    oy,ox=(L-H)//2,(L-W)//2;p[oy:oy+H,ox:ox+W]=im
    x=cv2.resize(p,(1024,1024),interpolation=cv2.INTER_AREA)/255
    isnet='isnet' in os.environ.get('PT_MATTE','isnet.onnx')
    x=((x-.5) if isnet else (x-[.485,.456,.406])/[.229,.224,.225]).astype(np.float32).transpose(2,0,1)[None]
    r=s.run(None,{s.get_inputs()[0].name:x})[0 if isnet else -1].squeeze().astype(np.float32)
    if isnet:r=(r-r.min())/(r.max()-r.min())
    if r.min()<-.01 or r.max()>1.01:r=1/(1+np.exp(-r))
    return np.clip(cv2.resize(r,(L,L),interpolation=cv2.INTER_CUBIC)[oy:oy+H,ox:ox+W],0,1)
def depth(im,size=770):
    s=ort('da2s.onnx');H,W=im.shape[:2];k=size/max(H,W)
    h,w=max(14,round(H*k/14)*14),max(14,round(W*k/14)*14)
    x=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    x=((x-[.485,.456,.406])/[.229,.224,.225]).astype(np.float32).transpose(2,0,1)[None]
    r=s.run(None,{s.get_inputs()[0].name:x})[0].squeeze()
    return cv2.resize(r,(W,H),interpolation=cv2.INTER_CUBIC)
def refine(im,a):
    """Làm nét viền: nền ảnh gốc là chuyển sắc phẳng nên độ lệch màu so với nền cho biết sợi tóc, khe tay."""
    g=cv2.ximgproc.guidedFilter(im.astype(np.float32)/255,a.astype(np.float32),6,1e-4)
    sure=(cv2.erode(a,np.ones((9,9)))>.9);far=cv2.dilate(a,np.ones((25,25)))<.04
    I=im.astype(np.float32);bg=(cv2.dilate(a,np.ones((15,15)))<.04).astype(np.float32)
    B=cv2.GaussianBlur(I*bg[...,None],(0,0),40)/np.maximum(cv2.GaussianBlur(bg,(0,0),40)[...,None],1e-3)
    lab=lambda x:cv2.cvtColor((np.clip(x,0,255)/255).astype(np.float32),cv2.COLOR_RGB2LAB)
    d=np.linalg.norm((lab(I)-lab(B))*[.8,1.5,1.5],axis=2);key=np.clip((d-5)/14,0,1)
    r=np.maximum(np.clip((g-.12)/.76,0,1),np.where(a>.02,key*np.clip(a*3,0,1),0))
    hole=(key<.12)&(g<.75);r=np.where(hole&~sure,np.minimum(r,key*2),r)
    r=np.where(sure,1,np.where(far,0,r));n,l,st,_=cv2.connectedComponentsWithStats((r>.3).astype(np.uint8),connectivity=8)
    if n>2:
        keep=st[:,4]>max(60,.002*st[1:,4].max());keep[0]=True;r=np.where(keep[l],r,0)
    return r.astype(np.float32)
def solidify(a,d):
    """Vá chỗ áo tối trùng màu nền: độ sâu cho biết phần nào thuộc nhân vật. Bỏ qua dải sàn dưới chân."""
    fg=a>.95;bg=cv2.dilate(a,np.ones((21,21)))<.03
    if fg.sum()<500 or bg.sum()<500:return a
    H=a.shape[0];ys=np.where(fg.any(1))[0];y1=ys[-1];o=a.copy();yy=np.arange(H)
    B=np.array([np.median(d[y][bg[y]]) if bg[y].sum()>20 else np.nan for y in range(H)]);ok=~np.isnan(B);B=np.interp(yy,yy[ok],B[ok])
    lo=B[:,None];f=np.array([np.percentile(d[y][fg[y]],12) if fg[y].sum()>20 else np.nan for y in range(H)]);ok=~np.isnan(f);f=np.interp(yy,yy[ok],f[ok])[:,None]
    q=(d-lo)/np.maximum(f-lo,1e-3);m=(q>.72).astype(np.uint8);m[int(y1-.07*(y1-ys[0])):]=0
    m=cv2.erode(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11)));m=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.5)
    o=np.maximum(o,m)
    inv=(o<.5).astype(np.uint8);n,l,st,_=cv2.connectedComponentsWithStats(inv,connectivity=4)
    small=(st[:,4]<60);small[0]=False;o=np.where(small[l],1,o)
    return o.astype(np.float32)
def blur8(x,sg,k=8):
    """Làm mờ rộng ở độ phân giải thấp rồi phóng lại: nhanh hơn hàng chục lần, sai khác không thấy được."""
    h,w=x.shape[:2];q=cv2.resize(x,(max(4,w//k),max(4,h//k)),interpolation=cv2.INTER_AREA);return cv2.resize(cv2.GaussianBlur(q,(0,0),max(.6,sg/k)),(w,h),interpolation=cv2.INTER_LINEAR)
def clean(im,a):
    """Khử màu nền bám ở viền: ước lượng nền B rồi giải F=(I-(1-a)B)/a, lan màu chắc chắn ra mép."""
    I=im.astype(np.float32);bgm=(a<.02).astype(np.float32)
    num=blur8(I*bgm[...,None],25);den=blur8(bgm,25)[...,None];num2=blur8(I*bgm[...,None],120,16);den2=blur8(bgm,120,16)[...,None]
    B=np.where(den>.02,num/np.maximum(den,1e-4),num2/np.maximum(den2,1e-4))
    F=np.clip((I-(1-a[...,None])*B)/np.maximum(a[...,None],.12),0,255)
    solid=(cv2.erode(a,np.ones((5,5)))>.97).astype(np.float32)
    n=blur8(I*solid[...,None],5,2);d=blur8(solid,5,2)[...,None]
    near=n/np.maximum(d,1e-4);w=np.clip((a[...,None]-.55)/.4,0,1);w=np.where(d>.01,w,1)
    F=F*w+near*(1-w)
    return np.clip(F,0,255).astype(np.uint8),B
def bleed(rgb,a,r=24):
    """Kéo màu ra ngoài vùng trong suốt để lấy mẫu mip/tuyến tính không bị viền đen."""
    H,W=a.shape;m=(a>.4).astype(np.float32);k=max(1,int(max(H,W)/360));h,w=max(4,H//k),max(4,W//k)
    q=cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA);o=cv2.resize(rgb.astype(np.float32)*m[...,None],(w,h),interpolation=cv2.INTER_AREA);res=np.zeros_like(o);done=np.zeros((h,w),bool)
    t=q>.05;res[t]=o[t]/q[t][:,None];done|=t
    for s in(1.2,3.5,10,40):
        d=cv2.GaussianBlur(q,(0,0),s);n=cv2.GaussianBlur(o,(0,0),s);t=~done&(d>1e-3);res[t]=n[t]/d[t][:,None];done|=t
    f=cv2.resize(res,(W,H),interpolation=cv2.INTER_LINEAR);return np.where(m[...,None]>0,rgb,np.clip(f,0,255)).astype(np.uint8)
def one(kind,p,cut=True):
    out=CACHE/kind;out.mkdir(parents=True,exist_ok=True);n=p.stem
    if (out/f'{n}.npz').exists():return
    t=time.time();im=imread(p);up=upscaler()(im)
    d=depth(im);a=None
    if cut:
        half=cv2.resize(up,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
        a=solidify(refine(half,matte(half)),cv2.resize(d,(half.shape[1],half.shape[0])))
        a=np.clip(cv2.resize(a,(up.shape[1],up.shape[0]),interpolation=cv2.INTER_CUBIC),0,1)
        up,_=clean(up,a);up=bleed(up,a)
        cv2.imwrite(str(out/f'{n}.png'),np.dstack([up[...,::-1],(a*255).astype(np.uint8)]))
    else:cv2.imwrite(str(out/f'{n}.png'),up[...,::-1])
    np.savez_compressed(out/f'{n}.npz',depth=d.astype(np.float32));print(kind,n,up.shape,round(time.time()-t,1),'s',flush=True)
if __name__=='__main__':
    kind,ids=sys.argv[1],sys.argv[2:]
    if kind=='tiles':                                                  # 223 đạo cụ nằm trong các bảng ghép
        import json
        from PIL import Image
        T=json.loads((ROOT/'data/tiles.json').read_text());(CACHE/'cat').mkdir(exist_ok=True)
        for n,t in T.items():
            if (ids and n not in ids) or 'face' in t['file']:continue
            f=CACHE/'cat'/f'{n}.png'
            if not f.exists():Image.open(ROOT/t['file']).convert('RGB').crop((t['x'],t['y'],t['x']+t['w'],t['y']+t['h'])).save(f)
            one('props',f)
        sys.exit()
    src={'cast':'art/cast','sets':'art/sets','scenes':'art/scenes','masters':'art/masters','props':'art/props'}[kind]
    for p in sorted((ROOT/src).glob('*.webp')):
        if ids and p.stem not in ids:continue
        one(kind,p,kind in('cast','props'))
