"""Chương trình Đăng ký: gửi thông báo khi SV đăng ký môn, gửi lại thông báo cũ.

  python dang_ky.py dk SV001 INT3105:3 INT2204:4    đăng ký (mã môn:số tín chỉ)
  python dang_ky.py ds                              xem các thông báo đã tạo
  python dang_ky.py gui-lai [MÃ | tat-ca]           gửi lại (mặc định: cái mới nhất)
"""
import argparse
import json
import sqlite3
import sys
import uuid

import pika

from chung import EXCHANGE, ket_noi, mo_db


def doc_mon(chuoi):
    ma, _, tin_chi = chuoi.partition(":")
    if not ma or not tin_chi.isdecimal() or int(tin_chi) == 0:
        raise argparse.ArgumentTypeError(f"'{chuoi}' sai dạng, ví dụ đúng: INT3105:3")
    return ma.upper(), int(tin_chi)


def gui(ch, tb, nhan):
    noi_dung = f"{tb['ma_thong_bao']}: {tb['ma_sv']} - {tb['ma_mon']} ({tb['so_tin_chi']} TC)"
    try:
        ch.basic_publish(
            EXCHANGE, "", json.dumps(tb),
            pika.BasicProperties(content_type="application/json",
                                 message_id=tb["ma_thong_bao"],
                                 delivery_mode=2),  # ghi xuống đĩa
            mandatory=True)
        print(f"{nhan} {noi_dung}")
    except pika.exceptions.UnroutableError:
        print(f"CHƯA AI NHẬN {noi_dung} (chưa có hàng đợi nào, hãy gửi lại sau)")


def main():
    p = argparse.ArgumentParser(description="Đăng ký môn học")
    lenh = p.add_subparsers(dest="lenh", required=True)
    dk = lenh.add_parser("dk", help="đăng ký môn")
    dk.add_argument("ma_sv", type=str.upper)
    dk.add_argument("mon", nargs="+", type=doc_mon, metavar="MÃ_MÔN:SỐ_TC")
    lenh.add_parser("ds", help="xem thông báo đã tạo")
    gl = lenh.add_parser("gui-lai", help="gửi lại thông báo cũ")
    gl.add_argument("ma", nargs="?", help="mã thông báo, hoặc tat-ca")
    args = p.parse_args()

    db = mo_db("dang_ky", """CREATE TABLE IF NOT EXISTS thong_bao(
        ma_thong_bao TEXT PRIMARY KEY, ma_sv TEXT, ma_mon TEXT, so_tin_chi INTEGER,
        UNIQUE(ma_sv, ma_mon))""")
    db.row_factory = lambda cur, r: dict(zip([c[0] for c in cur.description], r))
    da_tao = db.execute("SELECT * FROM thong_bao ORDER BY rowid").fetchall()

    if args.lenh == "ds":
        for tb in da_tao:
            print(*tb.values())
        return

    if args.lenh == "gui-lai":
        if args.ma == "tat-ca":
            can_gui = da_tao
        elif args.ma:
            can_gui = [tb for tb in da_tao if tb["ma_thong_bao"] == args.ma.upper()]
        else:
            can_gui = da_tao[-1:]
        if not can_gui:
            sys.exit("Không có thông báo nào để gửi lại.")

    conn, ch = ket_noi()
    ch.confirm_delivery()  # chờ RabbitMQ xác nhận đã nhận
    if args.lenh == "gui-lai":
        for tb in can_gui:
            gui(ch, tb, "GỬI LẠI")  # giữ nguyên mã thông báo
    else:
        for ma_mon, tin_chi in args.mon:
            tb = {"ma_thong_bao": f"TB-{uuid.uuid4().hex[:8].upper()}",
                  "ma_sv": args.ma_sv, "ma_mon": ma_mon, "so_tin_chi": tin_chi}
            try:
                # Lưu trước, gửi sau: nếu gửi lỗi vẫn còn để gửi lại.
                with db:
                    db.execute("INSERT INTO thong_bao VALUES(?,?,?,?)", tuple(tb.values()))
            except sqlite3.IntegrityError:
                print(f"{args.ma_sv} đã đăng ký {ma_mon} rồi, bỏ qua.")
                continue
            gui(ch, tb, "Đã gửi")
    conn.close()


if __name__ == "__main__":
    main()
