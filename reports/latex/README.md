# Báo cáo và slide LaTeX

Hai tài liệu này trình bày lần huấn luyện hiện tại trên Natural Questions:

- `bao_cao_finetuning_nq.tex` và `bao_cao_finetuning_nq.pdf`: báo cáo dạng A4.
- `slide_finetuning_nq.tex` và `slide_finetuning_nq.pdf`: slide HUST khổ 16:9, gồm trang phân công nội dung cho 5 thành viên.

## Biên dịch

Cài Tectonic và các font Arial, Times New Roman, sau đó mở Terminal tại thư mục này và chạy:

```powershell
tectonic bao_cao_finetuning_nq.tex
tectonic slide_finetuning_nq.tex
```

Các tài nguyên logo và nền HUST đã được đặt trong `assets/`. Theme `beamerthemeHUST.sty` được lấy từ [HUST_slide_template](https://github.com/tuannq-hust/HUST_slide_template); giữ lại thông tin bản quyền và giấy phép LPPL trong file theme khi phân phối.

Slide phân công hiện dùng nhãn TV1–TV5 vì chưa có danh sách họ tên và mã sinh viên; thay nhãn theo nhóm trước khi nộp.
