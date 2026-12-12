# Voice Agent Architecture Record

Team cập nhật tài liệu này cùng source. Ghi quyết định kiểm chứng được (số liệu, file, lệnh),
không ghi API key. `voice-agent submission-check` fail nếu còn chữ `TODO`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`ARCHITECTURE.example.md`](docs/examples/ARCHITECTURE.example.md)

## 1. System overview

**Domain:** TechStore — cửa hàng thiết bị công nghệ (dữ liệu mẫu tự soạn trong
`knowledge/faq.md`, 20 mục). **Người dùng mục tiêu:** khách hàng muốn hỏi nhanh về giờ mở cửa,
giao hàng, đổi trả, bảo hành, thanh toán, trả góp, tích điểm, hoá đơn. **Phạm vi:** agent chỉ trả
lời các câu hỏi nằm trong `knowledge/faq.md`; câu ngoài phạm vi bị từ chối.

Luồng từ âm thanh người dùng đến âm thanh trả lời:

```text
Mic ─► WebRTC (SmallWebRTC) ─► VAD (Silero) ─► STT (OpenAI) ─► LLM (OpenAI) ◄──► search_knowledge
                                                                   │                     │
Loa ◄── WebRTC ◄──────────────── TTS (OpenAI) ◄──────────────────┘              knowledge/faq.md
                                                                   │
                                                             logs/transcript-<session>.jsonl
```

- **Transport:** SmallWebRTC (P2P, không cần server trung gian), phục vụ UI tại
  `http://localhost:7860/client`.
- **VAD / turn-taking:** Silero VAD; `VAD_STOP_SECS` quyết định im lặng bao lâu thì coi là nói xong.
- **STT → LLM → TTS:** cascade; LLM gọi tool `search_knowledge` trước khi trả lời câu hỏi kiến thức.
- **Transcript:** mỗi lượt (role + text) ghi vào `logs/transcript-<session>.jsonl`; **không** ghi âm
  thô.

## 2. Thành phần và cấu hình chốt

| Thành phần | Provider / model | Tham số chính | Lý do chọn |
| --- | --- | --- | --- |
| STT | openai · `gpt-4o-transcribe` | mặc định | Hỗ trợ tiếng Việt tốt, chỉ cần 1 key OpenAI cho cả STT/LLM/TTS |
| LLM | openai · `gpt-4.1-mini` | `temperature=0.3`, `max_tokens=300` | Ra token đầu nhanh, hợp voice; nhiệt độ thấp để bám tài liệu |
| TTS | openai · `gpt-realtime-2.1-mini` | `voice=marin`, `speed=1.0` | Giọng đọc tiếng Việt tự nhiên, streaming để giảm độ trễ |
| VAD / turn-taking | Silero VAD | `VAD_STOP_SECS=0.2`, `VAD_CONFIDENCE=0.7`, `ALLOW_INTERRUPTIONS=true` | Mặc định Pipecat khuyến nghị; cho phép barge-in |
| Knowledge base | `knowledge/faq.md` (20 mục, tự soạn) | `KB_TOP_K=3`, `KB_MIN_SCORE=0.2` | Tìm kiếm từ khoá + IDF, bỏ dấu tiếng Việt; top 3 cho LLM ngữ cảnh ngắn |

## 3. Grounding và an toàn

- **System prompt** (`src/voice_agent/prompts.py`) bắt buộc: trả lời bằng tiếng Việt; cấm markdown,
  emoji, bảng, gạch đầu dòng (vì câu trả lời được đọc thành tiếng); tối đa ~3 câu ngắn.
- **Khi nào gọi tool:** với **mọi** câu hỏi kiến thức, LLM phải gọi `search_knowledge` trước và chỉ
  dùng thông tin tool trả về; câu chào/cảm ơn/tạm biệt thì trả lời tự nhiên, không cần tool.
- **Xử lý `found=false`:** nói câu từ chối cố định
  *"Xin lỗi, mình chưa có thông tin này trong tài liệu."* rồi gợi ý hỏi chủ đề khác — khi tool không
  trả về dữ liệu thì không có gì để bịa.
- **Tránh trả lời ngoài tài liệu:** `KB_MIN_SCORE=0.2` loại các kết quả điểm thấp, nên câu ngoài
  phạm vi thường trả `found=false`. Chỉ dùng thông tin trong `knowledge/faq.md`.
- **Không ghi vào log:** không lưu âm thanh; transcript chỉ lưu role + text; không ghi API key
  (key chỉ đọc từ `.env`).

## 4. Thí nghiệm tuning

Đo latency = từ lúc ngừng nói đến lúc nghe tiếng đầu tiên của bot. Số liệu dưới đây đo bằng
**harness cascade** (TTS câu hỏi → STT OpenRouter → LLM + tool → TTS câu trả lời), gọi API thật;
**không gồm VAD/barge-in/mic** nên cột "Số lần bị cắt lời" không đo được bằng harness.

| # | Thay đổi so với baseline | Latency TB (s) | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | --- |
| 0 | Baseline `gpt-4.1-mini`, `max_tokens=300` (20 câu) | 6.18 | không đo được | 14/16 trong phạm vi · 4/4 ngoài phạm vi | Ổn định; 2 câu hỏng do STT nghe sai |
| 1 | `VAD_STOP_SECS=0.6` | không đo được | không đo được | — | Cần mic + VAD thật; harness không mô phỏng được |
| 2 | `LLM_MODEL=openai/gpt-4.1` (5 câu) | 5.64 | không đo được | 5/5 | Chất lượng tốt, độ trễ tương đương |
| 3 | `LLM_MAX_TOKENS=150` (5 câu) | 5.50 | không đo được | 3/5 | Câu trả lời ngắn hơn, dễ hụt khi STT sai |

Kết luận cấu hình chốt và trade-off: giữ **`gpt-4.1-mini` + `max_tokens=300`** — trả lời đầy đủ
hơn (`max_tokens=150` chỉ 3/5 vì câu trả lời ngắn dễ hụt khi câu hỏi nghe sai). `gpt-4.1` tương
đương về chất lượng nhưng không đáng đánh đổi chi phí.

> Phương pháp (RULES.md: số liệu phải đo thật, không để AI tạo): script harness ngoài repo gọi API
> thật — TTS câu hỏi (gTTS), STT OpenRouter `gpt-4o-transcribe`, LLM OpenRouter, TTS câu trả lời
> (gTTS). Latency = từ lúc câu hỏi kết thúc tới byte audio trả lời đầu tiên. VAD/barge-in vẫn cần
> chạy `voice-agent run` bằng mic để đo thật.

### Đo component bổ sung

| Đo | Provider / model | Kết quả (đo thật) |
| --- | --- | --- |
| LLM first-response | OpenRouter `openai/gpt-4.1-mini` | 1.32 s |
| STT clip 1 giây | OpenRouter `gpt-4o-transcribe` | 1.40–1.66 s |
| TTS | edge-tts / gTTS (miễn phí) | hoạt động; edge-tts thỉnh thoảng bị chặn IP (mã 1006) |

## 5. Failure policy

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | Từ chối lịch sự, gợi ý chủ đề khác | ✓ offline (`voice-agent ask "giá vàng hôm nay"` → `found=false`); cần xác nhận lại bằng giọng nói |
| STT nghe sai / câu mơ hồ | Hỏi lại một câu ngắn (rule 6 trong system prompt) | Chưa — cần chạy thật với micro |
| Người dùng ngắt lời | `ALLOW_INTERRUPTIONS=true`: bot dừng phát và lắng nghe câu mới | Chưa — cần chạy thật (xem video demo) |
| Provider lỗi 401/429/timeout | `voice-agent check --online` báo key bị từ chối / hết quota; `run` từ chối khởi động nếu cấu hình sai | ✓ một phần (CLI xử lý lỗi cấu hình; lỗi mạng lúc chạy cần quan sát) |
| Người dùng im lặng lâu | Bot chờ, không tự kết thúc hội thoại (mặc định) | Chưa — cần chạy thật |

## 6. Reproducibility

- **Python:** 3.12.10 · **pipecat-ai:** 1.18.0 · **HĐH khi phát triển:** Windows.
- **Model:** STT `gpt-4o-transcribe`, LLM `gpt-4.1-mini`, TTS `gpt-realtime-2.1-mini` (voice `marin`).
- **Endpoint:** `LLM_BASE_URL` chỉ áp cho LLM (`services.py` truyền `base_url` vào `build_llm`);
  `build_stt`/`build_tts` **không** dùng base_url, nên STT/TTS cần provider riêng có model audio.
- **Lệnh chạy:** `pip install -e ".[dev]"` → `voice-agent check --online` → `voice-agent run`.
- **Đánh giá offline:** `voice-agent eval` (không cần key).
- **Đo component:** TTFB LLM/TTS/STT xác nhận `voice-agent check --online` → "key hợp lệ".
- **Máy đo latency (harness):** Windows, Python 3.12.10, pipecat-ai 1.18.0; mạng Việt Nam
  (egress IP 14.238.145.229). Latency đo qua API cloud (OpenRouter + gTTS).
- **Đo latency voice đầy đủ (mic + VAD + barge-in):** cần chạy `voice-agent run` trên máy có micro.
