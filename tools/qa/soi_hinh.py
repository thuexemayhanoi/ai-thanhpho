"""Nhận xét khi nhìn khung dựng thật của từng mã (Claude – AI – xem tấm liên ảnh ngày 31/12/2026, chưa phải người duyệt).
Mỗi điểm được chấm riêng từng mã; sửa số ở đây rồi chạy lại để cập nhật production/qa/soi-hinh.json."""
import json
from pathlib import Path
Q=Path(__file__).resolve().parents[2]/'production/qa';Q.mkdir(parents=True,exist_ok=True);R={}
def ghi(bang,cot):
    for d in bang.strip().splitlines():
        i,*v=d.split('|')[0].split();g=d.split('|')[1].strip() if '|' in d else '';R[i]={**{c:float(x) for c,x in zip(cot,v)},**({'ghi':g} if g else {})}
# vai diễn: hình, chuyển động, mặt, ánh sáng
ghi('''NV01 8.5 7.4 7.8 8.2 | tóc hơi vệt khi quay đầu quá 30°
NV02 8.3 7.8 8.1 8.2
NV03 8.6 7.8 8.2 8.4
NV04 8.5 8.0 7.2 8.2 | kính che mắt nên diễn bằng miệng và thân
NV05 8.5 7.8 7.9 8.4
NV06 8.5 6.0 8.2 8.4 | tay đan sẵn trong tranh gốc nên khóa tay, chỉ diễn thân, đầu, mặt và chân
NV07 8.1 7.0 7.4 8.0
NV08 8.2 6.1 7.2 8.0 | áo choàng dài, tay cầm đồng hồ cát chỉ nhúc nhích nhẹ
NV09 8.4 7.6 7.7 8.3
NV10 8.4 7.0 7.9 8.1
NV11 9.0 8.4 9.0 8.6
NV12 8.9 6.4 8.9 8.4 | khoanh tay cố định, không cầm đồ được
NV13 8.3 7.6 7.8 8.2
VT01 8.9 8.3 8.7 8.3
VT02 8.6 6.2 8.2 8.2 | hai tay giữ túi, không vung tay
VT03 8.6 6.2 8.0 8.2 | tay ôm sách, không vung tay
VT04 8.6 7.8 8.5 8.2
VT05 8.5 7.5 7.8 8.2
VT06 8.5 7.5 7.0 8.2
VT07 8.3 6.5 7.7 8.1 | tay cầm ấm và giỏ nên biên độ nhỏ
VT08 8.8 7.2 7.6 8.3
VT09 8.7 6.9 8.2 8.3
VT10 8.6 8.0 8.1 8.2
VT11 8.5 7.6 8.0 8.2
VT12 8.5 7.3 6.5 8.2 | mặt nạ kín, diễn bằng đầu và vai
VT13 8.6 8.0 8.6 8.2
VT14 8.5 7.7 8.2 8.2
VT15 8.4 6.5 7.3 8.1 | hai tay ôm rổ rau
VT16 8.4 7.3 7.9 8.1
VT17 8.6 7.6 6.5 8.2 | kính mũ kín, diễn bằng đầu và vai
VT18 8.6 7.7 8.1 8.2
VT19 8.5 7.3 7.7 8.2
VT20 8.5 7.7 7.9 8.2
VT21 8.7 7.9 8.4 8.2
VT22 8.7 7.4 7.9 8.4
VT23 8.6 7.8 8.2 8.2
VT24 8.5 7.8 8.1 8.2
VT25 8.5 6.7 7.1 8.2 | tay giữ kèn
VT26 8.3 6.9 7.8 8.1
VT27 8.3 6.1 7.0 8.1 | khoanh tay cố định, đeo kính đen
VT28 8.6 7.7 8.3 8.2''',['hinh','dong','mat','canh'])
# bối cảnh: hình, thị sai, ánh sáng – máy
ghi('''BM01 8.4 7.4 8.2 | nghiêng máy quá 16° thấy vệt kéo ở gấu rèm
BM02 8.6 7.7 8.4
BM03 8.5 7.4 8.3
BM04 8.7 7.3 8.5
BM05 8.4 7.3 8.2
BM06 8.6 7.5 8.4 | mép trái nhòe khi quay 16°
BM07 8.4 7.0 8.1
BM08 8.5 7.4 8.4
C01 8.6 7.3 8.5
NĐ01 8.7 7.4 8.5
NĐ02 8.6 7.6 8.5
NĐ03 8.8 7.5 8.6
NĐ04 8.6 7.3 8.4
NĐ05 8.6 7.2 8.4''',['hinh','dong','canh'])
# kỹ xảo, mẫu dựng: hình, chuyển động
ghi('''FX01 7.6 7.8
FX02 8.3 8.0
FX03 8.0 7.6
FX04 8.4 7.9
FX05 7.6 7.7
FX06 7.8 7.8
FX07 7.8 7.8
FX08 8.1 7.9
FX09 7.8 7.7
FX10 7.6 7.4
FX11 8.4 7.6
FX12 8.3 7.8
FX13 8.0 7.5
FX14 7.9 7.7
FX15 8.1 7.9
FX16 7.9 7.8
FX17 7.3 7.4
FX18 8.3 7.8
FX19 7.9 7.7
FX20 8.6 8.3
FX21 8.4 8.0
FX22 8.0 7.8
FX23 7.4 7.4
FX24 8.4 8.0
FX25 8.3 8.0
FX26 8.2 8.0
FX27 8.4 7.9
FX28 7.9 7.8
FX29 7.8 7.6
FX30 7.8 7.6
FX31 8.0 7.9
FX32 7.9 7.6
FX33 8.2 7.9
FX34 8.2 7.9
FX35 7.7 7.7
FX36 7.8 7.8
FX37 7.9 7.7
FX38 8.5 7.8
FX39 8.3 7.9
FX40 8.6 7.7
FX41 7.8 7.7
FX42 7.8 7.7
FX43 8.1 7.6
FX44 8.1 7.4
FX45 7.0 7.2
FX46 8.0 7.7
FX47 7.7 7.7
FX48 8.0 7.9
KD01 8.4 7.6
KD02 8.4 7.9
KD03 8.2 7.4
KD04 8.3 7.6
KD05 8.4 7.6
KD06 8.5 7.3
KD07 8.4 7.7
KD08 8.3 7.2
KD09 8.2 7.5
KD10 8.0 7.4
KD11 8.4 7.6
KD12 8.2 7.5''',['hinh','dong'])
# động tác: nhìn ba mốc 22%, 50%, 80% trên Gemini và một mốc trên Mít
D='''CD01 7.4 CD02 7.6 CD03 7.6 CD04 7.8 CD05 7.3 CD06 7.4 CD07 7.6 CD08 7.7 CD09 7.3 CD10 7.2 CD11 7.4 CD12 7.0 CD13 7.7 CD14 7.2 CD15 7.1 CD16 7.4 CD17 7.4 CD18 7.0 CD19 7.4 CD20 7.4 CD21 7.4 CD22 7.2 CD23 7.6 CD24 7.2 CD25 6.6 CD26 7.5 CD27 7.0 CD28 7.8 CD29 7.0 CD30 7.4 CD31 7.6 CD32 7.4 CD33 7.6 CD34 7.4 CD35 7.2 CD36 7.6 CD37 7.7 CD38 7.2 CD39 7.0 CD40 7.2 CD41 7.4 CD42 7.6 CD43 7.2 CD44 7.6 CD45 7.0 CD46 8.0 CD47 7.6 CD48 7.4 CD49 7.7 CD50 7.5 CD51 7.4 CD52 7.2 CD53 7.6 CD54 7.2 CD55 7.2 CD56 7.2 CD57 7.3 CD58 7.7 CD59 7.2 CD60 6.8 CD61 7.4 CD62 7.6 CD63 7.4 CD64 7.4 CD65 7.2 CD66 7.3 CD67 7.8 CD68 7.6 CD69 7.7 CD70 7.5 CD71 7.6 CD72 7.0'''.split()
for i,v in zip(D[::2],D[1::2]):R[i]=dict(dong=float(v))
for i in('NV06','NV12','VT02','VT03','VT27'):R[i]['hold']=['tay khóa theo dáng tranh gốc, chưa vung tay hay cầm đồ được']
from pathlib import Path as _P
ROOT_=_P(__file__).resolve().parents[2]
for f in sorted((ROOT_/'rig').glob('*/rig.json')):                       # giới hạn tay do tools/rig/bien_tay.mjs đo
    r=json.loads(f.read_text());b=r.get('bien')
    if not b or r['id'] not in R or R[r['id']].get('hold'):continue
    if max(b.values())<=32:R[r['id']]['hold']=[f"hai tay chỉ cử động an toàn trong {b['R']}° và {b['L']}° quanh dáng tranh gốc"]
    elif min(b.values())<=32:R[r['id']]['ghi']=(R[r['id']].get('ghi','')+f"; tay {'phải' if b['R']<b['L'] else 'trái'} chỉ cử động trong {min(b.values())}°").strip('; ')
R['CD25']['ghi']='vặn núm: cử động nhỏ, cần cảnh cận';R['CD60']['ghi']='gục ngủ còn nông';R['CD45']['ghi']='ngã ngồi đọc được, chưa có pha chống tay'
B='BC01 8.0 BC02 8.8 BC03 8.0 BC04 8.4 BC05 8.1 BC06 8.6 BC07 8.3 BC08 7.9 BC09 7.9 BC10 8.0 BC11 8.9 BC12 8.8 BC13 8.0 BC14 8.4 BC15 8.2 BC16 7.9'.split()
for i,v in zip(B[::2],B[1::2]):R[i]=dict(mat=float(v))
# đạo cụ: điểm hình từng mã, điểm biến đổi từng mã
H='''9.0 CT002 CT028 CT129 CT131 CT146 CT186 CT194 CT217 DC05 DC36 DC42 DK06 DK17 DK38 DK46 DK47 DK79 CT015 CT057 CT093 CT094 CT135 CT192 CT180 DC34 CT145 CT124 CT128 DK22
8.8 CT009 CT016 CT023 CT025 CT049 CT052 CT062 CT067 CT077 CT080 CT084 CT089 CT096 CT121 CT122 CT139 CT141 CT147 CT173 CT187 CT189 CT197 CT206 CT215 CT219 CT221 CT242 CT243 CT245 CT249 DC02 DC03 DC06 DC07 DC08 DC16 DC18 DC19 DC24 DC30 DC33 DC41 DC45 DK03 DK04 DK05 DK10 DK15 DK24 DK35 DK41 DK43 DK48 DK53 DK55 DK56 DK59 DK63 DK67 DK76 DK80 DC29 DK13 DK30
8.6 CT005 CT006 CT007 CT010 CT013 CT014 CT030 CT031 CT033 CT036 CT039 CT040 CT046 CT050 CT060 CT064 CT069 CT071 CT073 CT076 CT079 CT081 CT083 CT086 CT087 CT098 CT103 CT104 CT108 CT111 CT114 CT115 CT117 CT119 CT125 CT136 CT138 CT157 CT159 CT161 CT165 CT170 CT171 CT172 CT175 CT182 CT184 CT185 CT195 CT205 CT209 CT213 CT214 CT216 CT218 CT223 CT226 CT228 CT231 CT234 CT235 CT241 CT246 DC01 DC04 DC09 DC10 DC15 DC17 DC20 DC21 DC22 DC23 DC26 DC27 DC28 DC31 DC35 DC37 DC38 DC39 DC43 DC46 DK01 DK02 DK07 DK09 DK11 DK12 DK14 DK16 DK19 DK20 DK21 DK23 DK25 DK27 DK28 DK29 DK31 DK32 DK34 DK36 DK40 DK42 DK44 DK45 DK49 DK51 DK52 DK54 DK57 DK58 DK60 DK61 DK64 DK65 DK66 DK68 DK71 DK72 DK73 DK74
8.3 CT042 CT044 CT047 CT056 CT090 CT091 CT095 CT097 CT102 CT106 CT113 CT118 CT137 CT142 CT143 CT148 CT169 CT181 CT188 CT190 CT210 DC11 DC14 DC25 DC32 DC40 DK18 DK33 DK37 DK39 DK50 DK62 DK69 DK70 DK77 DK78 BS04 BS09 BS13 BS16 BS20 BS25 BS22
7.9 CT072 CT075 CT078 CT082 CT133 CT134 CT152 CT230 CT202 DC12 DC13 DK08 DK26 DK75 BS01 BS07 BS08 BS10 BS12 BS14 BS19 BS24 BS26 BS28 BS30 BS33 BS05 BS03
7.5 CT035 CT085 CT088 CT156 BS02 BS06 BS11 BS15 BS18 BS23 BS27 BS29 BS31 BS32 BS35
7.1 CT012 CT174 BS34'''
import sys
db=json.loads((Q.parents[1]/'rig/props/props.json').read_text())
KM={'tach':7.8,'gap':7.2,'keo':8.0,'nap':7.6,'cuon':7.0,'bat':7.0,'xoay':7.6,'chay':7.4,'bay':7.8,'bop':6.6}      # đã xem cả 304 món ở trạng thái biến đổi
RD={'DK06':8.4,'CT146':8.2,'DK02':8.2,'DC36':8.2,'DC19':8.2,'DK26':8.4,'BS18':8.3,'CT117':8.3,'CT093':8.2,'CT103':8.0,'DK59':8.2,'BS26':7.8,'DK15':7.8,'CT015':8.0,'CT135':8.2,'DK05':8.2,'DC24':7.9,'CT209':8.2,'DC08':7.8,'DK38':7.9,'DC43':7.8,'BS16':7.8,'DC46':6.8,'CT174':6.8,'DK40':8.2,'DC14':8.0,'DK74':8.2,'CT073':8.0,'DK13':8.2}
for d in H.splitlines():
    v,*ids=d.split()
    for i in ids:
        if i in db:R[i]=dict(hinh=float(v),dong=RD.get(i,KM[db[i]['mo']]))
for i,g in {'CT012':'tia laser còn kéo theo quầng xanh sẫm','CT174':'bóng đen bị cắt ngang dưới ống quần','BS34':'mèo nặn khối, kiểu đồ chơi, chưa có lông như vật vẽ','CT088':'chòm sao có quầng tối'}.items():R[i]['ghi']=g
thieu=[i for i in db if i not in R];print(len(R),'mã đã soi; chưa soi:',thieu)
(Q/'soi-hinh.json').write_text(json.dumps(dict(sorted(R.items())),ensure_ascii=False,indent=0))
