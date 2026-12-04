# Khuôn 5 Slide Present (4 phút trình bày + 1 phút hỏi đáp)

> Lưu ý: Mọi kết luận đều phải có số liệu đi kèm để tránh bị trừ 5 điểm/lỗi. Export thành `docs/present.pdf` trước khi nộp.

## Slide 1: Clip & Pre-label
- Gói dữ liệu: 10 clips (1 overlap + 6 riêng + 3 stretch), 5 fps, 50 frames/clip, 5 lớp cốt lõi.
- Model pre-label: *(Tên model)* — Accept: `X%`, Edit: `Y%`, Delete: `Z%`, Missed: `N` tracks.
- 3 điểm model bỏ sót chính: ...

## Slide 2: Quy trình & Phân vai (Đổi vai Round 1 ↔ Round 2)
- Round 1: Vũ (Guideline Owner + Annotator C) | Văn (Pre-label Lead + Annotator A) | Minh (Reviewer + Annotator B).
- Round 2: Vũ (Sửa nhãn v1 + Slide) | Văn (Reviewer / QA Lead + Team-gold) | Minh (Guideline Owner + Form/Changelog).

## Slide 3: Đồng thuận `v0 → v1`
- Bảng số liệu: Overall F1 (`... → ...`), Polyline dev (`... → ... px`), Kappa (`... → ...`), ID switch (`... → ...`), Flicker (`... → ...`).
- Bài học về chỉ số bất ngờ nhất: ...

## Slide 4: 2 Edge Case tiêu biểu & Cập nhật Guideline
- Edge case 1 (`clip + frame`): Bất đồng gì → Form `CR-3Kings-01` → Kết quả Coach (`Approve`).
- Edge case 2 (`clip + frame`): Bất đồng gì → Form `CR-3Kings-02` → Kết quả Coach (`Approve/Need info`).

## Slide 5: Quyết định QA & Bài học
- QA mẫu (`N >= 60` nhãn): Lỗi nặng `0`, Lỗi chính `X% (<= 5%)`, Lỗi nhẹ `Y`.
- Quyết định: **RELEASE / HOLD / REWORK** — Lý do cụ thể.
- 1 bài học rút ra của nhóm: ...
