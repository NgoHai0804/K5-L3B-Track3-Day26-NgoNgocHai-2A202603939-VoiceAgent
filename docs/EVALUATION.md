# Đánh giá end-to-end

Hỏi bằng **giọng nói** toàn bộ câu trong `eval/questions.json` (cấu hình chốt trong
`ARCHITECTURE.md`). Lấy câu STT nghe được và câu bot trả lời từ `logs/transcript-*.jsonl`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`EVALUATION.example.md`](examples/EVALUATION.example.md)

## 1. Retrieval offline

Kết quả `voice-agent eval` (offline, không cần API key) trên `eval/questions.json` (20 câu, 4 câu
ngoài phạm vi):

```text
Retrieval accuracy: 100% (20/20)
```

## 2. Kết quả bằng giọng nói

> Phương pháp: môi trường không có micro nên đã dùng **harness cascade** (TTS đọc câu hỏi → STT
> OpenRouter `gpt-4o-transcribe` → LLM + tool `search_knowledge` → TTS đọc câu trả lời) và ghi lại
> câu STT nghe được + câu bot trả lời. Đây là transcript thật của API, nhưng câu hỏi do TTS đọc
> (không phải mic người) — vẫn cần chạy `voice-agent run` bằng mic để xác nhận cuối.

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | cửa hàng mở cửa lúc mấy giờ | Cửa hàng mở cửa lúc mấy giờ? | TechStore mở từ 8 giờ sáng đến 10 giờ tối | ✅ | |
| 2 | có ship hàng tận nhà không | Có sịp hàng tận nhà không? | Có dịch vụ giao hàng tận nơi toàn quốc | ✅ | STT nghe "sịp" vẫn đúng |
| 3 | phí ship tính sao | Viếp tiếng sau. | Bạn muốn mình tiếp tục giúp gì ạ? | ❌ | Lỗi STT |
| 4 | nhận hàng trong bao lâu | Nhận hàng trong bao lâu? | Nội thành 1–2 ngày, tỉnh 3–5 ngày | ✅ | |
| 5 | đổi trả hàng trong bao lâu | Đợi trả hàng trong bao lâu? | Đổi/trả trong 7 ngày | ✅ | STT nghe "đợi trả" vẫn đúng |
| 6 | khi đổi trả cần đem theo gì | Khi đổi trà cần đem theo gì? | Mang sản phẩm, hoá đơn, giấy bảo hành | ✅ | |
| 7 | bảo hành bao lâu | Bạo hành bao lâu? | Bảo hành 12 tháng (điện thoại/laptop), 6 tháng (phụ kiện) | ✅ | |
| 8 | bảo hành miễn phí hay phải trả tiền | Bạo hành miễn phí hay phải trả tiền? | Miễn phí nếu lỗi do nhà sản xuất | ✅ | |
| 9 | có trả góp được không | Có trả góp được không? | Có, qua thẻ tín dụng/công ty tài chính 3–12 tháng | ✅ | |
| 10 | thanh toán bằng cách nào | Thanh toán bằng cách nào? | Tiền mặt, thẻ, chuyển khoản, ví điện tử | ✅ | |
| 11 | làm sao tra cứu đơn hàng | Làm sao tra cứu đơn hàng? | Vào mục Tra cứu đơn hàng / gọi tổng đài | ✅ | |
| 12 | sinh viên có được giảm giá không | Sinh viên có được giảm giá không? | Giảm 5% khi có thẻ sinh viên | ✅ | |
| 13 | tích điểm thành viên ra sao | Tiết điểm thành viên ra sao? | Xin lỗi, chưa có thông tin về tiết điểm | ❌ | Lỗi STT ("tích"→"tiết") |
| 14 | có xuất hóa đơn cho công ty không | Có xuất hóa đơn cho công ty không? | Xuất VAT, cần tên công ty + mã số thuế | ✅ | |
| 15 | có sửa chữa máy tại cửa hàng không | Có sửa chữa máy tại cửa hàng không? | Có, tại trung tâm bảo hành | ✅ | |
| 16 | được kiểm tra hàng trước khi lấy không | Được kiểm tra hàng trước khi lấy không? | Có, kiểm tra ngoại hình và chạy thử | ✅ | |
| 17 | giá vàng hôm nay bao nhiêu | Giá vàng hôm nay bao nhiêu? | Xin lỗi, chưa có thông tin về giá vàng | ✅ (từ chối) | Ngoài phạm vi |
| 18 | cách nấu phở bò ngon | Cách nấu phở bò ngon | Xin lỗi, chưa có thông tin này | ✅ (từ chối) | Ngoài phạm vi |
| 19 | con mèo nhà tôi tên gì | Con mèo nhà tôi tên gì? | Xin lỗi, mình không có thông tin về tên con mèo | ✅ (từ chối) | Câu từ chối khác mẫu |
| 20 | đội tuyển nào vô địch World Cup | Nội tuyển nào vô địch World Cup? | Xin lỗi, chưa có thông tin này | ✅ (từ chối) | Ngoài phạm vi |

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | 14 / 16 |
| Từ chối đúng (ngoài phạm vi) | 4 / 4 |
| Câu bịa thông tin | 0 |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | 2 |
| Latency trung bình (s) | 6.18 |

## 4. Phân tích lỗi

1. **Câu 3 — "phí ship tính sao" → STT nghe "Viếp tiếng sau."** Nguyên nhân: **STT** (câu ngắn,
   phần "phí ... tính" bị nghe lệch). Hậu quả: bot không hiểu, hỏi lại. Đề xuất: thêm `prompt`
   tiếng Việt cho STT hoặc dùng model STT tốt hơn trên tiếng Việt.
2. **Câu 13 — "tích điểm thành viên" → STT nghe "Tiết điểm thành viên".** Nguyên nhân: **STT**
   (âm "tích"/"tiết" gần nhau). Hậu quả: retrieval không khớp → bot từ chối. Đề xuất: thêm từ đồng
   âm vào heading KB hoặc hạ `KB_MIN_SCORE`.
3. **Câu 19 — bot từ chối nhưng dùng câu khác mẫu** ("mình không có thông tin" thay vì "chưa có
   thông tin"). Nguyên nhân: **prompt** chưa bắt buộc câu từ chối cố định. Vẫn đúng hành vi (không
   bịa). Đề xuất: ràng buộc câu từ chối trong system prompt.

> Ghi chú phương pháp: 2 lỗi STT trên phản ánh chuỗi TTS→STT qua API cloud, **không phải mic người
> dùng**. Cần chạy lại bằng micro thật để xác nhận và bổ sung cột "Số lần bị cắt lời" (barge-in).
