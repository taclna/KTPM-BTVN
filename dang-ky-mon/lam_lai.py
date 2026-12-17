"""Xóa các hàng đợi và dữ liệu đã lưu để làm lại từ đầu (tắt các chương trình trước)."""
from chung import THU_MUC_DU_LIEU, ket_noi

conn, ch = ket_noi()
for q in ("email", "hoc_phi", "thoi_khoa_bieu", "thong_ke", "hang_chung"):
    ch.queue_delete(q)
conn.close()
for f in THU_MUC_DU_LIEU.glob("*.db"):
    f.unlink()
print("Đã xóa hàng đợi và dữ liệu cũ.")
