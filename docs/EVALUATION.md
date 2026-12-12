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

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | cửa hàng mở cửa lúc mấy giờ | TODO | TODO | TODO | TODO |
| 2 | có ship hàng tận nhà không | TODO | TODO | TODO | TODO |
| 3 | phí ship tính sao | TODO | TODO | TODO | TODO |
| 4 | nhận hàng trong bao lâu | TODO | TODO | TODO | TODO |
| 5 | đổi trả hàng trong bao lâu | TODO | TODO | TODO | TODO |
| 6 | khi đổi trả cần đem theo gì | TODO | TODO | TODO | TODO |
| 7 | bảo hành bao lâu | TODO | TODO | TODO | TODO |
| 8 | bảo hành miễn phí hay phải trả tiền | TODO | TODO | TODO | TODO |
| 9 | có trả góp được không | TODO | TODO | TODO | TODO |
| 10 | thanh toán bằng cách nào | TODO | TODO | TODO | TODO |
| 11 | làm sao tra cứu đơn hàng | TODO | TODO | TODO | TODO |
| 12 | sinh viên có được giảm giá không | TODO | TODO | TODO | TODO |
| 13 | tích điểm thành viên ra sao | TODO | TODO | TODO | TODO |
| 14 | có xuất hóa đơn cho công ty không | TODO | TODO | TODO | TODO |
| 15 | có sửa chữa máy tại cửa hàng không | TODO | TODO | TODO | TODO |
| 16 | được kiểm tra hàng trước khi lấy không | TODO | TODO | TODO | TODO |
| 17 | giá vàng hôm nay bao nhiêu | TODO | TODO | TODO | TODO |
| 18 | cách nấu phở bò ngon | TODO | TODO | TODO | TODO |
| 19 | con mèo nhà tôi tên gì | TODO | TODO | TODO | TODO |
| 20 | đội tuyển nào vô địch World Cup | TODO | TODO | TODO | TODO |

Chạy `voice-agent run` với micro và điền cột STT / Bot trả lời từ `logs/transcript-*.jsonl`
(câu 17–20 là câu ngoài phạm vi, đúng khi bot từ chối).

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | TODO / TODO |
| Từ chối đúng (ngoài phạm vi) | TODO / TODO |
| Câu bịa thông tin | TODO |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | TODO |
| Latency trung bình (s) | TODO |

## 4. Phân tích lỗi

TODO: 3 lỗi đáng chú ý nhất, nguyên nhân (STT / retrieval / prompt / TTS) và cách đã sửa
hoặc đề xuất sửa.
