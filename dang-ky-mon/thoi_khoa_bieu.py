"""Chương trình Thời khóa biểu: thêm môn, in danh sách môn của sinh viên."""
from chung import mo_db, nhan_thong_bao, tao_parser

db = mo_db("thoi_khoa_bieu", """CREATE TABLE IF NOT EXISTS lich(
    ma_sv TEXT, ma_mon TEXT, PRIMARY KEY(ma_sv, ma_mon))""")


def xu_ly(tb):
    with db:  # khóa chính (SV, môn): nhận trùng cũng không thêm môn 2 lần
        db.execute("INSERT OR IGNORE INTO lich VALUES(?,?)", (tb["ma_sv"], tb["ma_mon"]))
    mon = [m for m, in db.execute("SELECT ma_mon FROM lich WHERE ma_sv = ? ORDER BY rowid",
                                  (tb["ma_sv"],))]
    print(f"Các môn của {tb['ma_sv']}: {', '.join(mon)} [{tb['ma_thong_bao']}]", flush=True)


nhan_thong_bao("thoi_khoa_bieu", xu_ly, tao_parser("Thời khóa biểu").parse_args())
