"""Câu 4 - chương trình thêm sau: thống kê sĩ số từng môn."""
from chung import mo_db, nhan_thong_bao, tao_parser

db = mo_db("thong_ke", """CREATE TABLE IF NOT EXISTS si_so(
    ma_mon TEXT, ma_sv TEXT, PRIMARY KEY(ma_mon, ma_sv))""")


def xu_ly(tb):
    with db:
        db.execute("INSERT OR IGNORE INTO si_so VALUES(?,?)", (tb["ma_mon"], tb["ma_sv"]))
    bang = db.execute("SELECT ma_mon, COUNT(*) FROM si_so GROUP BY ma_mon")
    print("Sĩ số:", ", ".join(f"{mon} = {n}" for mon, n in bang), flush=True)


nhan_thong_bao("thong_ke", xu_ly, tao_parser("Thống kê sĩ số").parse_args())
