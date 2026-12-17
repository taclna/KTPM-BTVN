"""Chương trình Học phí: cộng số tín chỉ x đơn giá, in tổng tiền của sinh viên."""
from chung import mo_db, nhan_thong_bao, tao_parser

DON_GIA = 500_000  # đồng / tín chỉ

parser = tao_parser("Học phí")
parser.add_argument("--khong-loc-trung", action="store_true",
                    help="câu 5: bỏ bước kiểm tra mã thông báo để thấy lỗi cộng 2 lần")
args = parser.parse_args()
db = mo_db("hoc_phi", """CREATE TABLE IF NOT EXISTS khoan_thu(
    ma_thong_bao TEXT, ma_sv TEXT, ma_mon TEXT, so_tien INTEGER)""")


def tien(n):
    return f"{n:,}đ".replace(",", ".")


def xu_ly(tb):
    ma = tb["ma_thong_bao"]
    if not args.khong_loc_trung and db.execute(
            "SELECT 1 FROM khoan_thu WHERE ma_thong_bao = ?", (ma,)).fetchone():
        print(f"BỎ QUA {ma}: đã cộng rồi", flush=True)
        return
    so_tien = tb["so_tin_chi"] * DON_GIA
    # Mã thông báo và số tiền nằm cùng một dòng nên luôn được lưu cùng nhau.
    with db:
        db.execute("INSERT INTO khoan_thu VALUES(?,?,?,?)",
                   (ma, tb["ma_sv"], tb["ma_mon"], so_tien))
    tong, = db.execute("SELECT SUM(so_tien) FROM khoan_thu WHERE ma_sv = ?",
                       (tb["ma_sv"],)).fetchone()
    print(f"{tb['ma_sv']} {tb['ma_mon']}: +{tien(so_tien)} | Tổng: {tien(tong)} [{ma}]",
          flush=True)


nhan_thong_bao("hoc_phi", xu_ly, args)
