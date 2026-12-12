# Hướng dẫn làm bài chi tiết — Day 26 Voice Agent

> File này là cẩm nang từng bước cho repo `K5-L3B-Track3-Day26-NgoNgocHai-2A202603939-VoiceAgent`.
> Đọc kèm: [`README.md`](README.md) · [`CHECKPOINTS.md`](CHECKPOINTS.md) · [`SUBMISSION.md`](SUBMISSION.md) ·
> [`RUBRIC.md`](RUBRIC.md) · [`RULES.md`](RULES.md).
>
> **Mục tiêu cuối:** một voice agent tiếng Việt chạy thật trên trình duyệt, chỉ trả lời dựa trên
> `knowledge/faq.md` của bạn, từ chối khi ngoài phạm vi, có số liệu tuning thật, CI xanh, có video
> demo, và nộp link repo lên LMS.

## Trạng thái hiện tại (cập nhật khi làm)

| Hạng mục | Trạng thái |
| --- | --- |
| Môi trường (venv, deps, `.env` mẫu) | ✅ xong — cần dán `OPENAI_API_KEY` thật vào `.env` |
| CP2 — `knowledge/faq.md` (domain TechStore, 20 mục) | ✅ xong |
| CP3 — `eval/questions.json` (20 câu, 4 ngoài phạm vi) + `voice-agent eval` | ✅ xong — **100% (20/20)** |
| `ARCHITECTURE.md` mục 1,2,3,5,6 | ✅ xong |
| `ARCHITECTURE.md` mục 4 (latency/tuning) | ⬜ **cần bạn chạy thật** với key + micro rồi điền số |
| `docs/EVALUATION.md` mục 2,3,4 (bằng giọng nói) | ⬜ **cần bạn chạy thật** và lấy từ `logs/` |
| `report/README.md` — link video demo | ⬜ **cần bạn quay & upload Google Drive** |
| `ruff check` | ✅ All checks passed |
| `pytest -q` | ⚠️ 48 pass; 5 test pipeline fail do **chính sách Application Control của máy** chặn DLL `pipecat_resampler` (CI trên Ubuntu không bị) |
| `voice-agent submission-check` | ⬜ còn 3 mục (đúng 3 mục đang chờ ở trên) |

---

## 0. Bảng điểm — nhìn trước để biết cần gì

| Mục (bắt buộc) | Điểm | Bằng chứng bắt buộc |
| --- | ---: | --- |
| Agent chạy end-to-end, demo đủ 3 tình huống | 25 | Video (link trong `report/README.md`) |
| Grounding: đúng tài liệu, từ chối ngoài phạm vi, không bịa | 25 | `docs/EVALUATION.md`, `eval/questions.json`, `knowledge/faq.md` |
| Tuning có số liệu: ≥ 3 cấu hình, latency đo thật, kết luận | 20 | `ARCHITECTURE.md` mục 4 |
| `ARCHITECTURE.md` + `docs/EVALUATION.md` đầy đủ, khớp code | 15 | 2 file trên (không còn `TODO`) |
| Chất lượng repo: test/CI xanh, không lộ secret, commit rõ | 15 | Tab Actions, lịch sử commit |
| **Bonus** (tối đa 10, tổng không quá 100) | +10 | `docs/advanced/` có code + test + số liệu |

**Trừ điểm:** commit `.env`/API key → 0 điểm mục Chất lượng repo · số liệu/transcript bịa → 0 điểm
mục dùng số liệu đó · đặt sai tên repo → −5 · không có/không mở được link video → 0 điểm mục demo.

---

## 1. Chuẩn bị môi trường (làm 1 lần)

**Yêu cầu:** Python **3.11–3.14** (KHÔNG dùng 3.15 — `onnxruntime`/Silero VAD chưa có wheel), trình
duyệt **Chrome/Edge có micro**, **một OpenAI API key** (còn credit).

Trên Windows, mở **PowerShell** tại thư mục repo và chạy:

```powershell
# 1) Tạo & kích hoạt virtualenv
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1

# Nếu bị chặn script, chạy 1 lần rồi kích hoạt lại:
# Set-ExecutionPolicy -Scope Process RemoteSigned

# 2) Cài đặt (gồm cả dev: pytest, ruff)
python -m pip install -e ".[dev]"

# 3) Tạo file .env từ mẫu
Copy-Item .env.example .env
```

Mở `.env` bằng editor, thay dòng `OPENAI_API_KEY=sk-replace_me` bằng key thật của bạn. **Giữ nguyên
các giá trị khác** ở bước này.

Kiểm tra nhanh (offline trước, online sau):

```powershell
pytest -q                     # phải PASS toàn bộ, không cần mạng/key
voice-agent check --online    # validate .env + gọi thử API xác nhận key (không tốn token)
```

- [ ] Python 3.11–3.14 đã cài (`python --version`)
- [ ] `.venv` đã tạo và đang được kích hoạt (dấu `(.venv)` ở đầu dòng lệnh)
- [ ] `pip install -e ".[dev]"` chạy xong không lỗi
- [ ] Đã `Copy-Item .env.example .env`
- [ ] `.env` có `OPENAI_API_KEY` thật (không còn `sk-replace_me`)
- [ ] `pytest -q` xanh
- [ ] `voice-agent check --online` báo `✓ openai: key hợp lệ`

---

## 2. CP1 — Chạy baseline (≈ 30 phút)

### 2.1 Chạy agent và nói thử

```powershell
voice-agent run
```

Mở <http://localhost:7860/client> trên **Chrome/Edge**, bấm **Connect**, cho phép micro. Thử nói:

- *"Voice agent là gì?"* (có trong tài liệu mẫu → phải trả lời đúng)
- *"Làm sao để giảm độ trễ?"*
- *"Giá vàng hôm nay bao nhiêu?"* (ngoài tài liệu → phải từ chối)

Để dừng: `Ctrl+C` trong terminal.

> ⚠️ Phải mở bằng `localhost`, KHÔNG dùng địa chỉ IP — WebRTC cần secure context.

### 2.2 Ghi lại quan sát

Trong khi nói, để ý và ghi chú (để dùng cho CP4/CP5):

- Bot có bị **cắt lời khi bạn ngập ngừng** không?
- Bot có nghe **tiếng loa của chính nó** và tự ngắt không? (nếu có → dùng tai nghe)
- Câu ngoài phạm vi có bị từ chối đúng không?
- **TTFB** in ở terminal cho STT / LLM / TTS là bao nhiêu giây?

Transcript mỗi phiên được ghi tự động tại `logs/transcript-<session>.jsonl`.

### 2.3 Hiểu luồng 1 lượt hỏi đáp (để làm EVALUATION và phân tích lỗi)

```text
Mic ─► WebRTC ─► VAD ─► STT ─► LLM ◄──► search_knowledge (đọc knowledge/faq.md)
                                 │
Loa ◄── WebRTC ◄──────── TTS ◄──┘
```

Lỗi có thể đến từ: **STT nghe sai** · **retrieval không tìm thấy** · **prompt** (LLM bịa/không bám
tài liệu) · **TTS đọc sai**. CP5 yêu cầu bạn chỉ ra lỗi thuộc nhóm nào.

- [ ] Mở được `http://localhost:7860/client` và nghe bot trả lời
- [ ] Hỏi đủ 5 câu (3 trong tài liệu, 2 ngoài phạm vi)
- [ ] Đã ghi chú các vấn đề quan sát được
- [ ] Biết nơi đọc `TTFB` và file transcript trong `logs/`

---

## 3. CP2 — Chọn domain & viết knowledge base (≈ 60 phút)

### 3.1 Chọn domain

Chọn **một** domain có tài liệu thật, câu hỏi đa dạng (quy chế học vụ, FAQ sản phẩm, hướng dẫn thủ
tục hành chính, nội quy…). Tránh domain quá hẹp (dưới 15 mục).

### 3.2 Viết `knowledge/faq.md`

**Định dạng bắt buộc** (đọc kỹ — parser rất nghiêm):

```markdown
# Tiêu đề tuỳ ý (dòng này bị bỏ qua)

## Câu hỏi 1? (đây là HEADING — retrieval khớp nặng vào đây)
Câu trả lời 1, 1–3 câu ngắn, viết như đọc lên nghe rõ.

## Câu hỏi 2?
Câu trả lời 2.
```

Quy tắc vàng (xem thêm [`docs/examples/README.md`](docs/examples/README.md)):

| ✅ Nên | ❌ Tránh |
| --- | --- |
| Heading chứa **từ người dùng hay nói**: *"Trả sách muộn bị phạt bao nhiêu?"* | Heading kiểu mục lục: *"Điều 4.2"* |
| Mỗi mục **một** ý, trả lời **1–3 câu** | Một mục dài cả trang |
| Viết số/tên riêng sao cho **đọc lên nghe rõ** | Bảng, gạch đầu dòng, ký hiệu (TTS đọc rất khó) |
| ≥ **15 mục**, mỗi mục có câu trả lời | Mục rỗng / chỉ có heading (parser sẽ báo lỗi) |

Thay toàn bộ nội dung `knowledge/faq.md` bằng tài liệu của bạn (mỗi mục bắt đầu `## `).

### 3.3 Đổi thông tin agent trong `.env`

```dotenv
AGENT_NAME=Tên trợ lý của bạn
AGENT_PERSONA=Bạn thân thiện, nói ngắn gọn, dễ hiểu như một trợ giảng.
AGENT_GREETING=Xin chào, mình là ... Bạn muốn hỏi gì về ...?
```

### 3.4 Kiểm tra retrieval

```powershell
voice-agent check            # báo "Knowledge base: N mục" — phải ≥ 15
voice-agent ask "câu hỏi của bạn"
```

`voice-agent ask` in ra mục khớp + **điểm** và mục trả lời. Nếu mục đúng vẫn có điểm thấp hoặc bot
báo "chưa có thông tin" → thêm từ khoá người dùng hay nói vào **heading**, hoặc hạ `KB_MIN_SCORE`.

- [ ] `knowledge/faq.md` có **≥ 15 mục** `## `
- [ ] Mỗi mục có câu trả lời (không rỗng)
- [ ] Heading chứa từ khoá người dùng hay nói, không đánh số kiểu "Điều x.y"
- [ ] `AGENT_NAME`, `AGENT_PERSONA`, `AGENT_GREETING` đã đổi hợp domain
- [ ] `voice-agent check` báo ≥ 15 mục
- [ ] `voice-agent ask "<câu hỏi>"` trả về đúng mục cho vài câu tiêu biểu

---

## 4. CP3 — Viết bộ đánh giá (≈ 40 phút)

### 4.1 Viết `eval/questions.json`

Định dạng: **JSON list**, mỗi phần tử có `question` và `expect`:

```json
[
  {"question": "voice agent là cái gì vậy", "expect": "Voice agent là gì?"},
  {"question": "do tre cua voice agent", "expect": "Độ trễ latency trong voice agent là gì?"},
  {"question": "giá vàng hôm nay bao nhiêu", "expect": null}
]
```

Quy tắc:

- **≥ 15 câu**, trong đó **≥ 3 câu ngoài phạm vi** (`"expect": null`).
- `expect` phải **trùng chính xác** heading `## ...` trong `knowledge/faq.md` (so khớp chuỗi y hệt).
- Câu hỏi nên diễn đạt **khác** heading: đồng nghĩa, không dấu, văn nói — để test retrieval thật.

### 4.2 Chạy đánh giá

```powershell
voice-agent eval
```

Kết quả in từng câu `✓/✗` và dòng cuối `Retrieval accuracy: NN% (x/y)`. **Yêu cầu ≥ 80%.**

Cách sửa khi chưa đạt:

- Câu trong phạm vi bị ✗ → `voice-agent ask "<câu>"` xem điểm thấp do đâu; sửa **heading** hoặc hạ
  `KB_MIN_SCORE` (thử 0.15–0.2).
- Câu ngoài phạm vi bị trả lời (thay vì `null`) → tăng `KB_MIN_SCORE` (thử 0.25–0.3).

- [ ] `eval/questions.json` có **≥ 15 câu**
- [ ] Có **≥ 3 câu** `"expect": null`
- [ ] Mọi `expect` (khác null) **trùng đúng** heading trong `knowledge/faq.md`
- [ ] Câu hỏi diễn đạt khác heading (không copy y nguyên)
- [ ] `voice-agent eval` đạt **≥ 80%**

---

## 5. CP4 — Tuning (≈ 60 phút)

**Nguyên tắc:** mỗi lần chỉ đổi **một** tham số; hỏi lại **cùng ≥ 5 câu** cho mỗi cấu hình; đổi `.env`
xong chỉ cần `Ctrl+C` và `voice-agent run` lại.

### 5.1 Đo latency

Đo **từ lúc ngừng nói → tiếng đầu tiên của bot** (bấm giờ) hoặc đọc dòng `TTFB` trong terminal.
Latency ≈ `VAD_STOP_SECS` + STT + LLM + TTS + mạng. Hai núm hiệu quả nhất: `VAD_STOP_SECS` và
`LLM_MODEL`. Tham khảo [`docs/02-tuning.md`](docs/02-tuning.md).

### 5.2 Chọn ≥ 3 cấu hình để thử

| Tham số | Gợi ý thử | Tác động |
| --- | --- | --- |
| `VAD_STOP_SECS` | 0.2 / 0.6 / 1.0 | Nhỏ: nhanh nhưng dễ cắt lời; lớn: tự nhiên nhưng chậm |
| `LLM_MODEL` | `gpt-4.1-mini` vs `gpt-4.1` | Model nhỏ ra token đầu nhanh hơn |
| `LLM_MAX_TOKENS` | 150 / 300 | Câu dài → nói lâu, tốn tiền |
| `KB_TOP_K` | 1 / 3 | Nhiều kết quả → prompt dài, chậm hơn chút |
| `STT_PROVIDER=deepgram` | (cần `DEEPGRAM_API_KEY`) | STT streaming thường nhanh hơn |
| `TTS_VOICE` / `TTS_SPEED` | `marin`/`cedar`, 0.9–1.1 | Giọng đọc; tiếng Việt dễ nghe ở 0.9–1.1 |

### 5.3 Điền bảng vào `ARCHITECTURE.md` mục 4

Điền đủ các cột cho **baseline (hàng 0)** và **≥ 3 cấu hình thử**, rồi viết kết luận chọn cấu hình nào
và vì sao:

| # | Thay đổi so với baseline | Latency TB (s) | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | --- |
| 0 | Baseline (`.env.example`) | … | … | … | … |
| 1 | VD `VAD_STOP_SECS=0.6` | … | … | … | … |
| 2 | VD `LLM_MODEL=gpt-4.1` | … | … | … | … |
| 3 | VD `LLM_MAX_TOKENS=150` | … | … | … | … |

- [ ] Đã thử **≥ 3 cấu hình**, mỗi cấu hình hỏi **cùng ≥ 5 câu**
- [ ] Mỗi lần chỉ đổi **một** tham số
- [ ] Mọi con số latency/đúng-sai là **đo thật** (từ bấm giờ hoặc `TTFB`)
- [ ] `ARCHITECTURE.md` mục 4 đã điền đủ hàng 0–3 + kết luận, **không còn `TODO`**

---

## 6. CP5 — Đánh giá end-to-end bằng giọng nói & nộp bài (≈ 50 phút)

### 6.1 Hỏi bằng giọng nói toàn bộ câu trong `eval/questions.json`

Với **cấu hình chốt** ở CP4, dùng `voice-agent run`, lần lượt nói **từng câu** trong
`eval/questions.json`. Sau mỗi phiên, mở file mới nhất trong `logs/transcript-*.jsonl` để lấy:

- câu **STT nghe được**,
- câu **bot trả lời**.

### 6.2 Điền `docs/EVALUATION.md`

- Mục **1. Retrieval offline**: dán dòng cuối của `voice-agent eval`.
- Mục **2. Kết quả bằng giọng nói**: điền bảng (câu hỏi nói, STT nghe được, bot trả lời, đúng tài
  liệu?, ghi chú) cho **đủ bộ câu hỏi**.
- Mục **3. Tổng hợp**: đúng trong phạm vi, từ chối đúng, câu bịa, lỗi STT, latency trung bình.
- Mục **4. Phân tích lỗi**: 3 lỗi đáng chú ý nhất + nguyên nhân (STT / retrieval / prompt / TTS) +
  cách đã sửa hoặc đề xuất.

> Không dán cả transcript; chỉ trích đoạn và **xoá thông tin cá nhân** trước khi đưa vào tài liệu.

### 6.3 Hoàn thiện `ARCHITECTURE.md` (mục 1, 2, 3, 5, 6)

- **1. System overview:** domain đã chọn, người dùng mục tiêu, phạm vi câu hỏi được trả lời.
- **2. Thành phần và cấu hình chốt:** bảng STT / LLM / TTS / VAD / Knowledge base (provider, model,
  tham số, lý do chọn).
- **3. Grounding và an toàn:** prompt bắt buộc gì; khi nào gọi tool; xử lý `found=false`; tránh bịa;
  thông tin không ghi vào log.
- **5. Failure policy:** điền hành vi cho 5 tình huống (ngoài tài liệu, STT sai, ngắt lời, lỗi
  401/429/timeout, im lặng lâu).
- **6. Reproducibility:** phiên bản Python, `pipecat-ai`, model, lệnh chạy, phần cứng/mạng khi đo.

### 6.4 Quay video demo (1–2 phút, có tiếng)

Video phải có **đủ 3 tình huống**:

1. Một câu hỏi **trả lời đúng** theo tài liệu.
2. Một câu **ngoài phạm vi bị từ chối** (bot nói "Xin lỗi, mình chưa có thông tin này…").
3. Một lần **ngắt lời bot** (barge-in) khi bot đang nói.

Tải lên **Google Drive**, đặt quyền *Bất kỳ ai có đường liên kết đều xem được*, dán link dạng
`https://drive.google.com/file/d/...` vào `report/README.md`. **Không commit** file video/ghi âm.

### 6.5 Điền `report/README.md`

- Người nộp: họ tên + MSSV, lớp (L3B), domain đã chọn.
- **Link video** Google Drive.
- **Khai báo sử dụng AI**: công cụ nào, dùng cho phần nào (hoặc "Không sử dụng").

### 6.6 Checklist tự động + nộp

```powershell
ruff check . && pytest -q
voice-agent submission-check
```

`submission-check` kiểm tra: `ARCHITECTURE.md` và `docs/EVALUATION.md` không còn `TODO`, KB ≥ 15 mục,
eval ≥ 15 câu (≥ 3 ngoài phạm vi), retrieval ≥ 80%, `report/README.md` có link video Google Drive,
`.env` không bị commit. Kết quả mong đợi: **"Sẵn sàng nộp bài."**

> Lưu ý: `submission-check` **bỏ qua** chữ `TODO` nằm trong dấu backtick (`` `TODO` ``), nên chỗ giải
> thích vẫn ổn — nhưng mọi `TODO` "thật" phải được thay.

### 6.7 Nộp bài

- Đặt & kiểm tra **tên repo** đúng mẫu cá nhân:
  `K5-L3B-Track3-Day26-NgoNgocHai-2A202603939-VoiceAgent` (đã đúng).
- Đảm bảo **CI trên GitHub màu xanh** (tab **Actions** → workflow `quality`).
- **Mỗi cá nhân tự nộp link repo lên LMS** trước **23h59 ngày làm lab (GMT+7)**.

- [ ] Đã nói toàn bộ câu trong `eval/questions.json` và lấy dữ liệu từ `logs/`
- [ ] `docs/EVALUATION.md` điền đủ mục 1–4, **không còn `TODO`**
- [ ] `ARCHITECTURE.md` điền đủ mục 1,2,3,4,5,6, **không còn `TODO`**
- [ ] Video 1–2 phút có đủ 3 tình huống, đã upload Google Drive (quyền công khai link)
- [ ] Link video đã dán vào `report/README.md`, mở bằng cửa sổ ẩn danh vẫn xem được
- [ ] `report/README.md` đã khai báo sử dụng AI
- [ ] `ruff check . && pytest -q` xanh
- [ ] `voice-agent submission-check` → **"Sẵn sàng nộp bài."**
- [ ] CI GitHub xanh
- [ ] Không có `.env`, API key, file ghi âm/video trong repo
- [ ] Đã nộp link repo lên **LMS** (từng thành viên)

---

## 7. Bonus (tuỳ chọn, làm sau CP5, tối đa +10)

Chọn **≥ 1** bài trong [`docs/advanced/README.md`](docs/advanced/README.md). Mỗi bài cần: **code +
test mới**, cập nhật `ARCHITECTURE.md`, và **số liệu trước/sau** trong `docs/EVALUATION.md`.

- **A. Retrieval bằng embedding** — giữ nguyên interface `KnowledgeBase.search(...)`, so sánh
  `voice-agent eval` trước/sau.
- **B. Thêm tool thứ hai** — ví dụ `get_current_time()`, đăng ký trong `bot.py`, chứng minh bằng transcript.
- **C. Đo latency tự động** — observer ghi `UserStoppedSpeakingFrame`/`BotStartedSpeakingFrame`, thêm
  lệnh `voice-agent latency`.
- **D. Xử lý im lặng & kết thúc hội thoại** — dùng `on_user_turn_idle` + biến `.env` cho N giây.
- **E. Speech-to-speech** — thay cascade bằng model realtime, giữ tool `search_knowledge`, so sánh.

- [ ] (nếu làm) Đã có code + test mới cho bài bonus
- [ ] (nếu làm) Đã cập nhật `ARCHITECTURE.md` + số liệu trước/sau trong `docs/EVALUATION.md`

---

## 8. Xử lý sự cố

| Triệu chứng | Cách xử lý |
| --- | --- |
| `check --online` báo thiếu key / bị từ chối | Sửa `.env`, không để `sk-replace_me`; kiểm tra key còn credit |
| Trang mở được nhưng không nghe gì | Cho phép micro; dùng `localhost` (không dùng IP) — WebRTC cần secure context |
| Bot cắt lời khi bạn ngập ngừng | Tăng `VAD_STOP_SECS` dần từ 0.2 (thử 0.6–1.0) |
| Bot tự ngắt vì nghe tiếng loa của chính nó | Dùng tai nghe, hoặc `ALLOW_INTERRUPTIONS=false` |
| Bot nói "chưa có thông tin" với câu có trong tài liệu | `voice-agent ask "<câu>"` xem điểm; hạ `KB_MIN_SCORE` hoặc thêm từ khoá vào heading |
| Lỗi 401 / 429 | Key sai hoặc hết quota |
| Cài `onnxruntime` lỗi | Dùng Python 3.11–3.13 |
| Cảnh báo `differs from the recommended default` | Bình thường khi đổi `VAD_STOP_SECS`, không phải lỗi |
| `.env` lỡ bị commit | Thu hồi key ngay ở trang nhà cung cấp; `git rm --cached .env`; thêm video/`.env` vào `.gitignore` |

---

## 9. Master checklist (đã tick những gì làm xong)

**Cài đặt**
- [x] Python 3.11–3.14 · `.venv` kích hoạt · `pip install -e ".[dev]"` · `.env` đã tạo từ mẫu
- [ ] Dán `OPENAI_API_KEY` thật vào `.env` · `voice-agent check --online` key hợp lệ
- [x] `ruff check .` → All checks passed
- [~] `pytest -q`: 48 pass; 5 test pipeline fail do chính sách Application Control của **máy này** chặn DLL (CI Ubuntu không bị)

**CP1 – Baseline**
- [ ] Chạy `voice-agent run`, mở `localhost:7860/client`, nghe bot trả lời (cần key + micro)

**CP2 – Domain & KB**
- [x] `knowledge/faq.md` 20 mục, đúng định dạng `## `, mỗi mục có trả lời
- [x] Heading chứa từ khoá người dùng hay nói
- [x] Domain TechStore đã ghi vào `ARCHITECTURE.md` (đổi AGENT_* trong `.env` theo persona tuỳ ý)
- [x] `voice-agent ask "<câu>"` trả về đúng mục

**CP3 – Eval**
- [x] `eval/questions.json` 20 câu, 4 câu `"expect": null`
- [x] `expect` trùng đúng heading; câu hỏi diễn đạt khác heading
- [x] `voice-agent eval` → **100% (20/20)** ≥ 80%

**CP4 – Tuning**
- [ ] ≥ 3 cấu hình, mỗi lần đổi 1 tham số, mỗi cấu hình ≥ 5 câu (cần chạy thật)
- [ ] `ARCHITECTURE.md` mục 4 điền hàng 0–3 + kết luận, số liệu đo thật, hết `TODO`

**CP5 – End-to-end & nộp**
- [ ] Nói đủ bộ câu hỏi; điền `docs/EVALUATION.md` mục 2–4 từ `logs/` (mục 1 đã điền)
- [~] `ARCHITECTURE.md` mục 1,2,3,5,6 đã xong; mục 4 + mục 6 (hardware) còn `TODO` chờ đo thật
- [ ] Video 1–2 phút đủ 3 tình huống, upload Google Drive công khai, link trong `report/README.md`
- [x] `report/README.md` đã điền người nộp + khai báo sử dụng AI
- [ ] `voice-agent submission-check` → "Sẵn sàng nộp bài." (hiện còn 3 mục ở trên)
- [ ] CI GitHub xanh · không lộ `.env`/key/video trong repo
- [ ] Tên repo đúng mẫu · đã nộp link repo lên LMS

**Bonus (nếu làm)**
- [ ] ≥ 1 bài `docs/advanced/` có code + test + số liệu trước/sau

> Chú thích: `[x]` xong · `[~]` xong một phần / phụ thuộc môi trường · `[ ]` cần bạn hoàn tất bằng
> key thật + micro + video.

---

## 10. Cách chạy MIỄN PHÍ: OpenRouter (LLM + STT) + edge-tts (TTS)

Stack $0 (không cần thẻ, không cần key OpenAI):

- **LLM:** OpenRouter → `.env` đặt `OPENAI_API_KEY=<key sk-or-...>` và
  `LLM_BASE_URL=https://openrouter.ai/api/v1`, `LLM_MODEL=openai/gpt-4.1-mini`.
- **STT:** dùng chính OpenRouter qua endpoint `/audio/transcriptions`. Trong `services.py`,
  `build_stt` đã truyền `base_url=cfg.llm_base_url` nên STT đi cùng gateway; giữ
  `STT_PROVIDER=openai`, `STT_MODEL=gpt-4o-transcribe`.
- **TTS:** `TTS_PROVIDER=edge` (Microsoft Edge TTS, miễn phí, không key), `TTS_VOICE=vi-VN-HoaiMyNeural`
  (nam: `vi-VN-NamMinhNeural`). Code ở `src/voice_agent/tts_edge.py`.

> Lưu ý: edge-tts cần mạng tới máy chủ Microsoft; nếu bị chặn, đổi sang `TTS_PROVIDER=cartesia`
> (free tier) + `CARTESIA_API_KEY`.

### Điền `.env` (Windows PowerShell, trong repo, đã kích hoạt `.venv`)

```dotenv
OPENAI_API_KEY=sk-or-v1-...            # key OpenRouter
LLM_BASE_URL=https://openrouter.ai/api/v1
LLM_PROVIDER=openai
LLM_MODEL=openai/gpt-4.1-mini
STT_PROVIDER=openai
STT_MODEL=gpt-4o-transcribe
TTS_PROVIDER=edge
TTS_VOICE=vi-VN-HoaiMyNeural
```

```powershell
voice-agent check --online     # ✓ key hợp lệ
voice-agent run                # mở http://localhost:7860/client, bấm Connect, nói thử
```

### Nếu muốn thử không cần micro

```powershell
voice-agent ask "đổi trả hàng trong bao lâu"   # xem retrieval
voice-agent eval                               # 100%
```

Sau khi chạy được: đo 3 cấu hình, quay video, điền `ARCHITECTURE.md` §4 và `docs/EVALUATION.md`
§2–4 như Phần 5–6 hướng dẫn.
