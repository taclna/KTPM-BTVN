# Thông báo đăng ký môn với RabbitMQ

Python + `pika`. Chương trình Đăng ký gửi vào exchange fanout `dang_ky_mon`; mỗi chương trình nhận có hàng đợi riêng.

| File | Vai trò |
|---|---|
| `dang_ky.py` | Đăng ký môn, gửi lại thông báo cũ |
| `email_sv.py` | In "Đã gửi email cho SV..." |
| `hoc_phi.py` | Cộng tín chỉ × 500.000đ, in tổng tiền |
| `thoi_khoa_bieu.py` | Thêm môn, in danh sách môn |
| `thong_ke.py` | Câu 4: thống kê sĩ số từng môn |
| `chung.py` | Phần dùng chung (kết nối, nhận thông báo) |
| `lam_lai.py` | Xóa hàng đợi và dữ liệu để thử lại từ đầu |

## Cài đặt

Cần Docker và Python 3.10+. Chạy trong thư mục này, bằng cmd:

```bat
docker compose up -d --wait
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Mỗi cửa sổ cmd mới cần chạy lại `.venv\Scripts\activate`. Trang quản trị RabbitMQ: http://localhost:15672 (guest/guest).

## Chạy

Mở mỗi chương trình nhận trong một cửa sổ trước, rồi mới đăng ký:

```bat
python email_sv.py
python hoc_phi.py
python thoi_khoa_bieu.py
```

```bat
python dang_ky.py dk SV001 INT3105:3 INT2204:4
python dang_ky.py ds
python dang_ky.py gui-lai
python dang_ky.py gui-lai TB-XXXXXXXX
python dang_ky.py gui-lai tat-ca
```

## Thử 5 câu hỏi

Giữa hai lần thử: tắt các chương trình (Ctrl+C) rồi chạy `python lam_lai.py`.

1. Bật cả 3 chương trình, đăng ký 1 môn.
2. Bật cả 3 với `--chung`, đăng ký 6 môn.
3. Bật Email và Học phí, tắt Học phí, đăng ký 5 môn, bật lại Học phí. Làm với `hoc_phi.py --tam` (mất) rồi với `hoc_phi.py` (đủ).
4. Đang chạy thì bật thêm `python thong_ke.py`, rồi đăng ký tiếp.
5. Bật Học phí, đăng ký 1 môn, chạy `python dang_ky.py gui-lai`. Làm với `hoc_phi.py --khong-loc-trung` (cộng 2 lần) rồi với `hoc_phi.py` (đúng).

Dọn dẹp: `docker compose down -v`.
