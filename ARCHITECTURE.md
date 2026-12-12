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

Đo latency = từ lúc ngừng nói đến lúc nghe tiếng đầu tiên của bot (bấm giờ hoặc đọc TTFB
trong log). Mỗi cấu hình hỏi cùng ≥ 5 câu.

| # | Thay đổi so với baseline | Latency TB (s) | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | --- |
| 0 | Baseline (`.env.example`) | TODO | TODO | TODO | TODO |
| 1 | `VAD_STOP_SECS=0.6` | TODO | TODO | TODO | TODO |
| 2 | `LLM_MODEL=gpt-4.1` | TODO | TODO | TODO | TODO |
| 3 | `LLM_MAX_TOKENS=150` | TODO | TODO | TODO | TODO |

Kết luận cấu hình chốt và trade-off: TODO

> ⚠️ Các ô `TODO` trên phải được điền bằng **số đo thật** khi chạy `voice-agent run` trên máy của
> bạn (RULES.md: không được để AI tạo số liệu). Gợi ý 3 cấu hình để thử (mỗi lần chỉ đổi 1 tham số):
> `VAD_STOP_SECS=0.6`, `LLM_MODEL=gpt-4.1`, `LLM_MAX_TOKENS=150`. Cách đo: xem `docs/02-tuning.md`.

### Đo bổ sung ngoài pipeline (component, ngày 2026-12-12)

Môi trường đo không có micro để chạy `voice-agent run`, nên đã gọi API thật qua endpoint tương thích
OpenAI (`LLM_BASE_URL`) để đo **latency mức component** và **hành vi grounding dạng text**:

| Đo | Provider / model | Kết quả (đo thật) |
| --- | --- | --- |
| LLM first-response (prompt ngắn) | yescale `gpt-4.1-mini` | 3.70 s |
| LLM first-response (prompt ngắn) | yescale `gpt-4.1` | 42.48 s |
| LLM first-response (prompt ngắn) | OpenRouter `openai/gpt-4.1-mini` | 1.32 s |
| Grounding behavior (bộ 20 câu, có tool) | yescale `gpt-4.1-mini` | 16/20 (2 câu trong phạm vi bị từ chối nhầm, 1 câu lỗi API) |
| STT (clip 1 giây) | OpenRouter `gpt-4o-transcribe` | 1.40–1.66 s |
| TTS | yescale / OpenRouter | **không dùng được**: yescale trả 503, OpenRouter không có model TTS |

Các số này **không thay bảng trên** (không phải latency "từ lúc ngừng nói", không có VAD/barge-in).
Giá trị chính: `gpt-4.1-mini` nhanh hơn `gpt-4.1` rất nhiều; OpenRouter LLM nhanh hơn yescale.
Thiếu **TTS** là rào cản cuối để chạy end-to-end.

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
- **Phần cứng / mạng khi đo latency voice:** TODO (điền khi đo thật).
