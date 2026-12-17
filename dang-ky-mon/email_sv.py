"""Chương trình Email: in ra việc gửi email cho sinh viên."""
from chung import nhan_thong_bao, tao_parser


def xu_ly(tb):
    print(f"Đã gửi email cho {tb['ma_sv']}: đăng ký thành công {tb['ma_mon']} "
          f"[{tb['ma_thong_bao']}]", flush=True)


nhan_thong_bao("email", xu_ly, tao_parser("Email").parse_args())
