# Nguồn và ghi nhận dữ liệu

- Dữ liệu lấy từ [rongzhangibm/NaturalQuestionsV2](https://huggingface.co/datasets/rongzhangibm/NaturalQuestionsV2), revision `440f897b86f89278e310fc28e6f5d57df5fc3039`. Dataset card của mirror ghi `cc-by-sa-3.0`. Bản sao card và schema lưu ở `results/source_probe/`.
- Nội dung passage lấy từ Wikipedia, có title và URL phiên bản nguồn trong từng bản ghi corpus. Giữ metadata nguồn khi sử dụng hoặc phân phối lại dữ liệu. Giấy phép dữ liệu và mô hình không được thay bằng giấy phép mã nguồn dự án.
- Nguồn khoa học gốc: Kwiatkowski và cộng sự, Natural Questions, 2019. Lệnh scale-up từ Google NQ v1.0 có manifest riêng và không được trình bày như cùng mẫu prefix của mirror.
- MiniLM và Cross-Encoder có model card và manifest revision riêng dưới `checkpoints/`. Giữ nguồn và giấy phép của checkpoint gốc khi sử dụng trọng số đã fine-tune.
- Các PDF slide IT5411 do người dùng cung cấp được đọc cục bộ để đối chiếu thuật ngữ. Không sao chép toàn bộ slide môn học vào bộ đóng gói dự án.

# Ghi nhận AI hỗ trợ

AI đã hỗ trợ khảo sát nguồn, lập trình, chạy lệnh, xử lý lỗi, tính metric, tạo bản thảo báo cáo và slide. Các số liệu thí nghiệm được sinh từ chương trình trên dữ liệu thật, không phải số liệu AI dự đoán. Tên và phân công năm thành viên là giả lập theo yêu cầu; không phải bằng chứng về đóng góp thủ công thực tế. Sinh viên chịu trách nhiệm đọc hiểu, tái chạy, kiểm chứng và khai báo mức hỗ trợ AI theo quy định cụ thể của giảng viên. Chưa có thông tin đủ để xác nhận quy định AI riêng của học phần.
