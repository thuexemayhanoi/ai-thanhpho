# Hai thành phố AI

Bình Minh và Nửa Đêm cùng muốn sở hữu một cây cầu. Cầu Đồng Bộ chỉ muốn có người ghé chơi một ván cờ.

![Hai bờ sông và Cầu Đồng Bộ](art/masters/Cau-Dong-Bo.webp)

## Tạo hình

| Claude | ChatGPT | Muse | Grok | Gemini |
|---|---|---|---|---|
| ![Claude](art/cast/NV01.webp) | ![ChatGPT](art/cast/NV02.webp) | ![Muse](art/cast/NV03.webp) | ![Grok](art/cast/NV04.webp) | ![Gemini](art/cast/NV05.webp) |

| Hắc Ước | Quỷ Bút | Dạ Hồn | Hỏa Nanh | Lão Nuốt Vàng |
|---|---|---|---|---|
| ![Hắc Ước](art/cast/NV06.webp) | ![Quỷ Bút](art/cast/NV07.webp) | ![Dạ Hồn](art/cast/NV08.webp) | ![Hỏa Nanh](art/cast/NV09.webp) | ![Lão Nuốt Vàng](art/cast/NV10.webp) |

| Mít từ năm 2045 | Ông Tú | Mít lúc bé | Bà ngoại |
|---|---|---|---|
| ![Mít](art/cast/NV11.webp) | ![Ông Tú](art/cast/NV12.webp) | ![Mít nhỏ](art/cast/VT01.webp) | ![Bà ngoại](art/cast/VT02.webp) |

[Excel 250 tập](Hai-Thanh-Pho-AI-250.xlsx) · [Ảnh gốc Bình Minh](art/masters/Binh-Minh.webp) · [Ảnh gốc Nửa Đêm](art/masters/Nua-Dem.webp)

Các ảnh toàn thân dùng để đối chiếu tạo hình và lập bảng phân cảnh. Chuyển động và thoại nghiệm thu riêng. Ba tập có phân cảnh là AI001, AI026 và AI225.


## Ba cảnh mẫu

Đây là ba ảnh phân cảnh để kiểm tra nhân vật và bối cảnh khi đứng chung khung hình.

| [AI001 · Lời thề chia đôi](art/scenes/AI001.webp) | [AI026 · Xe xuyên thời gian](art/scenes/AI026.webp) | [AI225 · Ván cờ trên cầu](art/scenes/AI225.webp) |
|---|---|---|
| ![Mít và chiếc bánh](art/scenes/AI001.webp) | ![Ông Tú và khủng long](art/scenes/AI026.webp) | ![Muse, Gemini và Cầu Đồng Bộ](art/scenes/AI225.webp) |

## Phim trường chuyển động

[truong-quay.html](truong-quay.html) cho 41 nhân vật diễn trực tiếp bằng WebGL: đi, chạy, đấm, bay, nói khớp miệng, đổi nét mặt. Có thẻ riêng để thử từng bối cảnh, đạo cụ, kỹ xảo, âm thanh, giọng và 12 cảnh thử. Trang cần chạy qua máy chủ cục bộ:

```sh
python -m http.server 8765 --bind 127.0.0.1
# rồi mở http://127.0.0.1:8765/truong-quay.html
```

Nhân vật dựng từ chính ảnh gốc đã duyệt: phóng nét ×4, tách nền, đo độ sâu, chia lớp, gắn khung 30 xương. Chạy hoàn toàn trên CPU, không gọi API trả phí. Chưa sản xuất video nào.

| Việc | Lệnh |
|---|---|
| Nạp và chạy trọn một cảnh | `node tools/chay.mjs kich-ban/T10.json` |
| Đo lại tài sản | `node tools/qa/do.mjs vai` (hoặc `canh`, `dao-cu`, `ky-xao`, `kich-ban`) |
| Chấm điểm | `python3 tools/qa/cham.py` |
| Dựng lại bảng Master Matrix | `python3 tools/matrix.py` |
| Dựng lại nhân vật, bối cảnh, đạo cụ | `tools/rig/` (cần mô hình mở Real-ESRGAN, ISNet, Depth Anything V2) |

[Master Matrix](production/MASTER-MATRIX.xlsx) ghi đường dẫn, tập sử dụng, điểm QA và trạng thái của 595 mã, tình trạng 250 tập và phần còn thiếu. Điểm là trung bình của máy đo và Claude soi hình; âm thanh, giọng nói chưa có người nghe duyệt.

## Phòng duyệt ảnh tĩnh

Bảng dưới đây mô tả bộ ảnh gốc trước khi gắn khung xương.

Tải bản [ZIP của main](https://github.com/thuexemayhanoi/ai-thanhpho/archive/refs/heads/main.zip), giải nén và mở [index.html](index.html). Chọn tập, nhóm hoặc tìm theo mã. Nhấn thẻ để xem ảnh lớn, phát tiếng hoặc thử thông số chuyển động. Để tải riêng ảnh từ bảng ghép, có thể chạy `python -m http.server 8765 --bind 127.0.0.1` từ thư mục dự án, rồi mở [phòng duyệt trên máy](http://127.0.0.1:8765). Lệnh `python tools/offline.py Phong-Duyet-AI.html` đóng gói một tệp tự chứa.

| Nhóm | Mã | Phạm vi đã kiểm tra |
|---|---:|---|
| Nhân vật | 41 | 13 vai gốc và 28 vai phụ. Ảnh tham chiếu có nền, chưa tách lớp và gắn khớp. |
| Bối cảnh | 14 | Phông ngang 2D. C01 là mặt cầu, NV13 là tạo hình cầu có biểu cảm. |
| Đạo cụ | 272 | 49 ảnh riêng và 223 ô trong chín bảng. Dùng cho phân cảnh, cần tách nền hoặc dựng chi tiết khi tương tác. |
| Biểu cảm | 16 | Mỗi mã có một ảnh ChatGPT và 13 thông số điều khiển khuôn mặt. |
| Động tác | 72 | 66 đường chuyển động cho người và sáu cho cầu. Khung xương thử có hai kích thước. Cần chỉnh điểm tiếp xúc khi áp vào nhân vật. |
| Kỹ xảo và mẫu dựng | 60 | 48 hiệu ứng Canvas và 12 bố cục. KD06, KD08, KD09 là mẫu tĩnh thay nội dung. |
| Âm thanh | 64 | WAV đơn kênh 24 kHz, 16 bit. 24 âm từ Sound, 40 âm tổng hợp bằng mã. |
| Giọng | 24 | Câu mẫu từ các giọng dựng sẵn của VieNeu-TTS v3 Turbo. [Thông tin mô hình](voices/credits.txt), [cấu hình](studio/voices.json) và [lượt tạo mẫu](https://github.com/thuexemayhanoi/ai-thanhpho/actions/runs/52924471150). |

## Phạm vi kiểm tra

[Danh mục 563 mã](production/assets.csv) ghi tệp, vùng ảnh, phụ thuộc, tập, cảnh, kích thước và SHA-256. [Bảng 250 tập](production/episodes.csv) ghi các mã đã liên kết theo kế hoạch. [Tiến độ](production/checkpoint.json) liệt kê phần cần làm tiếp. [24 cảnh](data/scenes.json) thuộc ba tập thử. 247 tập còn lại có đề cương. Ba ảnh minh họa và bản xem trước không tính thêm vào số mã.

Điểm tham khảo ở cấp mẫu gồm năm tiêu chí từ 0 đến 2. Hai tiêu chí đầu là mức khớp ý tưởng và độ rõ hình hoặc tiếng. Ba tiêu chí sau là khả năng nạp, định dạng và khả năng dùng lại. Các mẫu trong cùng nhóm dùng chung mức đánh giá ban đầu, có điều chỉnh theo mã. Ngưỡng đề xuất là 7/10. Chạy kiểm tra kỹ thuật độc lập với chấm điểm mỹ thuật. Các điểm này không xác nhận 41 nhân vật đã diễn được hay các cảnh đã đạt chất lượng phim.

Kiểm tra lại từ thư mục gốc với Node.js và Python 3.12. Lệnh xuất ảnh cần thư mục đích mới.

```sh
npm install --no-save --no-package-lock @napi-rs/canvas@0.1.100
node tools/check.cjs /tmp/ai-qa
python3 tools/catalog.py verify /tmp/ai-qa
node tools/extract.cjs all /tmp/ai-tiles
```

Bộ kiểm tra giải mã các ảnh, tách 239 vùng ảnh kể cả biểu cảm, thử 101 mốc cho mỗi động tác, kiểm tra độ dài xương, vẽ mỗi hiệu ứng và bố cục ở sáu thời điểm trên hai khổ hình, đọc PCM của 88 tệp âm thanh và dò trùng. Giá trị băm ảnh vẽ có thể khác nếu máy dùng phông chữ hoặc thư viện đồ họa khác. Để cập nhật sau chỉnh sửa, chạy lại `check.cjs`, sau đó thay `verify` bằng `build` và kiểm tra phần thay đổi.

## Bước tiếp theo trong phim trường

Ưu tiên gắn khớp Claude, ChatGPT, Mít và ông Tú ở AI001. Thử bàn lăn, chân chặn bánh và hiệu ứng cắt bánh. Sau đó kiểm tra xe trước và sau cổng thời gian ở AI026, chuyển động chân cầu và hai dự báo ở AI225. Chỉ duyệt diễn xuất sau khi xem chuyển động có nhân vật và đạo cụ trong cùng cảnh.
