"""32 đạo cụ và thú nuôi thiếu theo kịch bản 250 tập, nặn bằng tools/rig/nan.glsl (hình khối thật, không lấy tài sản ngoài).
python tools/rig/bo_sung.py → art/bo-sung/*.webp, rig/props/*.webp, props.json và data/bo-sung.json.
Mã BS09, BS17, BS21 có công thức nặn nhưng không tập nào cần nên không tính vào kho."""
import json,base64
import numpy as np,cv2
from PIL import Image
from prep import ROOT,CACHE,bleed
# mã: tên, cỡ thật (m), kiểu biến đổi, tập dùng, điểm cầm
M={'BS01':('Ô che mưa',.95,'xoay',[189],(.5,.80)),'BS02':('Thang gỗ',2.2,'bop',[41],(.5,.5)),'BS03':('Cần câu có phao',1.6,'bop',[3,10],(.06,.93)),'BS04':('Xe nôi',1.05,'chay',[10],(.9,.1)),'BS05':('Quạt nan cầm tay',.42,'bop',[33,178],(.5,.90)),'BS06':('Quạt trần',1.3,'xoay',[21,119],(.5,.5)),'BS07':('Võng',2.6,'bop',[14],(.5,.5)),'BS08':('Búa gỗ xử án',.40,'bop',[74,141,240],(.86,.86)),'BS10':('Huy chương vàng',.24,'xoay',[164],(.5,.1)),'BS11':('Con cá',.42,'chay',[3,91,122],(.2,.5)),'BS12':('Nồi cá kho',.40,'bop',[4,135,202,242],(.5,.55)),
'BS13':('Bánh mì kẹp',.34,'bop',[127,136,173],(.5,.6)),'BS14':('Kẹo mút',.26,'xoay',[149,216],(.5,.92)),'BS15':('Cái thìa',.22,'bop',[84,133,140,143],(.8,.85)),'BS16':('Ngọn hải đăng',5,'bat',[212],(.5,.5)),'BS18':('Kéo cắt tóc',.22,'keo',[38],(.5,.85)),'BS19':('Ghế cắt tóc',1.35,'xoay',[38],(.5,.5)),'BS20':('Va li kéo',.85,'chay',[80],(.5,.03)),'BS22':('Cây rau xanh',.30,'bop',[133,204,233],(.5,.94)),'BS23':('Thảm chùi chân',.75,'cuon',[246],(.5,.5)),'BS24':('Dây pháo đỏ',.60,'chay',[66],(.5,.03)),'BS25':('Hộp kem ba viên',.26,'bop',[4,131,146,157],(.5,.75)),
'BS26':('Bồn cầu',.80,'nap',[12,69],(.5,.5)),'BS27':('Núi muối và xẻng',1.5,'bop',[130],(.5,.5)),'BS28':('Cổng về đích',4,'bop',[47,72,181,198],(.5,.5)),'BS29':('Chồng chăn gối',.85,'bop',[6,93,211],(.5,.6)),'BS30':('Túi lưới rau củ',.45,'bop',[95],(.5,.12)),'BS31':('Buồng thang máy',2.5,'bat',[6,93,106,146,241],(.5,.5)),'BS32':('Huy hiệu ngôi sao',.14,'xoay',[9],(.5,.5)),'BS33':('Gói cốm lá sen',.30,'bop',[33],(.5,.75)),'BS34':('Mèo mướp',.48,'chay',[113],(.5,.6)),'BS35':('Chó con vàng',.52,'chay',[139],(.5,.6))}
def main():
    art=ROOT/'art/bo-sung';art.mkdir(parents=True,exist_ok=True);out=ROOT/'rig/props';f=out/'props.json';db=json.loads(f.read_text()) if f.exists() else {};L=[]
    for n,(ten,sz,mo,tap,cam) in M.items():
        im=cv2.imread(str(CACHE/f'nan/{n}.png'),-1);dp=cv2.imread(str(CACHE/f'nan/{n}-d.png'),-1)[...,2].astype(np.float32)/255
        a=im[...,3].astype(np.float32)/255;H,W=a.shape;ys,xs=np.where(a>.1);x0,x1,y0,y1=max(0,xs.min()-5),min(W,xs.max()+6),max(0,ys.min()-5),min(H,ys.max()+6);c=im[y0:y1,x0:x1,2::-1];al=a[y0:y1,x0:x1];D=dp[y0:y1,x0:x1];h,w=al.shape;s=min(1,(760 if sz>=1.5 else 560)/max(h,w));tw,th=max(8,int(w*s)),max(8,int(h*s))
        A_=cv2.resize(al,(tw,th),interpolation=cv2.INTER_AREA);tex=np.dstack([cv2.resize(bleed(c,al),(tw,th),interpolation=cv2.INTER_AREA),(A_*255).astype(np.uint8)]);Image.fromarray(tex,'RGBA').save(out/f'{n}.webp',quality=88,method=5,exact=True)
        S=1000;yy=np.linspace(0,1,S,dtype=np.float32)[:,None,None];xx=np.linspace(-1,1,S,dtype=np.float32)[None,:,None];bg=(np.array([58,74,104],np.float32)*(1-yy)+np.array([22,28,44],np.float32)*yy)*(1-.28*xx*xx);r=im[...,2::-1].astype(np.float32)*a[...,None]+bg*(1-a[...,None]);Image.fromarray(np.clip(r,0,255).astype(np.uint8)).save(art/f'{n}.webp',quality=90,method=5)
        fg=al>.6;q=np.percentile(D[fg],2),np.percentile(D[fg],98);D=np.clip((D-q[0])/max(1e-3,q[1]-q[0]),0,1);w_=fg.astype(np.float32);sg=max(h,w)*.03;D=np.where(fg,D,cv2.GaussianBlur((D*w_).astype(np.float32),(0,0),sg)/np.maximum(cv2.GaussianBlur(w_,(0,0),sg),1e-3));d=np.clip(cv2.resize(D.astype(np.float32),(32,32),interpolation=cv2.INTER_AREA),0,1)
        col=al.sum(1);cy=(np.arange(h)*col).sum()/col.sum()/h;db[n]=dict(ten=ten,anh=f'{n}.webp',kt=[tw,th],co=sz,mo=mo,cam=list(cam),tam=round(float(cy),3),day=.5 if sz<1.2 else .3,noi=base64.b64encode((d*255).astype(np.uint8).tobytes()).decode(),phu=round(float(fg.mean()),3))
        L.append(dict(id=n,ten=ten,nhom='Đạo cụ bổ sung 2026',dot='BO_SUNG',mota='Nặn khối 3D bằng hàm khoảng cách vì kịch bản cần mà kho 563 mã chưa có.',lien_quan=', '.join(f'AI{t:03d}' for t in tap),taps=tap))
    f.write_text(json.dumps(db,ensure_ascii=False,separators=(',',':')));(ROOT/'data/bo-sung.json').write_text(json.dumps(L,ensure_ascii=False,indent=1));print(len(L),'đạo cụ bổ sung; tổng',len(db))
if __name__=='__main__':main()
