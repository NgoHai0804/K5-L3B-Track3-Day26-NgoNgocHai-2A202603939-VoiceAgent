# Thông tin nhóm

Chỉ điền file này nếu **làm nhóm (2–3 người)**. Làm cá nhân thì không cần điền.

Tên nhóm: Ngô Ngọc Hải (bài cá nhân)
Lớp (L3A / L3B): L3B

## Thành viên

| STT | Họ tên | MSSV | Vai trò | Phần việc chính |
| --- | --- | --- | --- | --- |
| 1 | Ngô Ngọc Hải | 2A202603939 | Trưởng nhóm | Toàn bộ bài: knowledge base TechStore, bộ eval, tuning, đánh giá end-to-end, video demo |
| 2 | | | Thành viên | |
| 3 | | | Thành viên | |

## Phần cá nhân

Mỗi thành viên tạo một mục riêng, đổi tiêu đề `HoVaTen-MSSV` thành họ tên không dấu và MSSV của
mình, rồi tự viết.

## NgoNgocHai-2A202603939

- Phần việc đã làm: Chọn domain TechStore và viết `knowledge/faq.md` (20 mục, đúng định dạng `## `);
  viết bộ đánh giá `eval/questions.json` (20 câu, 4 câu ngoài phạm vi) đạt retrieval 100%;
  cấu hình stack miễn phí OpenRouter (LLM + STT) và edge-tts (TTS); tuning 3 cấu hình có số liệu
  latency đo thật; điền `ARCHITECTURE.md` và `docs/EVALUATION.md`; quay video demo 3 tình huống.
- Commit / file chính: `knowledge/faq.md`, `eval/questions.json`, `ARCHITECTURE.md`,
  `docs/EVALUATION.md`, `report/README.md`; các commit `e6d78b5`, `a2d020f`, `c2c3e9a`, `ee34ed5`.
- Điều học được: Cách grounding một voice agent bằng tool `search_knowledge` để không bịa; vai trò
  của `KB_MIN_SCORE` trong việc từ chối câu ngoài phạm vi; trade-off giữa `VAD_STOP_SECS`,
  `LLM_MODEL`, `LLM_MAX_TOKENS` và độ trễ; cách phân loại lỗi theo STT / retrieval / prompt / TTS.
