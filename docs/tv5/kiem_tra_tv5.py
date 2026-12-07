"""Kiểm tra phần TV5: trực quan hóa + CONSTRUCT + W3C RDF, đo tốc độ Rust/POSG/RocksDB,
đường đi ngắn nhất BFS vs Dijkstra (RDF-star) + sắp xếp Tô-pô và các API giao diện web.

Chạy từ thư mục gốc dự án:
    python docs/tv5/kiem_tra_tv5.py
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

from pyoxigraph import Store

THU_MUC_TV5 = os.path.dirname(os.path.abspath(__file__))
THU_MUC_GOC = os.path.dirname(os.path.dirname(THU_MUC_TV5))
sys.path.insert(0, THU_MUC_GOC)
os.chdir(THU_MUC_GOC)

from main import (  # noqa: E402
    NHOM_DINH,
    bo_tri_phan_tang,
    dung_do_thi,
    tv2_nap_du_lieu,
    tv5_cap_nhat_bo_ba,
    tv5_mo_rong_1_ve_do_thi,
    tv5_mo_rong_2_do_toc_do,
    tv5_mo_rong_3_duong_di_ngan_nhat,
    tv5_nap_du_lieu_mo_rong,
    tv5_suy_dien_construct,
    tv5_thu_tu_hoc_topo,
    tv5_xuat_dinh_dang_rdf,
)
from giao_dien_web import XuLyYeuCau  # noqa: E402


def im_lang(ham, *args, **kwargs):
    """Chạy hàm của main.py nhưng không in các dòng thông báo của nó."""
    with contextlib.redirect_stdout(io.StringIO()):
        return ham(*args, **kwargs)


print("=" * 68)
print("PHẦN TV5: ĐỒ THỊ, CONSTRUCT, RDF-STAR, ROCKSDB, ĐƯỜNG ĐI & WEB API")
print("=" * 68)

store = im_lang(tv2_nap_du_lieu)
assert len(store) == 15

# ---------- Mở rộng 1: dựng đồ thị, suy diễn CONSTRUCT, xuất W3C & vẽ ảnh ----------
do_thi = dung_do_thi(store)
assert do_thi.number_of_nodes() == 15 and do_thi.number_of_edges() == 15
so_theo_nhom = {m: sum(1 for _, d in do_thi.nodes(data=True) if d["nhom"] == m) for m in NHOM_DINH}
assert so_theo_nhom["sinh_vien"] == 3 and so_theo_nhom["giang_vien"] == 2 and so_theo_nhom["mon_hoc"] == 3
assert so_theo_nhom["khoa"] == 1 and so_theo_nhom["hoc_ky"] == 1 and so_theo_nhom["phong_hoc"] == 2
assert so_theo_nhom["literal"] == 3 and so_theo_nhom["khac"] == 0
print(f"Đồ thị gốc: {do_thi.number_of_nodes()} đỉnh, {do_thi.number_of_edges()} cạnh.")
print("Số đỉnh theo nhóm: " + ", ".join(f"{NHOM_DINH[m]['ten']} {n}" for m, n in so_theo_nhom.items() if n))

canh_suy_dien = tv5_suy_dien_construct(store)
assert len(canh_suy_dien) == 7 and len(store) == 15
do_thi_suy_dien = dung_do_thi(store, kem_suy_dien=True)
assert do_thi_suy_dien.number_of_edges() == 22
print(f"Suy diễn SPARQL CONSTRUCT: ĐẠT, phát hiện {len(canh_suy_dien)} cạnh ẩn (tổng 22 cạnh, Store gốc giữ nguyên 15 bộ ba).")

for dinh_dang in ("turtle", "trig", "ntriples", "nquads", "jsonld"):
    xuat = tv5_xuat_dinh_dang_rdf(store, dinh_dang)
    assert len(xuat["noi_dung"]) > 100
print("Xuất chuẩn W3C (Turtle, TriG, N-Triples, N-Quads, JSON-LD): ĐẠT.")

vi_tri = bo_tri_phan_tang(do_thi)
assert set(vi_tri) == set(do_thi.nodes)
assert all(0 <= x <= 1 and 0 <= y <= 1 for x, y in vi_tri.values())
print("Bố trí phân tầng: ĐẠT, mọi đỉnh đều có tọa độ hợp lệ.")

im_lang(tv5_mo_rong_1_ve_do_thi, store, THU_MUC_TV5)
duong_dan_anh = os.path.join(THU_MUC_TV5, "do_thi_mon_hoc.png")
duong_dan_html = os.path.join(THU_MUC_TV5, "do_thi_mon_hoc.html")
assert os.path.getsize(duong_dan_anh) > 10_000 and os.path.getsize(duong_dan_html) > 0
print("Xuất ảnh PNG và HTML: ĐẠT (docs/tv5/do_thi_mon_hoc.png).")

# ---------- Mở rộng 3: BFS, Dijkstra (RDF-star), Named Graphs, Tô-pô & SPARQL Update ----------
kq = im_lang(tv5_mo_rong_3_duong_di_ngan_nhat, store)
assert kq["tim_thay"] and kq["duong_di"] == ["sv_an", "mon_ltdt", "Lý thuyết đồ thị"]
print("Đường đi mặc định (15 bộ ba): " + " => ".join(kq["duong_di"]) + f" ({len(kq['cac_buoc'])} bước).")

kq = im_lang(tv5_mo_rong_3_duong_di_ngan_nhat, store, "sv_an", "gv_minh")
assert not kq["tim_thay"]
kq = im_lang(tv5_mo_rong_3_duong_di_ngan_nhat, store, "sv_an", "gv_minh", True)
assert kq["tim_thay"] and len(kq["cac_buoc"]) == 2 and kq["cac_buoc"][1]["xuoi_chieu"] is False
print("Có hướng sv_an -> gv_minh: không có đường. Vô hướng: 2 bước, bước 2 đi ngược chiều cạnh.")

kq = im_lang(tv5_mo_rong_3_duong_di_ngan_nhat, store, "sv_an", "khong_ton_tai")
assert not kq["tim_thay"] and "Không tìm thấy đỉnh" in kq["thong_bao"]
print("Đỉnh không tồn tại: báo lỗi rõ ràng, không bị ngắt chương trình.")

store_mr = tv5_nap_du_lieu_mo_rong(Store())
assert len(list(store_mr.named_graphs())) == 2
kq_bfs = im_lang(
    tv5_mo_rong_3_duong_di_ngan_nhat,
    store_mr,
    "mon_nhap_mon_lt",
    "mon_do_an_tot_nghiep",
    False,
    "bfs",
)
kq_dij = im_lang(
    tv5_mo_rong_3_duong_di_ngan_nhat,
    store_mr,
    "mon_nhap_mon_lt",
    "mon_do_an_tot_nghiep",
    False,
    "dijkstra",
)
assert kq_bfs["tim_thay"] and len(kq_bfs["cac_buoc"]) == 2 and kq_bfs["tong_trong_so"] == 10.0
assert kq_dij["tim_thay"] and len(kq_dij["cac_buoc"]) == 3 and kq_dij["tong_trong_so"] == 7.0
print(
    f"So sánh BFS vs Dijkstra trên trọng số RDF-star: ĐẠT "
    f"(BFS {len(kq_bfs['cac_buoc'])} bước / w={kq_bfs['tong_trong_so']:.1f} vs "
    f"Dijkstra {len(kq_dij['cac_buoc'])} bước / w={kq_dij['tong_trong_so']:.1f})."
)

topo = tv5_thu_tu_hoc_topo(store_mr)
assert topo["co_tien_quyet"] and topo["hop_le_dag"] and len(topo["cac_chang"]) == 4
tv5_cap_nhat_bo_ba(store_mr, "them", "mon_do_an_tot_nghiep", "tien_quyet", "mon_nhap_mon_lt")
topo_loi = tv5_thu_tu_hoc_topo(store_mr)
assert not topo_loi["hop_le_dag"] and len(topo_loi["chu_trinh"]) >= 2
tv5_cap_nhat_bo_ba(store_mr, "xoa", "mon_do_an_tot_nghiep", "tien_quyet", "mon_nhap_mon_lt")
assert tv5_thu_tu_hoc_topo(store_mr)["hop_le_dag"]
print("Sắp xếp Tô-pô 4 chặng & phát hiện chu trình qua SPARQL Update: ĐẠT.")

# ---------- Mở rộng 2: đo tốc độ add / extend / bulk_extend / POSG / RocksDB ----------
kq_do = im_lang(tv5_mo_rong_2_do_toc_do, 5000, kiem_tra_rocksdb=True)
assert kq_do["so_bo_ba_trong_store"] == 5000 and kq_do["so_ket_qua"] == 100
assert kq_do["so_ket_qua_pattern"] == 100
assert kq_do["rocksdb"]["ho_tro"] and kq_do["rocksdb"]["bao_toan_100"] and kq_do["rocksdb"]["so_tep_sst"] >= 1
print(
    f"Đo tốc độ {kq_do['so_bo_ba']} bộ ba: add {kq_do['thoi_gian_nap_ms']:.2f} ms, "
    f"extend {kq_do['thoi_gian_nap_lo_ms']:.2f} ms, "
    f"bulk_extend {kq_do['thoi_gian_bulk_extend_ms']:.2f} ms."
)
print(
    f"Truy vấn SPARQL TB: {kq_do['thoi_gian_truy_van_tb_ms']:.2f} ms vs "
    f"Chỉ mục POSG (quads_for_pattern) TB: {kq_do['thoi_gian_pattern_tb_ms']:.4f} ms "
    f"({kq_do['so_ket_qua']} kết quả)."
)
print(
    f"RocksDB trên đĩa: ghi & flush {kq_do['rocksdb']['ghi_dia_ms']:.2f} ms, "
    f"mở read_only {kq_do['rocksdb']['mo_lai_ms']:.2f} ms, "
    f"{kq_do['rocksdb']['so_tep_sst']} tệp .sst ({kq_do['rocksdb']['dung_luong_kb']} KB), bảo toàn 100%."
)

# ---------- Giao diện web: mở máy chủ tạm và gọi đầy đủ các API ----------
XuLyYeuCau.store = store
XuLyYeuCau.che_do_du_lieu = "goc"
XuLyYeuCau.log_message = lambda self, *args: None
may_chu = ThreadingHTTPServer(("127.0.0.1", 0), XuLyYeuCau)
threading.Thread(target=may_chu.serve_forever, daemon=True).start()
goc = f"http://127.0.0.1:{may_chu.server_address[1]}"


def goi(duong_dan, noi_dung=None):
    yeu_cau = urllib.request.Request(goc + duong_dan)
    if noi_dung is not None:
        yeu_cau = urllib.request.Request(
            goc + duong_dan,
            data=json.dumps(noi_dung).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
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
ma_sd, noi_dung_sd = goi("/api/do-thi?suy_dien=1")
du_lieu_sd = json.loads(noi_dung_sd)
assert ma_sd == 200 and du_lieu_sd["thong_ke"]["so_canh"] == 22 and du_lieu_sd["thong_ke"]["so_canh_suy_dien"] == 7
print("API /api/do-thi (gốc & suy_dien=1): ĐẠT, 15 bộ ba, 15 cạnh gốc + 7 cạnh CONSTRUCT.")

ma, noi_dung = goi("/api/duong-di?tu=sv_an&den=gv_minh&vo_huong=1")
assert ma == 200 and json.loads(noi_dung)["tim_thay"]
print("API /api/duong-di: ĐẠT.")

ma, noi_dung = goi("/api/do-toc-do?so_bo_ba=1000")
kq_api_do = json.loads(noi_dung)
assert ma == 200 and kq_api_do["so_ket_qua"] == 20 and kq_api_do["rocksdb"]["bao_toan_100"]
assert goi("/api/do-toc-do?so_bo_ba=5")[0] == 400
print("API /api/do-toc-do: ĐẠT, bao gồm bulk_extend, POSG và RocksDB.")

for dd in ("turtle", "trig", "jsonld"):
    ma_x, nd_x = goi(f"/api/xuat-rdf?dinh_dang={dd}")
    assert ma_x == 200 and len(json.loads(nd_x)["noi_dung"]) > 80
assert goi("/api/xuat-rdf?dinh_dang=sai")[0] == 400
print("API /api/xuat-rdf: ĐẠT.")

ma_mr, nd_mr = goi("/api/che-do-du-lieu", {"che_do": "mo_rong", "suy_dien": False})
dl_mr = json.loads(nd_mr)
assert ma_mr == 200 and dl_mr["thong_ke"]["so_named_graphs"] == 2 and dl_mr["thong_ke"]["so_canh_star"] == 7
ma_dij, nd_dij = goi("/api/duong-di?tu=mon_nhap_mon_lt&den=mon_do_an_tot_nghiep&thuat_toan=dijkstra")
assert ma_dij == 200 and json.loads(nd_dij)["tong_trong_so"] == 7.0

ma_up, nd_up = goi(
    "/api/cap-nhat-bo-ba",
    {
        "hanh_dong": "them",
        "chu_ngu": "sv_chi",
        "vi_ngu": "dang_ky_hoc",
        "tan_ngu": "mon_ltdt",
        "do_thi_con": "hk2_2026",
    },
)
assert ma_up == 200
ma_goc, nd_goc = goi("/api/che-do-du-lieu", {"che_do": "goc"})
assert ma_goc == 200 and json.loads(nd_goc)["thong_ke"]["so_bo_ba"] == 15
print("API /api/che-do-du-lieu & /api/cap-nhat-bo-ba (SPARQL Update sống): ĐẠT.")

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
ma_c, nd_c = goi(
    "/api/sparql",
    {"truy_van": "CONSTRUCT { ?sv qlmh:hoc_tai_khoa ?k } WHERE { ?sv qlmh:dang_ky_hoc ?m . ?m qlmh:thuoc_khoa ?k }"},
)
phan_hoi_c = json.loads(nd_c)
assert ma_c == 200 and phan_hoi_c["kieu"] == "construct" and len(phan_hoi_c["cac_dong"]) == 3
assert goi("/api/sparql", {"truy_van": "KHÔNG PHẢI SPARQL"})[0] == 400
assert goi("/api/sparql", {"truy_van": ""})[0] == 400
print("API /api/sparql: ĐẠT, SELECT, ASK và CONSTRUCT đều chạy chính xác, câu sai bị báo lỗi.")

assert goi("/khong_ton_tai")[0] == 404
assert goi("/main.py")[0] == 404
print("Bảo mật cục bộ: ĐẠT, file ngoài danh sách cho phép không tải được qua giao diện.")

may_chu.shutdown()
print("KẾT QUẢ: Tất cả kiểm tra TV5 đều đạt.")
