"""Master Matrix bản cập nhật: python tools/matrix.py → production/MASTER-MATRIX.xlsx và production/master-matrix.json. Không đụng vào Excel gốc."""
import json,sys
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
from openpyxl.utils import get_column_letter as L
from openpyxl.formatting.rule import CellIsRule,FormulaRule
R=Path(__file__).resolve().parents[1];J=lambda p:json.loads((R/p).read_text())
A=J('data/assets.json')+J('data/bo-sung.json');Q=J('production/qa/diem.json');E=J('data/episodes.json');T=J('data/tiles.json');VG=J('data/vai-giong.json');KB=J('kich-ban/muc-luc.json')
THIEU={'AI155':('Thầy giáo (2 người)','VT14, VT18 đổi màu áo'),'AI157':('Thầy giáo','VT14 đổi màu áo'),'AI163':('Thầy hiệu trưởng','VT18 Người dẫn chương trình'),'AI164':('Thầy giáo','VT14 đổi màu áo'),'AI172':('Thầy hiệu trưởng','VT18 Người dẫn chương trình'),'AI064':('Thần thời gian','NV08 Dạ Hồn đổi sắc vàng'),'AI200':('Hai thủ môn','VT24 nhân đôi, đổi màu áo'),'AI040':('Bác giao hàng; cá voi, chim chỉ nghe tiếng','VT27 Tài xế'),'AI063':('Người giao hàng','VT27 Tài xế'),'AI008':('Thợ ảnh','VT14 cầm DK45 Máy ảnh'),'AI214':('Bác thợ xây','VT28 Thợ sửa máy'),'AI045':('Cụ ông','NV12 Ông Tú đổi màu áo'),'AI047':('Cụ ông vô địch','NV12 Ông Tú đổi màu áo'),'AI071':('Cụ bà','VT02 Bà ngoại đổi màu áo'),'AI072':('Bà cụ','VT07 Bà bán nước'),'AI196':('Bà cụ','VT07 Bà bán nước')}
DU={'AI148':'Ma dựng bằng vai có sẵn phủ sắc trong suốt + FX23 Bóng ma ký ức','AI177':'Ma dựng bằng vai có sẵn phủ sắc trong suốt + FX23 Bóng ma ký ức','AI113':'Đã thêm BS34 Mèo mướp','AI139':'Đã thêm BS35 Chó con vàng, nhân bản thành đàn'}
KHOA={i for i,q in Q['ma'].items() if any('tay' in l for l in q['loi'])}
def duong(i):
    p=i[:2]
    if p in('NV','VT'):return f'art/cast/{i}.webp',f'rig/{i}/'
    if p in('BM','C0','NĐ'):return f'art/sets/{i}.webp',f'rig/sets/{i}/'
    if p=='BS':return f'art/bo-sung/{i}.webp',f'rig/props/{i}.webp'
    if p in('DC','DK','CT'):return (T[i]['file'] if i in T else f'art/props/{i}.webp'),f'rig/props/{i}.webp'
    if p=='CD':return 'studio/motion.js','studio/actor.js'
    if p=='BC':return 'studio/face.js','studio/actor.js'
    if p in('FX','KD'):return 'studio/effects.js','studio/kyxao.js'
    if p=='AT':return f'audio/{i}.wav','studio/director.js'
    return f'voices/{i}.wav',f'data/mouth/{i}.json'
F='Arial';H=PatternFill('solid',fgColor='17324D');Z=PatternFill('solid',fgColor='F4F7FA');W=Font(name=F,size=10,bold=True,color='FFFFFF');N=Font(name=F,size=10);B=Font(name=F,size=10,bold=True);bd=Border(bottom=Side(style='hair',color='B8C4D0'));mid=Alignment(vertical='center',wrap_text=True);ce=Alignment(horizontal='center',vertical='center',wrap_text=True)
wb=Workbook()
def dau(ws,r,cot,rong):
    for k,(c,w) in enumerate(zip(cot,rong),1):x=ws.cell(r,k,c);x.font=W;x.fill=H;x.alignment=ce;ws.column_dimensions[L(k)].width=w
    ws.row_dimensions[r].height=34
def tieu(ws,t,p):ws['A1']=t;ws['A1'].font=Font(name=F,size=15,bold=True,color='17324D');ws['A2']=p;ws['A2'].font=Font(name=F,size=10,italic=True,color='55657A');ws.sheet_view.showGridLines=False
S=wb.active;S.title='Tổng quan';K=wb.create_sheet('Kho tài sản');P=wb.create_sheet('250 tập');M=wb.create_sheet('Còn thiếu');C=wb.create_sheet('12 cảnh thử');G=wb.create_sheet('Vai và giọng')
# kho
tieu(K,'KHO TÀI SẢN','Điểm là trung bình có trọng số của các tiêu chí áp dụng (trọng số ở hàng 4). Ô trống là tiêu chí không áp dụng cho loại tài sản đó.')
cot=['Mã','Tên','Nhóm','Bản gốc','Bản dựng được','Số tập','Dùng ở tập','Tạo hình','Chuyển động','Biểu cảm, khẩu hình','Bối cảnh, sáng, máy','Âm thanh','Dùng lại, hiệu năng','Điểm QA','Trạng thái','Lỗi nặng','Ghi chú']
K['G4']='Trọng số';K['G4'].font=B;K['G4'].alignment=Alignment(horizontal='right')
for k,v in zip('HIJKLM',[25,25,15,15,10,10]):K[k+'4']=v;K[k+'4'].font=Font(name=F,size=10,bold=True,color='0000FF');K[k+'4'].alignment=ce
K['N4']=6.5;K['N4'].font=Font(name=F,size=10,bold=True,color='0000FF');K['N4'].alignment=ce;K['O4']='← ngưỡng đạt';K['O4'].font=N
dau(K,5,cot,[9,30,22,26,26,8,44,9,10,11,11,9,11,9,13,26,46]);row=6;out=[]
for a in A:
    q=Q['ma'][a['id']];k=q.get('tieu_chi',{});g,d=duong(a['id']);tap=a['taps'];ds=', '.join(f'AI{t:03d}' for t in tap) if len(tap)<=24 else f'{len(tap)} tập, xem trang 250 tập'
    v=[a['id'],a['ten'],a['nhom'],g,d,len(tap),ds]+[k.get(t) for t in('hinh','dong','mat','canh','am','dung')]
    for c,x in enumerate(v,1):K.cell(row,c,x)
    K.cell(row,14,f'=IF(COUNT(H{row}:M{row})=0,"",ROUND(SUMPRODUCT(H{row}:M{row},$H$4:$M$4)/SUMPRODUCT(ISNUMBER(H{row}:M{row})*$H$4:$M$4),2))');K.cell(row,15,f'=IF(P{row}<>"","HOLD",IF(N{row}="","THIẾU ĐO",IF(N{row}>=$N$4,"PASS","DƯỚI CHUẨN")))');K.cell(row,16,'; '.join(q['loi']) or None);K.cell(row,17,q.get('ghi_chu') or None)
    for c in range(1,18):x=K.cell(row,c);x.font=B if c in(1,14) else N;x.border=bd;x.alignment=ce if c in(1,6,8,9,10,11,12,13,14,15) else mid;x.number_format='0.0' if 8<=c<=13 else '0.00' if c==14 else 'General'
    out.append(dict(ma=a['id'],ten=a['ten'],nhom=a['nhom'],goc=g,dung=d,tap=[f'AI{t:03d}' for t in tap],diem=q['diem'],trang_thai=q['trang_thai'],tieu_chi=k,loi=q['loi'],ghi_chu=q.get('ghi_chu','')));row+=1
cuoi=row-1;K.freeze_panes='C6';K.auto_filter.ref=f'A5:Q{cuoi}';gr,rd,am=[PatternFill('solid',bgColor=c) for c in('D8F0DC','F8D3D0','FCE9C2')]
def mau(ws,vung):
    for t,f in(('PASS',gr),('HOLD',rd),('DƯỚI CHUẨN',rd),('THIẾU ĐO',am),('ĐỦ',gr),('DÙNG TẠM',am),('GIỚI HẠN TAY',am)):ws.conditional_formatting.add(vung,CellIsRule(operator='equal',formula=[f'"{t}"'],fill=f))
mau(K,f'O6:O{cuoi}')
# 250 tập
tieu(P,'250 TẬP: PHIM TRƯỜNG ĐÃ ĐỦ CHƯA','“ĐỦ”: mọi thứ tập này cần đã có và đạt QA. “GIỚI HẠN TAY”: đủ tài sản nhưng có vai chưa vung tay, cầm đồ được. Chưa tập nào được dựng thành video.')
dau(P,4,['Tập','Tiêu đề','Vai chính theo Excel','Bối cảnh','Số mã dùng','Đạo cụ riêng của tập','Vai còn thiếu tạo hình riêng','Cách dựng tạm','Phim trường','Lời thoại, phân cảnh'],[9,52,34,20,9,44,30,34,13,24]);ten={a['id']:a['ten'] for a in A};dg={}
for a in A:
    if len(a['taps'])<=3 and a['id'][:2] in('DC','DK','CT','BS'):
        for t in a['taps']:dg.setdefault(t,[]).append(a['id'])
use={}
for a in A:
    for t in a['taps']:use.setdefault(t,[]).append(a['id'])
EP=[]
for k,e in enumerate(E):
    r=5+k;t=int(e['id'][2:]);th=THIEU.get(e['id']);hold=[i for i in use.get(t,[]) if Q['ma'][i]['trang_thai']!='PASS'];tay=[i for i in hold if i in KHOA];tt='THIẾU ĐO' if len(hold)>len(tay) else 'DÙNG TẠM' if th else 'GIỚI HẠN TAY' if tay else 'ĐỦ';v=[e['id'],e['ten'],', '.join(e['vai']),', '.join(e['canh']),len(use.get(t,[])),', '.join(f'{i} {ten[i]}' for i in dg.get(t,[])),th[0] if th else None,'; '.join(x for x in [th[1] if th else DU.get(e['id']),('Tay khóa: '+', '.join(ten[i] for i in tay)) if tay else None] if x) or None,tt,'Có kịch bản mẫu 8 cảnh' if e['id'] in('AI001','AI026','AI225') else 'Mới có đề cương']
    for c,x in enumerate(v,1):y=P.cell(r,c,x);y.font=B if c==1 else N;y.border=bd;y.alignment=ce if c in(1,5,9) else mid
    EP.append(dict(tap=e['id'],ten=e['ten'],ma=use.get(t,[]),thieu=th[0] if th else None,dung_tam=th[1] if th else None,phim_truong=tt))
P.freeze_panes='C5';P.auto_filter.ref='A4:J254';mau(P,'I5:I254')
# còn thiếu
tieu(M,'CÒN THIẾU VÀ CÁCH XỬ LÝ','Chỉ ghi thứ kịch bản thật sự cần. Vai người cần tranh gốc mới nên không nặn khối thay thế.')
dau(M,4,['Thứ cần','Tập','Trạng thái','Cách xử lý hiện tại','Việc cần làm'],[30,34,16,46,54])
ds=[('Thầy hiệu trưởng, thầy giáo','AI155, AI157, AI163, AI164, AI172','THIẾU TẠO HÌNH','Dùng tạm VT18, VT14 đổi màu áo','Vẽ một tranh gốc thầy giáo trung niên, đứng thẳng, hai tay buông'),('Thần thời gian','AI064','THIẾU TẠO HÌNH','Dùng tạm NV08 Dạ Hồn đổi sắc vàng','Vẽ một tranh gốc'),('Thủ môn','AI200','DÙNG TẠM','VT24 Vận động viên nhân đôi, đổi màu','Chỉ cần tranh riêng nếu muốn có găng tay'),('Người giao hàng','AI040, AI063','DÙNG TẠM','VT27 Tài xế','Không bắt buộc'),('Thợ ảnh, thợ xây','AI008, AI214','DÙNG TẠM','VT14 cầm DK45; VT28','Không bắt buộc'),('Cụ ông, cụ bà ngoài gia đình','AI045, AI047, AI071, AI072, AI196','DÙNG TẠM','NV12, VT02, VT07 đổi màu áo','Không bắt buộc'),('Tranh gốc tay buông cho Hắc Ước, Ông Tú, Bà ngoại, Cô giáo, Tài xế','Các tập có hành động tay','HOLD','Tay khóa theo dáng tranh; vẫn diễn đầu, mặt, thân, chân','Muốn cầm nắm hoặc đánh đấm thì cần tranh gốc thứ hai dáng tay buông'),('Mặt sau thật của nhân vật','Các tập quay lưng cận cảnh','GIỚI HẠN','Lưng dựng bằng màu và khối của mặt trước','Muốn quay lưng cận cảnh thì cần tranh lưng'),('Lời thoại và phân cảnh 247 tập','AI002–AI250 trừ AI026, AI225','CHƯA VIẾT','Máy dựng đọc kịch bản JSON; 12 cảnh thử là mẫu','Viết kịch bản từng tập trước khi sản xuất'),('Nghe duyệt 64 tiếng động và 44 giọng','Tất cả','CHỜ NGƯỜI NGHE','Máy đã đo độ lớn, vỡ tiếng, khớp khẩu hình','Tổng Thống nghe thử trong phòng duyệt')]
for k,v in enumerate(ds):
    for c,x in enumerate(v,1):y=M.cell(5+k,c,x);y.font=B if c==1 else N;y.border=bd;y.alignment=mid
# cảnh thử
tieu(C,'12 CẢNH THỬ CHẠY TRỰC TIẾP BẰNG WEBGL','Mở truong-quay.html, thẻ “Cảnh thử”. Không xuất video.')
dau(C,4,['Mã','Cảnh','Giây','Điểm máy đo','Điểm soi hình','Điểm','Trạng thái','Khớp miệng với giọng','Lỗi','Nhận xét'],[8,38,8,11,11,9,13,13,20,70])
for k,(i,r) in enumerate(Q['canh_thu'].items()):
    n=5+k;v=[i,r['ten'],r.get('giay'),r.get('may'),r.get('soi'),f'=ROUND(D{n}*0.4+E{n}*0.6,2)',f"=IF(I{n}<>\"\",\"HOLD\",IF(F{n}>='Kho tài sản'!$N$4,\"PASS\",\"DƯỚI CHUẨN\"))",r.get('khop_mieng'),'; '.join(r['loi']) or None,r.get('ghi_chu')]
    for c,x in enumerate(v,1):y=C.cell(n,c,x);y.font=B if c in(1,6) else N;y.border=bd;y.alignment=mid if c in(2,9,10) else ce;y.number_format='0.00' if c in(4,5,6,8) else 'General'
mau(C,'G5:G16')
# vai giọng
tieu(G,'MỖI VAI MỘT GIỌNG CỐ ĐỊNH','VieNeu-TTS v3 Turbo chạy trên máy, không gọi API. 24 giọng gốc giữ nguyên, thêm 20 giọng cho vai phụ.')
dau(G,4,['Vai','Tên','Mã giọng','Giọng nền','Tốc độ','Cao độ','Câu mẫu','Khớp miệng'],[9,26,10,18,9,9,60,12]);X={**J('studio/voices.json'),**VG['them']}
for k,(v,g) in enumerate(VG['vai'].items()):
    x=X[g];km=Q['ma'][v].get('do',{}).get('khop_mieng')
    for c,y in enumerate([v,ten[v],g,x.get('preset'),x.get('rate'),x.get('pitch'),x.get('line'),km[0] if km else None],1):z=G.cell(5+k,c,y);z.font=B if c==1 else N;z.border=bd;z.alignment=mid if c in(2,7) else ce;z.number_format='0.00' if c in(5,6,8) else 'General'
# tổng quan
tieu(S,'HAI THÀNH PHỐ AI: MASTER MATRIX PHIM TRƯỜNG','Cập nhật 31/12/2026. Bản này tách riêng, không thay Excel gốc 250 tập. Mọi con số tính từ các trang sau.')
rg=lambda c:f"'Kho tài sản'!${c}$6:${c}${cuoi}";S['A4']='Nhóm';dau(S,4,['Nhóm','Số mã','PASS','HOLD hoặc dưới chuẩn','Điểm trung bình','Điểm thấp nhất'],[46,11,11,16,14,14]);nh=[]
for a in A:
    if a['nhom'] not in nh:nh.append(a['nhom'])
for k,n in enumerate(nh):
    r=5+k;S.cell(r,1,n);S.cell(r,2,f'=COUNTIF({rg("C")},A{r})');S.cell(r,3,f'=COUNTIFS({rg("C")},A{r},{rg("O")},"PASS")');S.cell(r,4,f'=B{r}-C{r}');S.cell(r,5,f'=ROUND(AVERAGEIF({rg("C")},A{r},{rg("N")}),2)');S.cell(r,6,f'=_xlfn.MINIFS({rg("N")},{rg("C")},A{r})')
t=5+len(nh);S.cell(t,1,'Cộng');[S.cell(t,c,f'=SUM({L(c)}5:{L(c)}{t-1})') for c in(2,3,4)];S.cell(t,5,f'=ROUND(AVERAGE({rg("N")}),2)');S.cell(t,6,f'=MIN({rg("N")})')
for r in range(5,t+1):
    for c in range(1,7):x=S.cell(r,c);x.font=B if r==t else N;x.border=bd;x.alignment=mid if c==1 else ce;x.number_format='0.00' if c>4 else '0'
    if r==t:
        for c in range(1,7):S.cell(r,c).fill=Z
r=t+2
for a,b in(('250 tập: đủ phim trường',"=COUNTIF('250 tập'!$I$5:$I$254,\"ĐỦ\")"),('250 tập: đủ tài sản, có vai chưa cử động tay',"=COUNTIF('250 tập'!$I$5:$I$254,\"GIỚI HẠN TAY\")"),('250 tập: phải dùng vai tạm',"=COUNTIF('250 tập'!$I$5:$I$254,\"DÙNG TẠM\")"),('12 cảnh thử đạt',"=COUNTIF('12 cảnh thử'!$G$5:$G$16,\"PASS\")"),('Giọng cố định cho vai',"=COUNTA('Vai và giọng'!$C$5:$C$45)"),('Video đã sản xuất',0)):
    S.cell(r,1,a).font=N;x=S.cell(r,2,b);x.font=B;x.alignment=ce;r+=1
r+=1;S.cell(r,1,'Cách chấm').font=B
for g in('Máy dựng từng mã bằng WebGL trên CPU rồi đo: khớp tranh gốc, độ giật khớp, trượt chân, nét mặt đổi bao nhiêu, bóng đổ, ngày đêm, độ vỡ tiếng, khớp miệng với giọng.','Số đo chỉ chứng minh không có lỗi kỹ thuật nên máy cho tối đa 8,5.','Claude (AI) nhìn khung dựng thật và chấm riêng từng mã; điểm tiêu chí là trung bình của máy và mắt. Chưa có người thật duyệt.','Âm thanh và giọng chỉ có số đo của máy, chưa ai nghe duyệt.','Lỗi nặng (lệch tranh gốc, xuyên sàn, giật mạnh, hình trống, vỡ tiếng) bị HOLD dù điểm trung bình đạt.'):
    r+=1;S.cell(r,1,g).font=N;S.merge_cells(start_row=r,start_column=1,end_row=r,end_column=6);S.cell(r,1).alignment=mid;S.row_dimensions[r].height=44
for ws in wb:ws.sheet_properties.tabColor={'Tổng quan':'17324D','Còn thiếu':'C0504D'}.get(ws.title,'6FA8A0');ws.page_setup.orientation='landscape';ws.page_setup.fitToWidth=1;ws.page_setup.fitToHeight=0;ws.sheet_properties.pageSetUpPr.fitToPage=True
wb.save(R/'production/MASTER-MATRIX.xlsx');(R/'production/master-matrix.json').write_text(json.dumps(dict(cap_nhat='2026-12-31',tai_san=out,tap=EP,canh_thu=Q['canh_thu']),ensure_ascii=False,indent=0));print(len(out),'mã',len(EP),'tập',{x['phim_truong'] for x in EP})
