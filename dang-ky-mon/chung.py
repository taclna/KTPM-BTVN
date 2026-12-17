"""Phần dùng chung: kết nối RabbitMQ, nhận thông báo, lưu dữ liệu."""
import argparse
import json
import sqlite3
import sys
from pathlib import Path

import pika

EXCHANGE = "dang_ky_mon"  # fanout: mỗi hàng đợi gắn vào đều nhận một bản sao
THU_MUC_DU_LIEU = Path(__file__).parent / "du_lieu"

sys.stdout.reconfigure(encoding="utf-8")


def ket_noi():
    try:
        conn = pika.BlockingConnection(pika.ConnectionParameters("127.0.0.1"))
    except pika.exceptions.AMQPConnectionError:
        sys.exit("Không kết nối được RabbitMQ. Đã chạy 'docker compose up -d --wait' chưa?")
    ch = conn.channel()
    ch.exchange_declare(EXCHANGE, exchange_type="fanout", durable=True)
    return conn, ch


def mo_db(ten, lenh_tao_bang):
    THU_MUC_DU_LIEU.mkdir(exist_ok=True)
    db = sqlite3.connect(THU_MUC_DU_LIEU / f"{ten}.db")
    db.execute(lenh_tao_bang)
    return db


def tao_parser(mo_ta):
    p = argparse.ArgumentParser(description=mo_ta)
    p.add_argument("--chung", action="store_true",
                   help="câu 2: đọc chung hàng đợi 'hang_chung' với chương trình khác")
    p.add_argument("--tam", action="store_true",
                   help="câu 3: dùng hàng đợi tạm, bị xóa khi tắt chương trình")
    return p


def nhan_thong_bao(ten, xu_ly, args):
    """Tạo hàng đợi, gắn vào exchange rồi gọi xu_ly(thong_bao) cho từng thông báo."""
    conn, ch = ket_noi()
    if args.tam:
        hang_doi = ch.queue_declare("", exclusive=True).method.queue
        mo_ta = "hàng đợi TẠM"
    else:
        hang_doi = "hang_chung" if args.chung else ten
        ch.queue_declare(hang_doi, durable=True)
        mo_ta = f"hàng đợi '{hang_doi}'"
    ch.queue_bind(hang_doi, EXCHANGE)
    ch.basic_qos(prefetch_count=1)

    def khi_nhan(ch, method, _props, body):
        xu_ly(json.loads(body))
        # Chỉ ack sau khi xử lý xong: chết giữa chừng thì RabbitMQ giao lại.
        ch.basic_ack(method.delivery_tag)

    ch.basic_consume(hang_doi, khi_nhan)
    print(f"[{ten}] đang chờ ở {mo_ta}. Ctrl+C để tắt.", flush=True)
    try:
        while True:
            conn.process_data_events(time_limit=0.5)
    except KeyboardInterrupt:
        conn.close()
        print(f"[{ten}] đã tắt.")
