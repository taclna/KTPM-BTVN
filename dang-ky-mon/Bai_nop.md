# Bài tập: Thông báo đăng ký môn

Họ tên: Lê Chí Anh Tuấn – Mã sinh viên: 23020703

Bài làm dùng Python với thư viện `pika` và RabbitMQ. Chương trình Đăng ký gửi thông báo vào một exchange kiểu fanout tên `dang_ky_mon`. Email, Học phí và Thời khóa biểu mỗi chương trình đọc một hàng đợi riêng gắn vào exchange này. Đơn giá tự chọn là 500.000đ một tín chỉ. Cách chạy xem ở [README.md](README.md).

## Câu 1. Đăng ký 1 môn: Email, Học phí, Thời khóa biểu có đều nhận được thông báo không?

**Có.** Exchange fanout chép thông báo vào mọi hàng đợi gắn với nó. Mỗi chương trình có hàng đợi riêng nên đều nhận được một bản. Trong ảnh, cả ba cửa sổ in ra cùng một mã thông báo.

![Một lần đăng ký, ba chương trình cùng nhận](anh/cau1.png)

## Câu 2. Nếu cả 3 chương trình cùng đọc một hàng đợi thì chuyện gì xảy ra? Vì sao?

**Mỗi thông báo chỉ tới một trong ba chương trình.** Khi nhiều chương trình cùng đọc một hàng đợi, RabbitMQ chia lần lượt thông báo cho từng chương trình, và thông báo đã được ack thì bị xóa khỏi hàng đợi.

Trong ảnh, đăng ký 6 môn thì mỗi bên chỉ nhận 2: Email gửi thiếu thư, Học phí tính thiếu tiền, Thời khóa biểu thiếu môn. Cách này chỉ hợp khi chạy nhiều bản của cùng một chương trình để chia việc.

![Sáu thông báo bị chia cho ba chương trình đọc chung hàng đợi](anh/cau2.png)

## Câu 3. Tắt Học phí, đăng ký 5 môn rồi bật lại: Học phí có nhận đủ 5 không? Nếu mất thì sửa thế nào?

**Tùy loại hàng đợi.** Nếu Học phí dùng hàng đợi tạm thì hàng đợi bị xóa ngay khi chương trình tắt. Năm thông báo gửi trong lúc đó không có chỗ chứa nên mất hết: Email nhận đủ 5, còn Học phí bật lại không có gì.

![Hàng đợi tạm: Học phí mất cả 5 thông báo](anh/cau3a.png)

**Cách sửa:** dùng hàng đợi có tên cố định, không bị xóa khi chương trình tắt. Trong ảnh dưới, hàng đợi `hoc_phi` giữ 5 thông báo khi không có ai đọc, và Học phí bật lại thì nhận đủ.

![Hàng đợi durable: Học phí nhận đủ 5 thông báo sau khi bật lại](anh/cau3b.png)

Để không mất thông báo cả khi có sự cố, chương trình dùng ba thiết lập:

- **Queue durable:** hàng đợi vẫn còn sau khi RabbitMQ khởi động lại.
- **Message persistent**: thông báo được ghi xuống đĩa, không mất khi RabbitMQ khởi động lại.
- **Ack thủ công:** chỉ báo đã nhận sau khi xử lý xong. Nếu Học phí chết giữa chừng, RabbitMQ sẽ giao lại thông báo đó.

Lưu ý: Học phí phải được chạy ít nhất một lần trước đó để hàng đợi được tạo ra.

## Câu 4. Muốn thêm chương trình Thống kê sĩ số từng môn, có phải sửa chương trình Đăng ký không?

**Không.** Đăng ký chỉ gửi vào exchange và không biết ai đang nhận. Chương trình `thong_ke.py` tự tạo hàng đợi của nó rồi gắn vào exchange là nhận được thông báo, trong khi Đăng ký và ba chương trình kia giữ nguyên.

Hạn chế là Thống kê chỉ nhận các thông báo gửi sau khi hàng đợi của nó được tạo. Trong ảnh, SV001 đăng ký trước khi bật Thống kê nên không được đếm. Muốn có dữ liệu cũ thì dùng chức năng gửi lại của Đăng ký.

![Bật thêm Thống kê khi hệ thống đang chạy](anh/cau4.png)

## Câu 5. Một thông báo bị gửi 2 lần: học phí có bị cộng 2 lần không? Sửa thế nào?

**Có, nếu chương trình không kiểm tra trùng.** RabbitMQ coi lần gửi lại là một thông báo mới và vẫn giao cho Học phí. Trong ảnh, một môn 3 tín chỉ bị tính thành 3.000.000đ.

![Không kiểm tra trùng: học phí bị cộng 2 lần](anh/cau5a.png)

**Cách sửa:** dùng mã riêng của thông báo. Khi gửi lại, Đăng ký giữ nguyên mã cũ. Học phí lưu mã cùng với số tiền đã cộng; gặp mã đã có thì bỏ qua. Trong ảnh dưới, tổng tiền vẫn đúng là 1.500.000đ. Mã được lưu trong cơ sở dữ liệu nên tắt bật lại chương trình vẫn nhận ra thông báo trùng.

![Kiểm tra mã thông báo: lần gửi thứ hai bị bỏ qua](anh/cau5b.png)
