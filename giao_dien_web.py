"""Máy chủ giao diện web tương tác cho đồ án Oxigraph.

Chạy bằng lệnh:  python giao_dien_web.py
Sau đó mở trình duyệt tại địa chỉ in ra trên màn hình (mặc định http://127.0.0.1:8000).

File này chỉ dùng thư viện chuẩn của Python để làm máy chủ cục bộ (TV3 thiết kế giao diện
và kết nối máy chủ), kết nối trực tiếp dữ liệu Store cùng toàn bộ thuật toán mở rộng của TV5
trong main.py (SPARQL CONSTRUCT, SPARQL Update, RDF-star, Named Graphs, Dijkstra, RocksDB, W3C RDF).
Hỗ trợ đọc tệp tĩnh từ thư mục giao_dien/ hoặc đọc trực tiếp cùng cấp khi giải nén phẳng.
"""

import argparse
import contextlib
import io
import json
import os
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from pyoxigraph import BlankNode, DefaultGraph, Literal, Store, Triple

from main import (
    BASE_URI,
    NHOM_DINH,
    bo_tri_phan_tang,
    dung_do_thi,
    rut_gon_ten,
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

THU_MUC_GOC = os.path.dirname(os.path.abspath(__file__))
_THU_MUC_CON = os.path.join(THU_MUC_GOC, "giao_dien")
# Tự động hỗ trợ cả cấu trúc thư mục trên Git lẫn gói nén phẳng (không tạo folder) khi nộp bài
THU_MUC_GIAO_DIEN = _THU_MUC_CON if os.path.isdir(_THU_MUC_CON) else THU_MUC_GOC
THU_MUC_XUAT = os.path.join(THU_MUC_GOC, "xuat_do_thi")

FILE_TINH = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/index.html": ("index.html", "text/html; charset=utf-8"),
    "/style.css": ("style.css", "text/css; charset=utf-8"),
    "/app.js": ("app.js", "application/javascript; charset=utf-8"),
}
FILE_XUAT = {
    "/xuat/do_thi_mon_hoc.png": ("do_thi_mon_hoc.png", "image/png"),
    "/xuat/do_thi_mon_hoc.html": ("do_thi_mon_hoc.html", "text/html; charset=utf-8"),
}

SO_BO_BA_TOI_THIEU = 100
SO_BO_BA_TOI_DA = 200000
SO_DONG_TOI_DA = 500
KICH_THUOC_TOI_DA_YEU_CAU = 20000

khoa_do_toc_do = threading.Lock()
khoa_store = threading.Lock()


def chay_im_lang(ham, *args, **kwargs):
    """Chạy hàm của main.py nhưng không để các lệnh print làm rối cửa sổ dòng lệnh."""
    with contextlib.redirect_stdout(io.StringIO()):
        return ham(*args, **kwargs)


def chuyen_thanh_phan(thanh_phan):
    """Đổi một thành phần RDF sang dạng dữ liệu JSON dễ hiển thị."""
    if thanh_phan is None:
        return {"gia_tri": "", "loai": "trong"}
    ten_lop = type(thanh_phan).__name__
    if ten_lop == "Triple":
        s = rut_gon_ten(thanh_phan.subject.value)
        p = rut_gon_ten(thanh_phan.predicate.value)
        o = rut_gon_ten(thanh_phan.object.value)
        return {"gia_tri": f"<<{s} {p} {o}>>", "loai": "khac"}
    gia_tri = thanh_phan.value
    if ten_lop == "NamedNode":
        return {"gia_tri": rut_gon_ten(gia_tri), "loai": "iri", "day_du": gia_tri}
    if ten_lop == "Literal":
        return {"gia_tri": gia_tri, "loai": "literal"}
    return {"gia_tri": gia_tri, "loai": "khac"}


def _bang_trong_so_star(store):
    """Đọc bảng ánh xạ (chu_ngu, vi_ngu, tan_ngu) -> trọng số RDF-star trong Store."""
    ket_qua = {}
    truy_van = f"""
    PREFIX qlmh: <{BASE_URI}>
    SELECT ?s ?p ?o ?w WHERE {{
        {{ <<?s ?p ?o>> qlmh:trong_so ?w . }}
        UNION
        {{ GRAPH ?g {{ <<?s ?p ?o>> qlmh:trong_so ?w . }} }}
    }}
    """
    try:
        for dong in store.query(truy_van):
            khoa = (
                rut_gon_ten(dong["s"].value),
                rut_gon_ten(dong["p"].value),
                rut_gon_ten(dong["o"].value),
            )
            try:
                ket_qua[khoa] = float(dong["w"].value)
            except (TypeError, ValueError):
                pass
    except Exception:
        pass
    return ket_qua


def lay_du_lieu_do_thi(store, kem_suy_dien=False, che_do_du_lieu="goc"):
    """Dữ liệu đồ thị, vị trí bố trí, thống kê, Named Graphs, CONSTRUCT và Tô-pô cho giao diện."""
    do_thi = dung_do_thi(store, kem_suy_dien=kem_suy_dien)
    vi_tri = bo_tri_phan_tang(do_thi)
    canh_construct = tv5_suy_dien_construct(store)
    bang_w = _bang_trong_so_star(store)

    cac_dinh = []
    for dinh, du_lieu in do_thi.nodes(data=True):
        x, y = vi_tri[dinh]
        cac_dinh.append(
            {
                "id": dinh,
                "nhom": du_lieu["nhom"],
                "la_literal": du_lieu["la_literal"],
                "x": x,
                "y": y,
                "bac_ra": do_thi.out_degree(dinh),
                "bac_vao": do_thi.in_degree(dinh),
            }
        )
    cac_canh = [
        {
            "nguon": u,
            "dich": v,
            "quan_he": du_lieu["quan_he"],
            "nhan": du_lieu.get("label", du_lieu["quan_he"]),
            "trong_so": du_lieu.get("trong_so", 1.0),
            "co_trong_so_star": bool(du_lieu.get("co_trong_so_star", False)),
            "suy_dien": bool(du_lieu.get("suy_dien", False)),
            "do_thi_con": du_lieu.get("do_thi_con", "mac_dinh"),
            "cac_do_thi_con": du_lieu.get("cac_do_thi_con", ["mac_dinh"]),
        }
        for u, v, du_lieu in do_thi.edges(data=True)
    ]

    cac_nhom = []
    for ma_nhom, thong_tin in NHOM_DINH.items():
        so_luong = sum(1 for d in cac_dinh if d["nhom"] == ma_nhom)
        if so_luong:
            cac_nhom.append(
                {
                    "ma": ma_nhom,
                    "ten": thong_tin["ten"],
                    "mau": thong_tin["mau"],
                    "vien": thong_tin["vien"],
                    "so_luong": so_luong,
                }
            )

    cac_bo_ba = []
    for bo_ba in store:
        if isinstance(bo_ba.subject, BlankNode) or isinstance(bo_ba.object, (BlankNode, Triple)):
            continue
        s = rut_gon_ten(bo_ba.subject.value)
        p = rut_gon_ten(bo_ba.predicate.value)
        o = rut_gon_ten(bo_ba.object.value)
        ten_g = (
            "mac_dinh"
            if isinstance(bo_ba.graph_name, DefaultGraph)
            else rut_gon_ten(bo_ba.graph_name.value)
        )
        cac_bo_ba.append(
            {
                "chu_ngu": s,
                "vi_ngu": p,
                "tan_ngu": o,
                "tan_ngu_la_literal": isinstance(bo_ba.object, Literal),
                "do_thi_con": ten_g,
                "trong_so": bang_w.get((s, p, o)),
            }
        )

    named_graphs = sorted(rut_gon_ten(g.value) for g in store.named_graphs())
    so_literal = sum(1 for d in cac_dinh if d["la_literal"])
    so_canh_goc = sum(1 for c in cac_canh if not c["suy_dien"])
    return {
        "che_do_du_lieu": che_do_du_lieu,
        "kem_suy_dien": kem_suy_dien,
        "dinh": cac_dinh,
        "canh": cac_canh,
        "nhom": cac_nhom,
        "bo_ba": cac_bo_ba,
        "named_graphs": named_graphs,
        "canh_suy_dien": canh_construct,
        "topo": tv5_thu_tu_hoc_topo(store),
        "thong_ke": {
            "so_bo_ba": len(cac_bo_ba),
            "so_quad_tho": len(store),
            "so_dinh": len(cac_dinh),
            "so_canh": len(cac_canh),
            "so_canh_goc": so_canh_goc,
            "so_canh_suy_dien": len(canh_construct),
            "so_canh_star": len(bang_w),
            "so_named_graphs": len(named_graphs),
            "so_thuc_the": len(cac_dinh) - so_literal,
            "so_literal": so_literal,
            "so_loai_quan_he": len({b["vi_ngu"] for b in cac_bo_ba}),
        },
        "tien_to": BASE_URI,
    }


def chay_truy_van_sparql(store, van_ban):
    """Chạy một câu SELECT, ASK hoặc CONSTRUCT và trả về kết quả dạng bảng."""
    van_ban = (van_ban or "").strip()
    if not van_ban:
        raise ValueError("Câu truy vấn đang để trống.")
    if "qlmh:" in van_ban and "prefix qlmh" not in van_ban.lower():
        van_ban = f"PREFIX qlmh: <{BASE_URI}>\n" + van_ban

    bat_dau = time.perf_counter()
    ket_qua = store.query(van_ban)
    ten_lop = type(ket_qua).__name__

    if "Boolean" in ten_lop:
        phan_hoi = {"kieu": "ask", "gia_tri": bool(ket_qua)}
    elif hasattr(ket_qua, "variables"):
        cac_bien = [bien.value for bien in ket_qua.variables]
        cac_dong, bi_cat = [], False
        for dong in ket_qua:
            if len(cac_dong) >= SO_DONG_TOI_DA:
                bi_cat = True
                break
            cac_dong.append([chuyen_thanh_phan(dong[ten]) for ten in cac_bien])
        phan_hoi = {"kieu": "select", "cac_bien": cac_bien, "cac_dong": cac_dong, "bi_cat": bi_cat}
    else:
        cac_dong, bi_cat = [], False
        for bo_ba in ket_qua:
            if len(cac_dong) >= SO_DONG_TOI_DA:
                bi_cat = True
                break
            cac_dong.append(
                [
                    chuyen_thanh_phan(bo_ba.subject),
                    chuyen_thanh_phan(bo_ba.predicate),
                    chuyen_thanh_phan(bo_ba.object),
                ]
            )
        phan_hoi = {
            "kieu": "construct",
            "cac_bien": ["chu_ngu", "vi_ngu", "tan_ngu"],
            "cac_dong": cac_dong,
            "bi_cat": bi_cat,
        }

    phan_hoi["thoi_gian_ms"] = (time.perf_counter() - bat_dau) * 1000
    return phan_hoi


class XuLyYeuCau(BaseHTTPRequestHandler):
    """Xử lý các yêu cầu từ trình duyệt: file giao diện và các API JSON."""

    store = None
    che_do_du_lieu = "goc"
    server_version = "OxigraphWeb/1.0"

    def log_message(self, dinh_dang, *args):
        duong_dan = self.path.split("?")[0]
        if duong_dan.startswith("/api/"):
            print(f"  [{time.strftime('%H:%M:%S')}] {self.command} {duong_dan}")

    def gui_json(self, du_lieu, ma=200):
        noi_dung = json.dumps(du_lieu, ensure_ascii=False).encode("utf-8")
        self.send_response(ma)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(noi_dung)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(noi_dung)

    def gui_file(self, duong_dan_file, kieu_noi_dung):
        if not os.path.isfile(duong_dan_file):
            self.gui_json({"loi": "Không tìm thấy file yêu cầu."}, 404)
            return
        with open(duong_dan_file, "rb") as f:
            noi_dung = f.read()
        self.send_response(200)
        self.send_header("Content-Type", kieu_noi_dung)
        self.send_header("Content-Length", str(len(noi_dung)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(noi_dung)

    # ---------- GET ----------
    def do_GET(self):
        duong_dan = urlparse(self.path)
        tham_so = parse_qs(duong_dan.query)
        ten = duong_dan.path

        if ten in FILE_TINH:
            ten_file, kieu = FILE_TINH[ten]
            self.gui_file(os.path.join(THU_MUC_GIAO_DIEN, ten_file), kieu)
        elif ten in FILE_XUAT:
            ten_file, kieu = FILE_XUAT[ten]
            self.gui_file(os.path.join(THU_MUC_XUAT, ten_file), kieu)
        elif ten == "/api/do-thi":
            kem_suy_dien = (tham_so.get("suy_dien") or ["0"])[0] == "1"
            with khoa_store:
                du_lieu = lay_du_lieu_do_thi(self.store, kem_suy_dien, self.che_do_du_lieu)
            self.gui_json(du_lieu)
        elif ten == "/api/duong-di":
            self.xu_ly_duong_di(tham_so)
        elif ten == "/api/do-toc-do":
            self.xu_ly_do_toc_do(tham_so)
        elif ten == "/api/xuat-rdf":
            dinh_dang = (tham_so.get("dinh_dang") or ["turtle"])[0]
            try:
                with khoa_store:
                    kq = tv5_xuat_dinh_dang_rdf(self.store, dinh_dang)
                self.gui_json(kq)
            except Exception as loi:
                self.gui_json({"loi": str(loi)}, 400)
        else:
            self.gui_json({"loi": "Đường dẫn không tồn tại."}, 404)

    # ---------- POST ----------
    def do_POST(self):
        ten = urlparse(self.path).path
        try:
            do_dai = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            do_dai = 0
        if do_dai > KICH_THUOC_TOI_DA_YEU_CAU:
            self.gui_json({"loi": "Yêu cầu quá lớn."}, 413)
            return
        try:
            noi_dung = json.loads(self.rfile.read(do_dai) or b"{}")
        except json.JSONDecodeError:
            self.gui_json({"loi": "Dữ liệu gửi lên không phải JSON hợp lệ."}, 400)
            return

        if ten == "/api/sparql":
            try:
                with khoa_store:
                    kq = chay_truy_van_sparql(self.store, noi_dung.get("truy_van"))
                self.gui_json(kq)
            except Exception as loi:
                self.gui_json({"loi": str(loi)}, 400)
        elif ten == "/api/che-do-du-lieu":
            che_do = (noi_dung.get("che_do") or "goc").strip().lower()
            kem_suy_dien = bool(noi_dung.get("suy_dien", False))
            if che_do not in ("goc", "mo_rong"):
                self.gui_json({"loi": "Chế độ dữ liệu chỉ nhận 'goc' hoặc 'mo_rong'."}, 400)
                return
            with khoa_store:
                if che_do == "mo_rong":
                    XuLyYeuCau.store = tv5_nap_du_lieu_mo_rong(Store())
                else:
                    XuLyYeuCau.store = chay_im_lang(tv2_nap_du_lieu, Store())
                XuLyYeuCau.che_do_du_lieu = che_do
                du_lieu = lay_du_lieu_do_thi(XuLyYeuCau.store, kem_suy_dien, XuLyYeuCau.che_do_du_lieu)
            self.gui_json(du_lieu)
        elif ten == "/api/cap-nhat-bo-ba":
            kem_suy_dien = bool(noi_dung.get("suy_dien", False))
            try:
                with khoa_store:
                    tv5_cap_nhat_bo_ba(
                        XuLyYeuCau.store,
                        noi_dung.get("hanh_dong"),
                        noi_dung.get("chu_ngu"),
                        noi_dung.get("vi_ngu"),
                        noi_dung.get("tan_ngu"),
                        bool(noi_dung.get("la_literal", False)),
                        noi_dung.get("trong_so"),
                        noi_dung.get("do_thi_con"),
                    )
                    du_lieu = lay_du_lieu_do_thi(
                        XuLyYeuCau.store, kem_suy_dien, XuLyYeuCau.che_do_du_lieu
                    )
                self.gui_json(du_lieu)
            except Exception as loi:
                self.gui_json({"loi": str(loi)}, 400)
        elif ten == "/api/xuat-do-thi":
            try:
                with khoa_store:
                    chay_im_lang(tv5_mo_rong_1_ve_do_thi, self.store, THU_MUC_XUAT)
                self.gui_json(
                    {"anh": "/xuat/do_thi_mon_hoc.png", "html": "/xuat/do_thi_mon_hoc.html"}
                )
            except Exception as loi:
                self.gui_json({"loi": f"Không xuất được đồ thị: {loi}"}, 500)
        else:
            self.gui_json({"loi": "Đường dẫn không tồn tại."}, 404)

    # ---------- API riêng ----------
    def xu_ly_duong_di(self, tham_so):
        dinh_dau = (tham_so.get("tu") or [""])[0]
        dinh_cuoi = (tham_so.get("den") or [""])[0]
        vo_huong = (tham_so.get("vo_huong") or ["0"])[0] == "1"
        thuat_toan = (tham_so.get("thuat_toan") or ["bfs"])[0]
        if not dinh_dau or not dinh_cuoi:
            self.gui_json({"loi": "Cần chọn đủ đỉnh bắt đầu và đỉnh kết thúc."}, 400)
            return
        with khoa_store:
            ket_qua = chay_im_lang(
                tv5_mo_rong_3_duong_di_ngan_nhat,
                self.store,
                dinh_dau,
                dinh_cuoi,
                vo_huong,
                thuat_toan,
            )
        self.gui_json(ket_qua)

    def xu_ly_do_toc_do(self, tham_so):
        try:
            so_bo_ba = int((tham_so.get("so_bo_ba") or ["5000"])[0])
        except ValueError:
            self.gui_json({"loi": "Số bộ ba phải là một số nguyên."}, 400)
            return
        if not SO_BO_BA_TOI_THIEU <= so_bo_ba <= SO_BO_BA_TOI_DA:
            self.gui_json(
                {"loi": f"Số bộ ba phải nằm trong khoảng {SO_BO_BA_TOI_THIEU} đến {SO_BO_BA_TOI_DA}."},
                400,
            )
            return
        kiem_tra_rocksdb = (tham_so.get("rocksdb") or ["1"])[0] != "0"
        with khoa_do_toc_do:
            self.gui_json(
                chay_im_lang(tv5_mo_rong_2_do_toc_do, so_bo_ba, kiem_tra_rocksdb=kiem_tra_rocksdb)
            )


def khoi_dong_may_chu(cong, mo_trinh_duyet):
    """Mở máy chủ ở cổng được chọn, nếu cổng bận thì thử cổng kế tiếp."""
    print("=" * 60)
    print("GIAO DIỆN WEB OXIGRAPH: KHỞI ĐỘNG MÁY CHỦ CỤC BỘ")
    print("=" * 60)
    store = tv2_nap_du_lieu(Store())
    XuLyYeuCau.store = store
    XuLyYeuCau.che_do_du_lieu = "goc"

    may_chu = None
    for cong_thu in range(cong, cong + 10):
        try:
            may_chu = ThreadingHTTPServer(("127.0.0.1", cong_thu), XuLyYeuCau)
            break
        except OSError:
            print(f"Cổng {cong_thu} đang bận, thử cổng kế tiếp...")
    if may_chu is None:
        raise SystemExit(
            "Không mở được cổng nào từ {} đến {}. Hãy thử --cong với số khác.".format(cong, cong + 9)
        )

    dia_chi = f"http://127.0.0.1:{may_chu.server_address[1]}"
    print(f"\nGiao diện đã sẵn sàng tại: {dia_chi}")
    print("Nhấn Ctrl+C trong cửa sổ này để dừng.\n")
    if mo_trinh_duyet:
        threading.Timer(0.8, lambda: webbrowser.open(dia_chi)).start()
    try:
        may_chu.serve_forever()
    except KeyboardInterrupt:
        print("\nĐã dừng máy chủ giao diện.")
    finally:
        may_chu.server_close()


def main():
    bo_doc = argparse.ArgumentParser(description="Giao diện web tương tác cho đồ án Oxigraph")
    bo_doc.add_argument("--cong", type=int, default=8000, help="cổng mở giao diện (mặc định 8000)")
    bo_doc.add_argument(
        "--khong-mo-trinh-duyet", action="store_true", help="không tự mở trình duyệt khi khởi động"
    )
    tham_so = bo_doc.parse_args()
    khoi_dong_may_chu(tham_so.cong, not tham_so.khong_mo_trinh_duyet)


if __name__ == "__main__":
    main()
