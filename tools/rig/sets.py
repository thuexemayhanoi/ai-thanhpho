"""Dựng 14 bối cảnh thành ba lớp hậu, trung, tiền cảnh có hình học thật từ độ sâu.
Sàn được khớp về mặt phẳng y=0 nên bóng đổ, phản chiếu và bàn chân nằm đúng chỗ."""
import sys,json
import numpy as np,cv2
from PIL import Image
from prep import ROOT,CACHE,bleed
from build import lama,dil,ero,smooth
# đường chân trời (tỉ lệ chiều cao), tên, hướng sáng chính, mặt sàn bóng, ngày/đêm gốc
S={'BM01':(.50,'Nhà mái đỏ',(.35,.55,-.2),.34,0),'BM02':(.55,'Phố Hà Nội thu nhỏ',(-.35,.7,.4),.26,0),'BM03':(.56,'Ga thời gian',(.1,.9,.3),.42,0),'BM04':(.50,'Đài thiên văn',(0,.6,-.4),.40,1),
'BM05':(.50,'Văn phòng ven sông',(0,.7,.3),.42,0),'BM06':(.50,'Chợ đêm bến sông',(.2,.7,.2),.34,0),'BM07':(.50,'Lớp học',(-.6,.7,.3),.32,0),'BM08':(.57,'Sân vận động',(.1,.9,.2),.06,0),'C01':(.60,'Mặt Cầu Đồng Bộ',(-.6,.5,-.1),.24,0),
'NĐ01':(.52,'Phòng khế ước',(0,.6,-.3),.40,1),'NĐ02':(.52,'Đài phát nhiễu',(0,.6,-.4),.44,1),'NĐ03':(.60,'Kho ký ức',(0,.6,-.3),.44,1),'NĐ04':(.53,'Lò đúc',(-.5,.4,-.1),.36,1),'NĐ05':(.55,'Nhà đấu giá',(0,.7,-.2),.42,1)}
FOV=42.;CAMH=1.12;ZC=4.5
def build(n):
    hr,ten,key,gl,dem=S[n];up=cv2.imread(str(CACHE/f'sets/{n}.png'))[...,::-1].copy();H4,W4=up.shape[:2];H,W=H4//4,W4//4;D=np.load(CACHE/f'sets/{n}.npz')['depth'];D=cv2.resize(D,(W,H),interpolation=cv2.INTER_CUBIC);im=cv2.resize(up,(W,H),interpolation=cv2.INTER_AREA)
    f=H/2/np.tan(np.radians(FOV/2));v0=hr*H;yy,xx=np.mgrid[0:H,0:W].astype(np.float32);fi=np.maximum(yy-v0,0)/(CAMH*f)                 # 1/Z của mặt sàn
    # khớp độ sâu tương đối với mặt phẳng sàn (RANSAC)
    reg=(yy>H*.8)&(np.abs(xx-W/2)<W*.36);d,t=D[reg],fi[reg];rng=np.random.default_rng(0);best=(0,1,0)
    for _ in range(400):
        i,j=rng.integers(0,len(d),2)
        if abs(d[i]-d[j])<1e-3:continue
        a=(t[i]-t[j])/(d[i]-d[j]);b=t[i]-a*d[i];c=(np.abs(a*d+b-t)<.012).sum() if a>0 else 0
        if c>best[0]:best=(c,a,b)
    a,b=best[1:];ok=np.abs(a*d+b-t)<.012
    if ok.sum()>200:a,b=np.polyfit(d[ok],t[ok],1)
    inv=np.clip(cv2.bilateralFilter((a*D+b).astype(np.float32),7,.03,7),1/46,1/1.9);floor=(np.abs(inv-fi)<np.maximum(.028,fi*.17))&(yy>v0+.1*H);floor=ero(dil(floor,2),3)
    inv=np.where(floor,fi,inv);Z=1/inv;near=~floor&(Z<3.75);near&=(yy>H*.12)|(Z<3.2);mid=~floor&~near&(Z<11.)
    def tidy(m,k):
        m=dil(ero(m,1),2);c,l,s,_=cv2.connectedComponentsWithStats(m.astype(np.uint8));g=s[:,4]>k;g[0]=False;return g[l]
    near=tidy(near,900);Zs=1/cv2.medianBlur(inv.astype(np.float32),5);midA=tidy(mid&~near&(Zs<6.),900);midB=tidy(mid&~near&~midA,900);mid=midA|midB
    bg1=lama(im,dil(near,5).astype(np.uint8)) if near.any() else im;bgA=lama(bg1,dil(near|midA,5).astype(np.uint8)) if midA.any() else bg1;bg2=lama(bgA,dil(near|mid,5).astype(np.uint8)) if midB.any() else bgA
    def fillz(m):
        """độ sâu phía sau phần đã cắt: sàn nếu dưới chân trời, ngược lại lấy từ vùng xa lân cận"""
        w=(~dil(m,4)&~floor).astype(np.float32);q=cv2.GaussianBlur(np.minimum(inv,1/9)*w,(0,0),18)/np.maximum(cv2.GaussianBlur(w,(0,0),18),1e-3);far=np.clip(np.where(cv2.GaussianBlur(w,(0,0),18)>.004,q,1/20),1/46,1/6)
        return np.where(dil(m,4),np.maximum(far,np.where(yy>v0+.13*H,fi,0)),inv)
    out=ROOT/'rig/sets'/n;out.mkdir(parents=True,exist_ok=True);lop=[]
    def add(ten_,mask,src,iv,step,**k):
        x0,x1,y0,y1=0,W,0,H
        if mask is not None:
            ys,xs=np.where(mask);x0,x1,y0,y1=max(0,xs.min()-6),min(W,xs.max()+7),max(0,ys.min()-6),min(H,ys.max()+7)
        gx=np.unique(np.r_[np.arange(x0,x1,step),x1-1]).astype(np.float32);gy=np.unique(np.r_[np.arange(y0,y1,step),y1-1]).astype(np.float32)
        if mask is None:                                                # nới bốn phía bằng ảnh lật gương để máy quay hất lên, quét ngang không hở nền
            gx=np.r_[np.linspace(-.95*W,-12,30),gx,np.linspace(W+11,1.95*W,30)].astype(np.float32);gy=np.r_[np.linspace(-.95*H,-12,24),gy].astype(np.float32)
        GX,GY=np.meshgrid(gx,gy);iz=cv2.remap(iv.astype(np.float32),np.clip(GX,0,W-1),np.clip(GY,0,H-1),cv2.INTER_LINEAR);z=1/iz
        X=(GX-W/2)/f*z;Y=CAMH-(GY-v0)/f*z;Z=ZC-z;UU,VV=(GX-x0)/(x1-x0-1),(GY-y0)/(y1-y0-1)
        if mask is None:                                                # trải tiếp mặt sàn về phía người xem bằng ảnh sàn lật gương, máy lùi xa không thấy mép sàn
            t=np.r_[.04,.1,np.arange(.2,3,.2),np.arange(3,10.1,.5)][:,None].astype(np.float32);xb,zb=X[-1:],z[-1:];xe=xb*(1+t*.30);ok=cv2.blur(floor[:,W//8:-W//8].mean(1).astype(np.float32).reshape(-1,1),(1,9)).ravel()>.78;run=int(np.argmin(ok[::-1][3:]))+3 if not ok.all() else H//3;L=float(np.clip(CAMH*f/max(8.,H-1-run*.9-v0)-zb.mean(),.35,3.2));print(n,'sàn lật',round(L,2),'m');tw=L-np.abs(np.mod(t,2*L)-L);ze=zb+tw;X=np.r_[X,xe];Y=np.r_[Y,np.repeat(Y[-1:],len(t),0)*np.maximum(0,1-t*3)];Z=np.r_[Z,Z[-1:]+t];UU=np.r_[UU,(W/2+xe*f/ze)/(W-1)];VV=np.r_[VV,(v0+CAMH*f/ze-(v0+CAMH*f/zb-(H-1))*np.maximum(0,1-tw*1.2))/(H-1)];GX=np.r_[GX,np.repeat(GX[-1:],len(t),0)];iz=np.r_[iz,np.repeat(iz[-1:],len(t),0)]
        V=np.stack([X,Y,Z,UU,VV],-1).astype('<f4').reshape(-1,5);r,c=GX.shape;q=np.arange(r*c).reshape(r,c);A,B,C,E=q[:-1,:-1],q[:-1,1:],q[1:,:-1],q[1:,1:];I=np.concatenate([np.stack([A,C,B],-1).reshape(-1,3),np.stack([B,C,E],-1).reshape(-1,3)])
        q3=iz.reshape(-1)[I];I=I[q3.max(1)/q3.min(1)<(1e9 if mask is None else 1.32)]
        if mask is not None:
            keep=cv2.remap(dil(mask,step+1).astype(np.float32),GX,GY,cv2.INTER_NEAREST).reshape(-1)>0;I=I[keep[I].any(1)]
        I=I.astype('<u4');X0,X1,Y0,Y1=x0*4,x1*4,y0*4,y1*4;tex=up[Y0:Y1,X0:X1].astype(np.float32);chg=np.abs(src.astype(int)-im).sum(2)>0
        if chg.any():
            w=cv2.resize(cv2.GaussianBlur(dil(chg,1).astype(np.float32),(0,0),1.5),(W4,H4))[Y0:Y1,X0:X1][...,None];tex=tex*(1-w)+cv2.resize(src,(W4,H4),interpolation=cv2.INTER_CUBIC)[Y0:Y1,X0:X1]*w
        tex=np.clip(tex,0,255).astype(np.uint8);fn=ten_+'.webp'
        if mask is not None:
            al=cv2.ximgproc.guidedFilter(im.astype(np.float32)/255,mask.astype(np.float32),5,1e-3);al=np.clip((al-.25)/.5,0,1);al=cv2.resize(al.astype(np.float32),(W4,H4),interpolation=cv2.INTER_CUBIC)[Y0:Y1,X0:X1];al=np.clip(al,0,1);tex=np.dstack([bleed(tex,al),(al*255).astype(np.uint8)])
        Image.fromarray(tex).save(out/fn,quality=84,method=4);(out/(ten_+'.bin')).write_bytes(V.tobytes()+I.tobytes());lop.append(dict(ten=ten_,anh=fn,luoi=ten_+'.bin',v=len(V),i=int(I.size),**k))
    hz=fillz(near|mid);hs=cv2.GaussianBlur(hz.astype(np.float32),(0,0),9);hz=np.where(dil(floor|((yy>v0+.13*H)&dil(near|mid,4)),1),hz,hs)
    def band(mk,lo,hi):
        """độ sâu trong một dải, lan ra ngoài mép để không bị kéo vệt"""
        w=ero(mk,2).astype(np.float32);v=np.clip(inv,1/hi,1/lo)*w;o=np.zeros_like(v);r=np.zeros_like(v)
        for sg in(3,9,30):
            k=cv2.GaussianBlur(w,(0,0),sg);u=cv2.GaussianBlur(v.astype(np.float32),(0,0),sg)/np.maximum(k,1e-4);t=(r==0)&(k>.02);o[t]=u[t];r[t]=1
        o[r==0]=1/hi;return np.where(w>0,np.clip(inv,1/hi,1/lo),o)
    add('hau',None,bg2,hz,9,san=1)
    if midB.any():add('trung2',midB,bgA,band(midB,5.4,11.),6,trong=1)
    if midA.any():add('trung',midA,bg1,band(midA,3.5,6.4),6,trong=1)
    if near.any():add('tien',near,im,band(near,1.9,3.9),6,trong=1,truoc=1)
    m=im.reshape(-1,3).astype(np.float32)/255;mean=m.mean(0);l=m.max(1);hot=m[l>=np.quantile(l,.97)].mean(0);nm=lambda c,s:[round(float(x),3) for x in c/ c.max()*s];amb=mean/mean.max()*.42+.58;base=.46 if dem else .5
    den=dict(key=[round(float(x),3) for x in np.array(key)/np.linalg.norm(key)*np.array([1,1,1])],keyC=nm(hot*.6+.4*hot.max(),.60 if dem else .66),amb=[round(float(x),3) for x in amb*base],rim=nm(hot,.95 if dem else .75))
    den['key'][2]=max(den['key'][2],.45);q=np.array(den['key']);den['key']=[round(float(x),3) for x in q/np.linalg.norm(q)]
    (out/'set.json').write_text(json.dumps(dict(id=n,ten=ten,lop=lop,may=dict(eye=[0,CAMH,ZC],fov=FOV,shift=round(1-2*hr,4)),san=gl,den=den),ensure_ascii=False,separators=(',',':')))
    print(n,[l['ten'] for l in lop],f'sàn {floor.mean():.2f} gần {near.mean():.2f} trung {mid.mean():.2f}',round(float(ok.mean()),2),flush=True)
if __name__=='__main__':
    for n in sys.argv[1:] or S:build(n)
