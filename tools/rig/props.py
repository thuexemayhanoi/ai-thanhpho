"""272 đạo cụ: ảnh đã tách nền + khối nổi + điểm cầm + cách biến đổi. Kết quả: rig/props/*.webp và rig/props/props.json.
Lưới 3D dựng ngay trong trình duyệt (studio/props.js) từ bản đồ nổi 32×32 nên rất nhẹ."""
import sys,json,re,base64
import numpy as np,cv2
from PIL import Image
from prep import ROOT,CACHE,bleed
CO={9:'DK63',8:'CT046',6:'CT036',5:'CT030 CT242',4:'DC12 DC25 DK33 CT181 CT243',3.5:'DK69 DK78',3:'DK01 DK12 CT039',2.7:'DC08',2.4:'CT006 CT044 CT102 CT129 DK08 CT047',2.2:'DC04 DC26 DC38 DK31 CT049 CT097 CT125 CT134 CT217 CT234 CT156',2:'DC27 DC37 CT113 CT192 CT213 CT230 CT231 CT245',
1.85:'DC01 DC03 DC05 DC11 CT071 CT086 CT096 CT121 CT124 CT195',1.65:'CT013 CT185 CT189 CT190 CT209 DK09 DK28 DK29 DK51 DK60',1.5:'DC42 CT057 CT146 CT205 DC22',1.2:'DC16 DC21 DC23 DK20 CT089 CT194 CT028 CT235 CT184',.95:'CT012 CT023 DK06 DC15 DC20 CT174 CT173 CT137 CT147 CT218 CT249 CT172 CT187 DC45 CT115 CT040 CT033 CT078 CT080 DK40 CT042 CT128',
.6:'DC06 DC18 DC46 DK15 DC19 DK05 DK49 CT014 CT016 CT054 CT098 DK27 DK52 DK53 CT084 CT119 CT180 CT215 CT226 CT095 CT111 DK18 CT152 DK72 CT082 CT007 CT009 CT136 CT212',.2:'DK02 DK32 DC28 DC30 DC41 DK57 DK70 CT088 CT142 CT219',.14:'DK77'}
SZ={i:k for k,v in CO.items() for i in v.split()}
RULE=[('tach',r'đôi|cặp|hai nửa|hai mảnh|hai mặt|tách|giày|dép|sinh đôi|song sinh|nhẫn|bánh kem|nửa'),('gap',r'thiệp|sách|vở|sổ|phong b|cuốn|thực đơn|bảng|biển|thư|hộ chiếu|cửa|khung|gương|tủ|đơn|giấy|phiếu|đề|vé|thẻ|tờ|hóa đơn|biên nhận|biên bản|hồ sơ|kịch bản|ảnh|bản đồ|bản|hợp|di chúc|khế ước|lịch|lá đơn|lệnh'),
('cuon',r'rèm|chiếu|cuộn|băng|khăn|dải|thảm|cờ|thước dây|màn chiếu|vách|dây'),('nap',r'hộp|nồi|lọ|ấm|thùng|két|chậu|bình|tô|bát|cặp sách|lon|hòm|máy tính tiền|chảo|đĩa|khay|trứng'),('bat',r'máy|màn hình|đèn|loa|điện thoại|robot|bộ phát|micro|mic|trạm|điều khiển|còi|động cơ|bàn phím|tay cầm|vệ tinh|lò|điều hòa|tai nghe|cổng|đài'),
('xoay',r'đồng hồ|đồng vàng|bóng|quả|vòng|xoay|hành tinh|phễu|hố đen|vịt|chìa|khóa|núm|con dấu|đĩa|sao|trăng|mặt trời|cúp|tượng|kem|dưa|sầu riêng|bánh'),('chay',r'xe|tàu|xe buýt|xe đẩy|hút bụi|rùa|ngựa|kỳ lân|rồng|chó|gà|ốc|phi thuyền|đĩa bay|quái vật|miệng'),('bop',r'.')]
FORCE={'DC05':'chay','DC21':'chay','CT014':'chay','CT030':'chay','DK63':'chay','CT046':'chay','CT194':'chay','DK40':'bay','DC14':'bay','DK39':'bop','DK74':'bay','DK30':'bay','DK13':'bay','CT073':'bay','DC34':'xoay','DC35':'xoay','DK06':'tach','CT146':'tach','DC36':'nap','DC07':'nap','DC46':'gap','DK17':'xoay','DK22':'bop','DK24':'bop','DK26':'keo','DC03':'gap','DC08':'bat','DK12':'cuon','CT133':'keo','DK01':'bop','CT036':'bop','CT217':'xoay','CT187':'bat','DK38':'bat','DC43':'bat','CT215':'tach','DK53':'bat','DK43':'nap','DC19':'nap','DK47':'chay','CT028':'chay','CT129':'chay','CT192':'chay','CT124':'chay','CT128':'chay','CT023':'chay','CT234':'gap','CT156':'gap','CT213':'gap','CT195':'tach','CT206':'chay','CT221':'bop','CT159':'bop','CT089':'bop','DK46':'xoay','DK75':'xoay','CT186':'chay'}
# soi lại từng món: tủ, bảng điện, gương không gập đôi; ghế băng không cuộn
for k,v in {'bat': 'CT071 DC04 DC37 DC22 CT241 CT087 CT106 DK65 DK71 DK72 DK68 CT218 CT134 CT152 DC38 CT047 DK08 CT088 CT040 DC03 DK45 DK12', 'bop': 'CT245 CT249 DK49 DK67 DK78 CT213 DK28 CT143 CT141 DK07 CT052 DC17 CT078 CT091 CT098 CT057 DK20 CT119 CT095 DK43', 'xoay': 'DC13 DK44 DK73', 'tach': 'DK32 DC11', 'chay': 'CT084'}.items():
    for i in v.split():FORCE[i]=k
def main(ids):
    A={a['id']:a for a in json.loads((ROOT/'data/assets.json').read_text())};out=ROOT/'rig/props';out.mkdir(parents=True,exist_ok=True);f=out/'props.json';db=json.loads(f.read_text()) if f.exists() else {}
    for n in ids or [i for i in A if i[:2] in('DC','DK','CT')]:
        p=CACHE/f'khoa/{n}.png';p=p if p.exists() else CACHE/f'props/{n}.png'
        if not p.exists():print('thiếu',n);continue
        im=cv2.imread(str(p),-1);a=im[...,3].astype(np.float32)/255;H,W=a.shape;big=W>2000
        e=max(2,int(W*.004));a[:e]=0;a[-e:]=0;a[:,:e]=0;a[:,-e:]=0
        cn,cl,cs,_=cv2.connectedComponentsWithStats((a>.3).astype(np.uint8),connectivity=8)
        if cn>1:bad=cs[:,4]<max(200,.004*cs[1:,4].max());bad[0]=False;a=np.where(bad[cl],0,a)
        ys,xs=np.where(a>.12)
        if len(ys)<400:print('trống',n);continue
        x0,x1,y0,y1=max(0,xs.min()-6),min(W,xs.max()+7),max(0,ys.min()-6),min(H,ys.max()+7);c=im[y0:y1,x0:x1,2::-1];al=a[y0:y1,x0:x1];h,w=al.shape;s=min(1,(900 if big else 620)/max(h,w));tw,th=max(8,int(w*s)),max(8,int(h*s))
        tex=np.dstack([cv2.resize(bleed(c,al),(tw,th),interpolation=cv2.INTER_AREA),(cv2.resize(al,(tw,th),interpolation=cv2.INTER_AREA)*255).astype(np.uint8)]);Image.fromarray(tex,'RGBA').save(out/f'{n}.webp',quality=86,method=4,exact=True)
        D=np.load(CACHE/f'props/{n}.npz')['depth'];D=cv2.resize(D,(W,H),interpolation=cv2.INTER_CUBIC)[y0:y1,x0:x1];fg=al>.6;D=(D-np.percentile(D[fg],2))/max(1e-3,np.percentile(D[fg],98)-np.percentile(D[fg],2));w_=cv2.erode(fg.astype(np.uint8),np.ones((5,5))).astype(np.float32);k=(0,0);sg=max(h,w)*.03
        D=np.where(w_>0,D,cv2.GaussianBlur((D*w_).astype(np.float32),k,sg)/np.maximum(cv2.GaussianBlur(w_,k,sg),1e-3));d=np.clip(cv2.resize(D.astype(np.float32),(32,32),interpolation=cv2.INTER_AREA),0,1)
        ten=A[n]['ten'];t=FORCE.get(n) or next(k for k,r in RULE if re.search(r,ten.lower()));sz=SZ.get(n,.34);col=al.sum(1);cy=(np.arange(h)*col).sum()/col.sum()/h;tall=h/w;gy=(.78 if tall>1.5 else .62 if tall>.8 else .55);row=np.where(al[int(gy*h)]>.4)[0];gx=float(row.mean()/w) if len(row) else .5
        db[n]=dict(ten=ten,anh=f'{n}.webp',kt=[tw,th],co=sz,mo=t,cam=[round(gx,3),round(gy,3)],tam=round(float(cy),3),day=round(float(.5 if sz<1.2 else .3),2),noi=base64.b64encode((d*255).astype(np.uint8).tobytes()).decode(),phu=round(float(fg.mean()),3))
    f.write_text(json.dumps(db,ensure_ascii=False,separators=(',',':')));print(len(db),'đạo cụ')
if __name__=='__main__':main(sys.argv[1:])
