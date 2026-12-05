"""Kiểm tra phần TV5: vẽ đồ thị, đo tốc độ, đường đi ngắn nhất và giao diện web.

Chạy từ thư mục gốc dự án:
    python docs/tv5/kiem_tra_tv5.py
Lưu log để đưa vào báo cáo:
    python docs/tv5/kiem_tra_tv5.py | tee docs/tv5/kiem_tra_tv5.txt
"""

import contextlib
import io
import json
import os
import sys
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

THU_MUC_TV5 = os.path.dirname(os.path.abspath(__file__))
THU_MUC_GOC = os.path.dirname(os.path.dirname(THU_MUC_TV5))
sys.path.insert(0, THU_MUC_GOC)
os.chdir(THU_MUC_GOC)

from main import (  # noqa: E402
    NHOM_DINH,
    bo_tri_phan_tang,
    dung_do_thi,
    tv2_nap_du_lieu,
    tv5_mo_rong_1_ve_do_thi,
    tv5_mo_rong_2_do_toc_do,
    tv5_mo_rong_3_duong_di_ngan_nhat,
)
from giao_dien_tv5 import XuLyYeuCau  # noqa: E402


def im_lang(ham, *args, **kwargs):
    """Chạy hàm của main.py nhưng không in các dòng thông báo của nó."""
    with contextlib.redirect_stdout(io.StringIO()):
        return ham(*args, **kwargs)


print("=" * 60)
print("PHẦN TV5: ĐỒ THỊ, ĐO TỐC ĐỘ, ĐƯỜNG ĐI NGẮN NHẤT VÀ GIAO DIỆN WEB")
print("=" * 60)

store = im_lang(tv2_nap_du_lieu)
assert len(store) == 15

# ---------- Mở rộng 1: dựng đồ thị và xuất ảnh ----------
do_thi = dung_do_thi(store)
assert do_thi.number_of_nodes() == 15 and do_thi.number_of_edges() == 15
so_theo_nhom = {m: sum(1 for _, d in do_thi.nodes(data=True) if d["nhom"] == m) for m in NHOM_DINH}
assert so_theo_nhom["sinh_vien"] == 3 and so_theo_nhom["giang_vien"] == 2 and so_theo_nhom["mon_hoc"] == 3
assert so_theo_nhom["khoa"] == 1 and so_theo_nhom["hoc_ky"] == 1 and so_theo_nhom["phong_hoc"] == 2
assert so_theo_nhom["literal"] == 3 and so_theo_nhom["khac"] == 0
print(f"Đồ thị: {do_thi.number_of_nodes()} đỉnh, {do_thi.number_of_edges()} cạnh.")
print("Số đỉnh theo nhóm: " + ", ".join(f"{NHOM_DINH[m]['ten']} {n}" for m, n in so_theo_nhom.items() if n))

vi_tri = bo_tri_phan_tang(do_thi)
assert set(vi_tri) == set(do_thi.nodes)
assert all(0 <= x <= 1 and 0 <= y <= 1 for x, y in vi_tri.values())
print("Bố trí phân tầng: ĐẠT, mọi đỉnh đều có tọa độ hợp lệ.")

im_lang(tv5_mo_rong_1_ve_do_thi, store, THU_MUC_TV5)
duong_dan_anh = os.path.join(THU_MUC_TV5, "do_thi_mon_hoc.png")
duong_dan_html = os.path.join(THU_MUC_TV5, "do_thi_mon_hoc.html")
assert os.path.getsize(duong_dan_anh) > 10_000 and os.path.getsize(duong_dan_html) > 0
print("Xuất ảnh PNG và HTML: ĐẠT (docs/tv5/do_thi_mon_hoc.png).")

# ---------- Mở rộng 3: đường đi ngắn nhất ----------
kq = im_lang(tv5_mo_rong_3_duong_di_ngan_nhat, store)
assert kq["tim_thay"] and kq["duong_di"] == ["sv_an", "mon_ltdt", "Lý thuyết đồ thị"]
print("Đường đi mặc định: " + " => ".join(kq["duong_di"]) + f" ({len(kq['cac_buoc'])} bước).")

kq = im_lang(tv5_mo_rong_3_duong_di_ngan_nhat, store, "sv_an", "gv_minh")
assert not kq["tim_thay"]
kq = im_lang(tv5_mo_rong_3_duong_di_ngan_nhat, store, "sv_an", "gv_minh", True)
assert kq["tim_thay"] and len(kq["cac_buoc"]) == 2 and kq["cac_buoc"][1]["xuoi_chieu"] is False
print("Có hướng sv_an -> gv_minh: không có đường. Vô hướng: 2 bước, bước 2 đi ngược chiều cạnh.")
kq = im_lang(tv5_mo_rong_3_duong_di_ngan_nhat, store, "sv_an", "khong_ton_tai")
assert not kq["tim_thay"] and "Không tìm thấy đỉnh" in kq["thong_bao"]
print("Đỉnh không tồn tại: báo lỗi rõ ràng, không bị ngắt chương trình.")

# ---------- Mở rộng 2: đo tốc độ ----------
kq_do = im_lang(tv5_mo_rong_2_do_toc_do, 5000)
assert kq_do["so_bo_ba_trong_store"] == 5000 and kq_do["so_ket_qua"] == 100
print(f"Đo tốc độ {kq_do['so_bo_ba']} bộ ba: nạp bằng add {kq_do['thoi_gian_nap_ms']:.2f} ms, "
      f"nạp bằng extend {kq_do['thoi_gian_nap_lo_ms']:.2f} ms.")
print(f"Truy vấn SPARQL: lần đầu {kq_do['thoi_gian_truy_van_ms']:.2f} ms, "
      f"trung bình {kq_do['so_lan_lap']} lần {kq_do['thoi_gian_truy_van_tb_ms']:.2f} ms, "
      f"{kq_do['so_ket_qua']} kết quả.")

# ---------- Giao diện web: mở máy chủ tạm và gọi các API ----------
XuLyYeuCau.store = store
XuLyYeuCau.log_message = lambda self, *args: None  # không in log truy cập để đầu ra kiểm tra gọn
may_chu = ThreadingHTTPServer(("127.0.0.1", 0), XuLyYeuCau)
threading.Thread(target=may_chu.serve_forever, daemon=True).start()
goc = f"http://127.0.0.1:{may_chu.server_address[1]}"


def goi(duong_dan, noi_dung=None):
    yeu_cau = urllib.request.Request(goc + duong_dan)
    if noi_dung is not None:
        yeu_cau = urllib.request.Request(
            goc + duong_dan, data=json.dumps(noi_dung).encode("utf-8"),
            headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(yeu_cau) as phan_hoi:
            return phan_hoi.status, phan_hoi.read()
    except urllib.error.HTTPError as loi:
        return loi.code, loi.read()


ma, noi_dung = goi("/")
assert ma == 200 and "Oxigraph" in noi_dung.decode("utf-8")
for tep in ("/style.css", "/app.js"):
    assert goi(tep)[0] == 200
print("Máy chủ giao diện: ĐẠT, trang chủ, style.css và app.js đều tải được.")

ma, noi_dung = goi("/api/do-thi")
du_lieu = json.loads(noi_dung)
assert ma == 200 and du_lieu["thong_ke"]["so_bo_ba"] == 15 and len(du_lieu["dinh"]) == 15
assert du_lieu["thong_ke"]["so_thuc_the"] == 12 and du_lieu["thong_ke"]["so_literal"] == 3
print("API /api/do-thi: ĐẠT, 15 bộ ba, 15 đỉnh, 15 cạnh.")

ma, noi_dung = goi("/api/duong-di?tu=sv_an&den=gv_minh&vo_huong=1")
assert ma == 200 and json.loads(noi_dung)["tim_thay"]
print("API /api/duong-di: ĐẠT.")

ma, noi_dung = goi("/api/do-toc-do?so_bo_ba=1000")
assert ma == 200 and json.loads(noi_dung)["so_ket_qua"] == 20
assert goi("/api/do-toc-do?so_bo_ba=5")[0] == 400
print("API /api/do-toc-do: ĐẠT, giá trị ngoài khoảng cho phép bị từ chối.")

truy_van_select = """
SELECT ?ten WHERE {
    qlmh:sv_an qlmh:dang_ky_hoc ?mon .
    ?mon qlmh:ten_mon ?ten .
}
"""
ma, noi_dung = goi("/api/sparql", {"truy_van": truy_van_select})
phan_hoi = json.loads(noi_dung)
assert ma == 200 and phan_hoi["kieu"] == "select"
assert phan_hoi["cac_dong"][0][0]["gia_tri"] == "Lý thuyết đồ thị"
ma, noi_dung = goi("/api/sparql", {"truy_van": "ASK {\n  qlmh:sv_an qlmh:dang_ky_hoc qlmh:mon_ltdt .\n}"})
phan_hoi = json.loads(noi_dung)
assert ma == 200 and phan_hoi["kieu"] == "ask" and phan_hoi["gia_tri"] is True
assert goi("/api/sparql", {"truy_van": "KHÔNG PHẢI SPARQL"})[0] == 400
assert goi("/api/sparql", {"truy_van": ""})[0] == 400
print("API /api/sparql: ĐẠT, SELECT trả về Lý thuyết đồ thị, ASK trả về True, câu sai bị báo lỗi.")

assert goi("/khong_ton_tai")[0] == 404
assert goi("/main.py")[0] == 404
print("Bảo mật cục bộ: ĐẠT, file ngoài danh sách cho phép không tải được qua giao diện.")

may_chu.shutdown()
print("KẾT QUẢ: Tất cả kiểm tra TV5 đều đạt.")
