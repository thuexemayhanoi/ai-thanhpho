"""Khoá nền: ảnh gốc của đạo cụ nằm trên nền xanh đen phẳng, nên loang từ mép ảnh theo màu nền là biết chính xác đâu là vật.
khoa(id) → (alpha theo màu nền ở cỡ gốc, màu nền). Dùng để cắt mảng nền sót và tìm phần vật bị tách nhầm."""
import json
import numpy as np,cv2
from prep import ROOT
T=json.loads((ROOT/'data/tiles.json').read_text())
def goc(i):
    t=T.get(i);p=ROOT/(t['file'] if t else f'art/props/{i}.webp');g=cv2.imread(str(p),cv2.IMREAD_COLOR)
    return g[t['y']:t['y']+t['h'],t['x']:t['x']+t['w']] if t else g
def khoa(i,tol=11,lo=True):
    g=goc(i);H,W=g.shape[:2];k=max(3,W//60);f=g.astype(np.float32);b=np.concatenate([f[:k].reshape(-1,3),f[-k:].reshape(-1,3),f[:,:k].reshape(-1,3),f[:,-k:].reshape(-1,3)]);m=np.median(b,0)
    d=np.abs(cv2.GaussianBlur(f,(0,0),max(.6,W/500))-m).max(2);bg=(d<tol).astype(np.uint8);n,l,s,_=cv2.connectedComponentsWithStats(bg,connectivity=4);e=np.unique(np.r_[l[0],l[-1],l[:,0],l[:,-1]]);out=np.isin(l,e[e>0])&(bg>0)
    if lo:  # lỗ kín bên trong cùng màu nền và phẳng lì (khung tranh, quai túi) cũng là nền
        for q in range(1,n):
            if s[q,4]>.006*H*W and not out[l==q].any():
                z=cv2.erode((l==q).astype(np.uint8),np.ones((3,3)))>0
                if z.sum()>50 and d[z].mean()<3.2 and f[z].std(0).max()<2.4:out|=l==q
    return (~out).astype(np.float32),m,g
KINH={'DK74','CT143','CT118','CT148','DK50','CT113','CT088','CT152','CT156'}          # vật trong suốt hoặc vẽ bằng ánh sáng
RIENG={'DK05':(34,70)}                                                                  # ảnh có tường vân phía sau
def tach(i,U):
    from prep import CACHE,clean,bleed,blur8
    g=goc(i)[...,::-1].copy();up=U(g) if max(g.shape)<700 else g;H,W=up.shape[:2];f=cv2.GaussianBlur(up.astype(np.float32),(0,0),1.0);k=max(5,W//60)
    b=np.concatenate([f[:k].reshape(-1,3),f[-k:].reshape(-1,3),f[:,:k].reshape(-1,3),f[:,-k:].reshape(-1,3)]);m=np.median(b,0);d=np.abs(f-m).max(2);t0,t1=RIENG.get(i,(11,30))
    A=cv2.imread(str(CACHE/f'props/{i}.png'),-1)[...,3].astype(np.float32)/255;A=cv2.resize(A,(W,H),interpolation=cv2.INTER_AREA)
    def loang(free):
        n,l=cv2.connectedComponents(free.astype(np.uint8),connectivity=4);e=np.unique(np.r_[l[0],l[-1],l[:,0],l[:,-1]]);return np.isin(l,e[e>0])&(free>0)
    nen=loang(d<t0);gan=cv2.dilate((A>.35).astype(np.uint8),np.ones((9,9)))>0;wall=cv2.dilate(((d>=t1)&gan|(d>=max(82,t1+20))).astype(np.uint8),cv2.getStructuringElement(2,(5,5)));kin=~loang(1-wall);kin=cv2.erode(kin.astype(np.uint8),cv2.getStructuringElement(2,(5,5)))>0
    if i=='CT174':sol=A>.5;nen=~cv2.dilate((A>.5).astype(np.uint8),np.ones((9,9))).astype(bool)
    else:
        sol=(kin|(A>.6))&~nen
        # lỗ kín cùng màu nền, phẳng lì: khung tranh, quai cầm
        n,l,s,_=cv2.connectedComponentsWithStats(((d<t0)&~nen).astype(np.uint8),connectivity=4)
        for q in np.argsort(-s[1:,4])[:40]+1:
            if s[q,4]<.0035*H*W:break
            z=cv2.erode((l==q).astype(np.uint8),np.ones((5,5)))>0
            if z.sum()>200 and d[z].mean()<3.4 and f[z].std(0).max()<2.6:sol&=l!=q;nen|=l==q
    n,l,s,_=cv2.connectedComponentsWithStats(sol.astype(np.uint8),connectivity=8)
    if n>2:keep=s[:,4]>max(90,.0012*s[1:,4].max());keep[0]=False;sol=keep[l]
    a=cv2.GaussianBlur(cv2.erode(sol.astype(np.uint8),np.ones((2,2))).astype(np.float32),(0,0),1.15);a=np.clip((a-.18)/.64,0,1)
    mem=np.clip((d-t0+1)/78,0,.9)*(~nen);
    if i in KINH:a=np.where(sol,np.clip(.22+d/95,0,1)*a,0)
    al=np.maximum(a,cv2.GaussianBlur(mem.astype(np.float32),(0,0),.8));al[:2]=al[-2:]=0;al[:,:2]=al[:,-2:]=0;al=np.where(al<.02,0,al).astype(np.float32)
    I=up.astype(np.float32);F=np.clip((I-(1-al[...,None])*m)/np.maximum(al[...,None],.08),0,255);C_,_=clean(up,al);w=(sol[...,None]).astype(np.float32);rgb=bleed((C_*w+F*(1-w)).astype(np.uint8),al)
    o=CACHE/'khoa';o.mkdir(exist_ok=True);cv2.imwrite(str(o/f'{i}.png'),np.dstack([rgb[...,::-1],(al*255).astype(np.uint8)]));return round(float((al>.5).mean()),3)
if __name__=='__main__':
    import sys,time;from prep import CACHE,upscaler
    A=[a['id'] for a in json.loads((ROOT/'data/assets.json').read_text()) if a['id'][:2] in('DC','DK','CT')];ids=sys.argv[1:] or A;U=upscaler();t=time.time()
    for k,i in enumerate(ids):
        r=tach(i,U)
        if len(ids)<30 or k%40==0:print(i,r,round(time.time()-t,1),flush=True)
