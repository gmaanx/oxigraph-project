import io
import os
import shutil
import sys
import tempfile
import textwrap
import time
import pyoxigraph
from pyoxigraph import (
    BlankNode,
    DefaultGraph,
    Literal,
    NamedNode,
    Quad,
    RdfFormat,
    Store,
    Triple,
    serialize,
)
import networkx as nx
import matplotlib

# Dùng backend Agg để vẽ và lưu file ảnh ổn định trên mọi hệ điều hành
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from pyvis.network import Network

# Cấu hình hiển thị tiếng Việt có dấu trên cửa sổ dòng lệnh Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# Tiền tố đường dẫn dùng chung cho toàn bộ dữ liệu đồ thị của nhóm
BASE_URI = "http://ueh.edu.vn/qlmh/"


def rut_gon_ten(chuoi):
    """Cắt bỏ phần tiền tố BASE_URI để tên đỉnh và tên cạnh ngắn gọn hơn."""
    if chuoi.startswith(BASE_URI):
        return chuoi[len(BASE_URI):]
    return chuoi


# Bảng nhóm đỉnh dùng chung cho ảnh PNG, trang HTML pyvis và giao diện web tương tác.
# "tien_to" nhận diện nhóm theo tên định danh, "tang" là cột bố trí từ trái sang phải,
# "mau" là màu nền nhạt, "vien" là màu viền đậm hơn cùng tông để đồ thị hài hòa.
NHOM_DINH = {
    "sinh_vien": {"ten": "Sinh viên", "tien_to": "sv_", "tang": 0, "mau": "#DCE9F5", "vien": "#4F81B0"},
    "giang_vien": {"ten": "Giảng viên", "tien_to": "gv_", "tang": 0, "mau": "#DDEFE7", "vien": "#4E9A7C"},
    "mon_hoc": {"ten": "Môn học", "tien_to": "mon_", "tang": 1, "mau": "#F8EBD0", "vien": "#C08A2B"},
    "khoa": {"ten": "Khoa", "tien_to": "khoa_", "tang": 2, "mau": "#E6E1F3", "vien": "#7A6BB0"},
    "hoc_ky": {"ten": "Học kỳ", "tien_to": "hk", "tang": 2, "mau": "#F2E3DA", "vien": "#A9745A"},
    "phong_hoc": {"ten": "Phòng học", "tien_to": "phong_", "tang": 2, "mau": "#E3E7EC", "vien": "#6B7A8C"},
    "literal": {"ten": "Giá trị Literal", "tien_to": None, "tang": 2, "mau": "#FFFFFF", "vien": "#98A2B3"},
    "khac": {"ten": "Khác", "tien_to": None, "tang": 2, "mau": "#EEF0F3", "vien": "#98A2B3"},
}
MAU_CANH = "#9AA5B1"
MAU_NHAN_CANH = "#B4463C"


def phan_loai_dinh(ten, la_literal=False):
    """Trả về mã nhóm của đỉnh dựa trên kiểu Literal hoặc tiền tố tên định danh."""
    if la_literal:
        return "literal"
    for ma_nhom, thong_tin in NHOM_DINH.items():
        tien_to = thong_tin["tien_to"]
        if tien_to and ten.startswith(tien_to):
            return ma_nhom
    return "khac"


def dung_do_thi(store, kem_suy_dien=False):
    """Trích bộ ba trong Store sang nx.DiGraph kèm nhóm đỉnh, đồ thị con (Named Graph) và trọng số RDF-star."""
    do_thi = nx.DiGraph()
    for bo_ba in store:
        # Bỏ qua các bộ ba nội bộ rdf:reifies sinh bởi chú thích trọng số cạnh RDF-star (RDF 1.2)
        if isinstance(bo_ba.subject, BlankNode) or isinstance(bo_ba.object, (BlankNode, Triple)):
            continue
        chu_ngu = rut_gon_ten(bo_ba.subject.value)
        vi_ngu = rut_gon_ten(bo_ba.predicate.value)
        tan_ngu = rut_gon_ten(bo_ba.object.value)
        la_literal = isinstance(bo_ba.object, Literal)
        ten_do_thi_con = (
            "mac_dinh"
            if isinstance(bo_ba.graph_name, DefaultGraph)
            else rut_gon_ten(bo_ba.graph_name.value)
        )
        do_thi.add_node(chu_ngu, nhom=phan_loai_dinh(chu_ngu), la_literal=False)
        do_thi.add_node(tan_ngu, nhom=phan_loai_dinh(tan_ngu, la_literal), la_literal=la_literal)
        if do_thi.has_edge(chu_ngu, tan_ngu):
            # Hai quan hệ khác nhau trên cùng một cặp đỉnh được gộp lại để không bị ghi đè
            du_lieu_cu = do_thi[chu_ngu][tan_ngu]
            cac_quan_he = du_lieu_cu["quan_he"].split(" / ")
            if vi_ngu not in cac_quan_he:
                cac_quan_he.append(vi_ngu)
            vi_ngu_gop = " / ".join(cac_quan_he)
            ds_dt = du_lieu_cu.get("cac_do_thi_con", ["mac_dinh"])
            if ten_do_thi_con not in ds_dt:
                ds_dt.append(ten_do_thi_con)
            du_lieu_cu.update(label=vi_ngu_gop, quan_he=vi_ngu_gop, cac_do_thi_con=ds_dt)
        else:
            do_thi.add_edge(
                chu_ngu,
                tan_ngu,
                label=vi_ngu,
                quan_he=vi_ngu,
                trong_so=1.0,
                co_trong_so_star=False,
                suy_dien=False,
                do_thi_con=ten_do_thi_con,
                cac_do_thi_con=[ten_do_thi_con],
            )

    # Đọc trọng số gắn trực tiếp trên cạnh bằng chuẩn RDF-star (RDF 1.2) trong Oxigraph
    truy_van_star = f"""
    PREFIX qlmh: <{BASE_URI}>
    SELECT ?s ?p ?o ?w WHERE {{
        {{ <<?s ?p ?o>> qlmh:trong_so ?w . }}
        UNION
        {{ GRAPH ?g {{ <<?s ?p ?o>> qlmh:trong_so ?w . }} }}
    }}
    """
    try:
        for dong in store.query(truy_van_star):
            u = rut_gon_ten(dong["s"].value)
            v = rut_gon_ten(dong["o"].value)
            if do_thi.has_edge(u, v):
                try:
                    gia_tri_w = float(dong["w"].value)
                except (TypeError, ValueError):
                    continue
                do_thi[u][v]["trong_so"] = gia_tri_w
                do_thi[u][v]["co_trong_so_star"] = True
                quan_he_goc = do_thi[u][v]["quan_he"]
                w_gon = int(gia_tri_w) if gia_tri_w.is_integer() else round(gia_tri_w, 2)
                do_thi[u][v]["label"] = f"{quan_he_goc} ({w_gon})"
    except Exception:
        pass

    # Tùy chọn gộp thêm các cạnh suy diễn từ SPARQL CONSTRUCT
    if kem_suy_dien:
        for c in tv5_suy_dien_construct(store):
            u, v, qh = c["nguon"], c["dich"], c["quan_he"]
            if u in do_thi and v in do_thi and not do_thi.has_edge(u, v):
                do_thi.add_edge(
                    u,
                    v,
                    label=qh,
                    quan_he=qh,
                    trong_so=1.0,
                    co_trong_so_star=False,
                    suy_dien=True,
                    do_thi_con="suy_dien",
                    cac_do_thi_con=["suy_dien"],
                )
    return do_thi


def bo_tri_phan_tang(do_thi):
    """Bố trí đỉnh theo cột: sinh viên và giảng viên, môn học, rồi các đỉnh còn lại.

    Thứ tự đỉnh trong mỗi cột được chọn để số cạnh cắt nhau là ít nhất có thể: quét qua lại giữa các
    cột theo vị trí trung bình của đỉnh kề, sau đó hoán đổi các cặp đỉnh liền nhau nếu giảm được số cắt.
    Trả về dict đỉnh -> (x, y) với x và y nằm trong đoạn từ 0 đến 1, y = 0 là hàng trên cùng.
    """
    cac_cot = {}
    for dinh, du_lieu in do_thi.nodes(data=True):
        tang = NHOM_DINH[du_lieu["nhom"]]["tang"]
        cac_cot.setdefault(tang, []).append(dinh)
    cac_tang = sorted(cac_cot)

    thu_tu_nhom = list(NHOM_DINH)
    for danh_sach in cac_cot.values():
        danh_sach.sort(key=lambda d: (thu_tu_nhom.index(do_thi.nodes[d]["nhom"]), d))

    def vi_tri_chi_so(cot):
        return {dinh: chi_so for danh_sach in cot.values() for chi_so, dinh in enumerate(danh_sach)}

    def dem_cat_nhau(cot):
        chi_so = vi_tri_chi_so(cot)
        tang_cua = {dinh: tang for tang, danh_sach in cot.items() for dinh in danh_sach}
        cac_canh = [(u, v) for u, v in do_thi.edges() if tang_cua[u] != tang_cua[v]]
        tong = 0
        for i, (a, b) in enumerate(cac_canh):
            for c, d in cac_canh[i + 1:]:
                if {tang_cua[a], tang_cua[b]} != {tang_cua[c], tang_cua[d]}:
                    continue
                if tang_cua[a] != tang_cua[c]:
                    c, d = d, c
                if (chi_so[a] - chi_so[c]) * (chi_so[b] - chi_so[d]) < 0:
                    tong += 1
        return tong

    def quet(cot, cac_tang_quet, huong):
        chi_so = vi_tri_chi_so(cot)
        for tang in cac_tang_quet:
            def trong_tam(dinh):
                dinh_ke = set(do_thi.predecessors(dinh)) | set(do_thi.successors(dinh))
                gia_tri = [chi_so[k] / max(1, len(cot[tang_cua_dinh[k]]) - 1)
                           for k in dinh_ke if (tang_cua_dinh[k] - tang) * huong < 0]
                return sum(gia_tri) / len(gia_tri) if gia_tri else chi_so[dinh] / max(1, len(cot[tang]) - 1)

            cot[tang].sort(key=lambda d: (trong_tam(d), d))
            chi_so = vi_tri_chi_so(cot)

    tang_cua_dinh = {dinh: tang for tang, danh_sach in cac_cot.items() for dinh in danh_sach}
    tot_nhat = {tang: list(ds) for tang, ds in cac_cot.items()}
    so_cat_tot_nhat = dem_cat_nhau(tot_nhat)
    for _ in range(4):
        quet(cac_cot, cac_tang[1:], 1)
        quet(cac_cot, cac_tang[-2::-1], -1)
        so_cat = dem_cat_nhau(cac_cot)
        if so_cat < so_cat_tot_nhat:
            so_cat_tot_nhat, tot_nhat = so_cat, {t: list(ds) for t, ds in cac_cot.items()}

    # Hoán đổi cục bộ hai đỉnh liền nhau trong cùng cột nếu làm giảm số cạnh cắt nhau
    cac_cot = tot_nhat
    da_cai_thien = True
    while da_cai_thien:
        da_cai_thien = False
        for danh_sach in cac_cot.values():
            for i in range(len(danh_sach) - 1):
                danh_sach[i], danh_sach[i + 1] = danh_sach[i + 1], danh_sach[i]
                so_cat = dem_cat_nhau(cac_cot)
                if so_cat < so_cat_tot_nhat:
                    so_cat_tot_nhat, da_cai_thien = so_cat, True
                else:
                    danh_sach[i], danh_sach[i + 1] = danh_sach[i + 1], danh_sach[i]

    tang_lon_nhat = max(cac_tang) if cac_tang else 0
    vi_tri = {}
    for tang, danh_sach in cac_cot.items():
        vi_tri_x = tang / tang_lon_nhat if tang_lon_nhat else 0.5
        for chi_so, dinh in enumerate(danh_sach):
            vi_tri_y = 0.5 if len(danh_sach) == 1 else chi_so / (len(danh_sach) - 1)
            vi_tri[dinh] = (vi_tri_x, vi_tri_y)
    return vi_tri


def tv2_nap_du_lieu(store=None):
    """Nạp 15 bộ ba của TV1 vào Store; tạo kho trong bộ nhớ nếu chưa truyền vào."""
    print("\n" + "=" * 60)
    print("PHẦN TV2: KHỞI TẠO STORE VÀ NẠP DỮ LIỆU MẪU")
    print("=" * 60)

    # Nếu chưa có kho lưu trữ truyền vào thì khởi tạo một Store mới trong bộ nhớ
    if store is None:
        store = Store()

    # Đúng thứ tự 15 dòng trong DATA_TV1.md: thực thể là NamedNode,
    # còn ba tên môn học là Literal để giữ nguyên văn bản tiếng Việt.
    du_lieu_mau = [
        ("sv_an", "dang_ky_hoc", NamedNode(BASE_URI + "mon_ltdt")),
        ("mon_ltdt", "ten_mon", Literal("Lý thuyết đồ thị")),
        ("gv_minh", "giang_day", NamedNode(BASE_URI + "mon_ltdt")),
        ("sv_binh", "dang_ky_hoc", NamedNode(BASE_URI + "mon_ltdt")),
        ("sv_chi", "dang_ky_hoc", NamedNode(BASE_URI + "mon_csd_lieu")),
        ("mon_csd_lieu", "ten_mon", Literal("Cơ sở dữ liệu")),
        ("mon_python", "ten_mon", Literal("Lập trình Python")),
        ("gv_lan", "giang_day", NamedNode(BASE_URI + "mon_csd_lieu")),
        ("gv_minh", "giang_day", NamedNode(BASE_URI + "mon_python")),
        ("mon_ltdt", "thuoc_khoa", NamedNode(BASE_URI + "khoa_cntt")),
        ("mon_csd_lieu", "thuoc_khoa", NamedNode(BASE_URI + "khoa_cntt")),
        ("mon_python", "thuoc_khoa", NamedNode(BASE_URI + "khoa_cntt")),
        ("mon_ltdt", "mo_trong_hoc_ky", NamedNode(BASE_URI + "hk1_2026")),
        ("mon_ltdt", "hoc_tai_phong", NamedNode(BASE_URI + "phong_b101")),
        ("mon_csd_lieu", "hoc_tai_phong", NamedNode(BASE_URI + "phong_b102")),
    ]

    # Nạp cả lô trong một giao dịch. Store giữ nguyên dữ liệu đã có
    # và tự loại bộ ba trùng nhau khi gọi lại hàm trên cùng một kho.
    store.extend(
        Quad(NamedNode(BASE_URI + chu_ngu), NamedNode(BASE_URI + vi_ngu), tan_ngu)
        for chu_ngu, vi_ngu, tan_ngu in du_lieu_mau
    )

    print(f"Đã nạp xong dữ liệu. Tổng số bộ ba hiện có trong Store: {len(store)}")
    return store


def tv3_truy_van_co_ban(store):
    """Nhiệm vụ TV3: Truy vấn SPARQL cơ bản dùng SELECT, WHERE, OPTIONAL và FILTER."""
    print("\n" + "=" * 60)
    print("PHẦN TV3: TRUY VẤN SPARQL CƠ BẢN VỚI SELECT VÀ WHERE")
    print("=" * 60)

    ket_qua_tong = {
        "dinh_ke_mon_ltdt": [],
        "sinh_vien_dang_ky": [],
        "mon_hoc_khoa_cntt": [],
        "loc_ten_mon": [],
        "ban_cung_lop_sv_an": [],
    }

    # Truy vấn 1: Tìm toàn bộ cạnh đi ra và đỉnh kế cận trực tiếp của môn mon_ltdt
    cau_1_dinh_ke = """
    PREFIX qlmh: <http://ueh.edu.vn/qlmh/>
    SELECT ?quan_he ?dinh_ke WHERE {
        qlmh:mon_ltdt ?quan_he ?dinh_ke .
    }
    ORDER BY ?quan_he
    """
    print("1. Các đỉnh kế cận đi ra trực tiếp từ đỉnh mon_ltdt:")
    for dong in store.query(cau_1_dinh_ke):
        quan_he = rut_gon_ten(dong["quan_he"].value)
        dinh_ke = rut_gon_ten(dong["dinh_ke"].value)
        ket_qua_tong["dinh_ke_mon_ltdt"].append({"quan_he": quan_he, "dinh_ke": dinh_ke})
        print(f"  * mon_ltdt ==[{quan_he}]==> {dinh_ke}")

    # Truy vấn 2: Kết hợp hai mẫu bộ ba trong WHERE để lấy danh sách sinh viên và tên môn đăng ký
    cau_2_dang_ky = """
    PREFIX qlmh: <http://ueh.edu.vn/qlmh/>
    SELECT ?sv ?mon ?ten_mon WHERE {
        ?sv qlmh:dang_ky_hoc ?mon .
        ?mon qlmh:ten_mon ?ten_mon .
    }
    ORDER BY ?sv ?mon
    """
    print("\n2. Danh sách sinh viên và tên môn học đã đăng ký:")
    for dong in store.query(cau_2_dang_ky):
        ma_sv = rut_gon_ten(dong["sv"].value)
        ma_mon = rut_gon_ten(dong["mon"].value)
        ten_mon = dong["ten_mon"].value
        ket_qua_tong["sinh_vien_dang_ky"].append(
            {"sv": ma_sv, "mon": ma_mon, "ten_mon": ten_mon}
        )
        print(f"  * Sinh viên: {ma_sv} | Mã môn: {ma_mon} | Tên môn: {ten_mon}")

    # Truy vấn 3: Dùng OPTIONAL lấy môn thuộc khoa_cntt kèm giảng viên và phòng học nếu đã xếp
    cau_3_optional = """
    PREFIX qlmh: <http://ueh.edu.vn/qlmh/>
    SELECT ?mon ?ten_mon ?gv ?phong WHERE {
        ?mon qlmh:thuoc_khoa qlmh:khoa_cntt .
        ?mon qlmh:ten_mon ?ten_mon .
        ?gv qlmh:giang_day ?mon .
        OPTIONAL { ?mon qlmh:hoc_tai_phong ?phong . }
    }
    ORDER BY ?mon
    """
    print("\n3. Các môn thuộc khoa_cntt kèm giảng viên và phòng học nếu có:")
    for dong in store.query(cau_3_optional):
        ma_mon = rut_gon_ten(dong["mon"].value)
        ten_mon = dong["ten_mon"].value
        ma_gv = rut_gon_ten(dong["gv"].value)
        phong_node = dong["phong"]
        ma_phong = rut_gon_ten(phong_node.value) if phong_node is not None else "Chưa xếp phòng"
        ket_qua_tong["mon_hoc_khoa_cntt"].append(
            {"mon": ma_mon, "ten_mon": ten_mon, "gv": ma_gv, "phong": ma_phong}
        )
        print(f"  * {ma_mon}: {ten_mon} | Giảng viên: {ma_gv} | Phòng: {ma_phong}")

    # Truy vấn 4a: Dùng FILTER với CONTAINS để lọc môn học có từ khóa Python hoặc dữ liệu
    cau_4a_loc_chuoi = """
    PREFIX qlmh: <http://ueh.edu.vn/qlmh/>
    SELECT ?mon ?ten_mon ?gv WHERE {
        ?gv qlmh:giang_day ?mon .
        ?mon qlmh:ten_mon ?ten_mon .
        FILTER(CONTAINS(LCASE(STR(?ten_mon)), "python") || CONTAINS(LCASE(STR(?ten_mon)), "dữ liệu"))
    }
    ORDER BY ?mon
    """
    print("\n4a. Lọc bằng FILTER các môn có tên chứa từ khóa Python hoặc dữ liệu:")
    for dong in store.query(cau_4a_loc_chuoi):
        ma_mon = rut_gon_ten(dong["mon"].value)
        ten_mon = dong["ten_mon"].value
        ma_gv = rut_gon_ten(dong["gv"].value)
        ket_qua_tong["loc_ten_mon"].append({"mon": ma_mon, "ten_mon": ten_mon, "gv": ma_gv})
        print(f"  * {ma_mon}: {ten_mon} | Phụ trách: {ma_gv}")

    # Truy vấn 4b: Dùng FILTER loại trừ chính sv_an để tìm bạn học chung môn với sv_an
    cau_4b_ban_cung_lop = """
    PREFIX qlmh: <http://ueh.edu.vn/qlmh/>
    SELECT ?ban_cung_lop ?mon ?ten_mon WHERE {
        qlmh:sv_an qlmh:dang_ky_hoc ?mon .
        ?ban_cung_lop qlmh:dang_ky_hoc ?mon .
        ?mon qlmh:ten_mon ?ten_mon .
        FILTER(?ban_cung_lop != qlmh:sv_an)
    }
    ORDER BY ?ban_cung_lop
    """
    print("\n4b. Lọc bằng FILTER tìm sinh viên khác học chung môn với sv_an:")
    for dong in store.query(cau_4b_ban_cung_lop):
        ban = rut_gon_ten(dong["ban_cung_lop"].value)
        ma_mon = rut_gon_ten(dong["mon"].value)
        ten_mon = dong["ten_mon"].value
        ket_qua_tong["ban_cung_lop_sv_an"].append(
            {"ban_cung_lop": ban, "mon": ma_mon, "ten_mon": ten_mon}
        )
        print(f"  * Bạn cùng lớp: {ban} | Học chung môn: {ma_mon} tức {ten_mon}")

    return ket_qua_tong


PREFIX_QLMH = "PREFIX qlmh: <http://ueh.edu.vn/qlmh/>\n"


def tv4_chay_ask(store, cau_ask):
    """Hàm phụ của TV4: chạy một câu ASK trên Store và trả về True hoặc False."""
    return bool(store.query(PREFIX_QLMH + cau_ask))


def tv4_chay_select(store, cau_select):
    """Hàm phụ của TV4: chạy SELECT, trả về danh sách dict {tên biến: giá trị rút gọn}.

    Chỉ đọc dữ liệu, không ghi vào Store. Kết quả được sắp xếp để lần chạy nào cũng cùng thứ tự.
    """
    cac_dong = []
    ket_qua_truy_van = store.query(PREFIX_QLMH + cau_select)
    ten_cac_bien = [bien.value for bien in ket_qua_truy_van.variables]
    for dong in ket_qua_truy_van:
        cac_dong.append({ten: rut_gon_ten(gia_tri.value) for ten, gia_tri in zip(ten_cac_bien, dong)})
    return sorted(cac_dong, key=lambda d: tuple(d.values()))


def tv4_truy_van_nang_cao(store):
    """Nhiệm vụ TV4: Kiểm tra liên thông với ASK và tìm chuỗi qua nhiều cạnh."""
    print("\n" + "=" * 60)
    print("PHẦN TV4: TRUY VẤN NÂNG CAO VỚI ASK VÀ CHUỖI LIÊN KẾT")
    print("=" * 60)

    # Phần 1: Dùng lệnh ASK kiểm tra nhanh xem có cạnh nối trực tiếp hay không
    cau_ask = """
    PREFIX qlmh: <http://ueh.edu.vn/qlmh/>
    ASK WHERE {
        qlmh:sv_an qlmh:dang_ky_hoc qlmh:mon_ltdt .
    }
    """
    co_lien_thong = bool(store.query(cau_ask))
    print(f"Kiểm tra sv_an có đăng ký môn mon_ltdt không: {co_lien_thong}")

    # Phần 2: Truy vấn chuỗi liên kết đi qua hai cạnh liên tiếp trong đồ thị
    cau_chuoi_canh = """
    PREFIX qlmh: <http://ueh.edu.vn/qlmh/>
    SELECT ?dinh_trung_gian ?dich WHERE {
        qlmh:sv_an qlmh:dang_ky_hoc ?dinh_trung_gian .
        ?dinh_trung_gian qlmh:ten_mon ?dich .
    }
    """
    ket_qua_chuoi = store.query(cau_chuoi_canh)
    print("Chuỗi liên kết từ sv_an qua đỉnh trung gian tới đích:")
    for dong in ket_qua_chuoi:
        trung_gian = rut_gon_ten(dong["dinh_trung_gian"].value)
        dich = rut_gon_ten(dong["dich"].value)
        print(f"  * sv_an => {trung_gian} => {dich}")

    # ==========================================================
    # VÙNG CODE CỦA TV4 (phần bổ sung, giữ nguyên hai truy vấn ở trên)
    # ==========================================================
    ket_qua = {"ask": {}, "select": {}}
    ket_qua["ask"]["A1_truc_tiep"] = co_lien_thong

    # ---------- A. LỆNH ASK: chỉ trả lời True hoặc False ----------
    print("\nA. KIỂM TRA ĐƯỜNG ĐI BẰNG ASK (kết quả chỉ là True hoặc False)")

    # Mỗi phần tử: (mã, mô tả, câu ASK). Cạnh nối tiếp nhau khi dùng chung một biến (?mon),
    # hoặc viết gọn bằng Property Path với dấu "/" (đi cạnh thứ nhất rồi tới cạnh thứ hai).
    cac_cau_ask = [
        ("A2_hai_canh_mau_ba", "Đường đi 2 cạnh sv_an -> khoa_cntt (ghép mẫu bộ ba qua ?mon)",
         "ASK { qlmh:sv_an qlmh:dang_ky_hoc ?mon . ?mon qlmh:thuoc_khoa qlmh:khoa_cntt . }"),
        ("A2b_hai_canh_property_path", "Đường đi 2 cạnh sv_an -> khoa_cntt (Property Path dấu /)",
         "ASK { qlmh:sv_an qlmh:dang_ky_hoc/qlmh:thuoc_khoa qlmh:khoa_cntt . }"),
        ("A3_toi_literal", "Đường đi 2 cạnh từ sv_an tới Literal \"Lý thuyết đồ thị\"",
         "ASK { qlmh:sv_an qlmh:dang_ky_hoc ?mon . ?mon qlmh:ten_mon \"Lý thuyết đồ thị\" . }"),
        ("A4_do_dai_tuy_y", "Có đường đi độ dài bất kỳ sv_an => khoa_cntt (dấu + , mọi quan hệ)",
         "ASK { qlmh:sv_an (!qlmh:khong_ton_tai)+ qlmh:khoa_cntt . }"),
        ("A5_khong_co_truc_tiep", "Quan hệ trực tiếp sv_an dang_ky_hoc mon_csd_lieu (không có)",
         "ASK { qlmh:sv_an qlmh:dang_ky_hoc qlmh:mon_csd_lieu . }"),
        ("A5b_khong_co_duong_di", "Đường đi bất kỳ sv_an => phong_b102 (không có)",
         "ASK { qlmh:sv_an (!qlmh:khong_ton_tai)+ qlmh:phong_b102 . }"),
        ("A5c_nguoc_chieu", "Đường đi bất kỳ khoa_cntt => sv_an (ngược chiều cạnh nên không có)",
         "ASK { qlmh:khoa_cntt (!qlmh:khong_ton_tai)+ qlmh:sv_an . }"),
    ]
    print(f"  [A1] Quan hệ trực tiếp sv_an dang_ky_hoc mon_ltdt: {co_lien_thong}")
    for ma, mo_ta, cau in cac_cau_ask:
        gia_tri = tv4_chay_ask(store, cau)
        ket_qua["ask"][ma] = gia_tri
        print(f"  [{ma.split('_')[0]}] {mo_ta}: {gia_tri}")

    # ---------- B. LỆNH SELECT: lấy ra các đỉnh nằm trên đường đi ----------
    print("\nB. TÌM ĐƯỜNG ĐI QUA NHIỀU ĐỈNH BẰNG SELECT")

    # B1: đường đi 2 cạnh sv_an -> khoa_cntt, lấy cả đỉnh trung gian và tên hai quan hệ
    cau_b1 = """
    SELECT ?quan_he_1 ?trung_gian ?quan_he_2 ?dich WHERE {
        qlmh:sv_an ?quan_he_1 ?trung_gian .
        ?trung_gian ?quan_he_2 ?dich .
        FILTER(?dich = qlmh:khoa_cntt)
    }
    """
    ket_qua["select"]["B1_sv_an_den_khoa"] = tv4_chay_select(store, cau_b1)
    print("  [B1] Đường đi sv_an => ? => khoa_cntt:")
    if not ket_qua["select"]["B1_sv_an_den_khoa"]:
        print("    Không tìm thấy đường đi phù hợp.")
    for d in ket_qua["select"]["B1_sv_an_den_khoa"]:
        print(f"    * sv_an --[{d['quan_he_1']}]--> {d['trung_gian']} --[{d['quan_he_2']}]--> {d['dich']}")

    # B2: đường đi 2 cạnh tới một giá trị Literal (tên môn); isLiteral loại bỏ đích là thực thể
    cau_b2 = """
    SELECT ?quan_he_1 ?trung_gian ?quan_he_2 ?ten WHERE {
        qlmh:sv_an ?quan_he_1 ?trung_gian .
        ?trung_gian ?quan_he_2 ?ten .
        FILTER(isLiteral(?ten))
    }
    """
    ket_qua["select"]["B2_sv_an_den_ten_mon"] = tv4_chay_select(store, cau_b2)
    print("  [B2] Đường đi sv_an => ? => giá trị Literal:")
    if not ket_qua["select"]["B2_sv_an_den_ten_mon"]:
        print("    Không tìm thấy đường đi phù hợp.")
    for d in ket_qua["select"]["B2_sv_an_den_ten_mon"]:
        print(f"    * sv_an --[{d['quan_he_1']}]--> {d['trung_gian']} --[{d['quan_he_2']}]--> \"{d['ten']}\" (Literal)")

    # B3: dò mọi đường đi đúng 2 cạnh bắt đầu từ sv_an (không cố định đích và tên quan hệ)
    cau_b3 = """
    SELECT ?quan_he_1 ?trung_gian ?quan_he_2 ?dich WHERE {
        qlmh:sv_an ?quan_he_1 ?trung_gian .
        ?trung_gian ?quan_he_2 ?dich .
    }
    """
    ket_qua["select"]["B3_moi_duong_di_2_canh"] = tv4_chay_select(store, cau_b3)
    print(f"  [B3] Mọi đường đi đúng 2 cạnh từ sv_an ({len(ket_qua['select']['B3_moi_duong_di_2_canh'])} đường):")
    for d in ket_qua["select"]["B3_moi_duong_di_2_canh"]:
        print(f"    * sv_an --[{d['quan_he_1']}]--> {d['trung_gian']} --[{d['quan_he_2']}]--> {d['dich']}")

    # B4: đường đi 3 cạnh; cạnh thứ ba được đi NGƯỢC chiều (từ khoa về môn khác cùng khoa)
    cau_b4 = """
    SELECT ?mon ?khoa ?mon_cung_khoa WHERE {
        qlmh:sv_an qlmh:dang_ky_hoc ?mon .
        ?mon qlmh:thuoc_khoa ?khoa .
        ?mon_cung_khoa qlmh:thuoc_khoa ?khoa .
        FILTER(?mon_cung_khoa != ?mon)
    }
    """
    ket_qua["select"]["B4_ba_canh"] = tv4_chay_select(store, cau_b4)
    print("  [B4] Đường đi 3 cạnh sv_an => môn => khoa <= môn khác cùng khoa:")
    if not ket_qua["select"]["B4_ba_canh"]:
        print("    Không tìm thấy đường đi phù hợp.")
    for d in ket_qua["select"]["B4_ba_canh"]:
        print(f"    * sv_an -> {d['mon']} -> {d['khoa']} <- {d['mon_cung_khoa']}")

    # B5: Property Path "+" chỉ cho biết ĐỈNH ĐÍCH đến được, không trả về đỉnh trung gian
    cau_b5 = """
    SELECT DISTINCT ?dich WHERE {
        qlmh:sv_an (!qlmh:khong_ton_tai)+ ?dich .
    }
    """
    ket_qua["select"]["B5_property_path"] = tv4_chay_select(store, cau_b5)
    cac_dich = [d["dich"] for d in ket_qua["select"]["B5_property_path"]]
    print(f"  [B5] Property Path (dấu +) từ sv_an đến được {len(cac_dich)} đỉnh: {', '.join(cac_dich)}")
    print("       Lưu ý: Property Path chỉ cho biết đỉnh đến được, không cho biết đi qua đỉnh trung gian nào.")
    print("       Muốn biết đỉnh trung gian thì phải viết rõ từng mẫu bộ ba như B1 đến B4.")

    return ket_qua


def tv5_mo_rong_1_ve_do_thi(store, thu_muc_xuat="."):
    """Nhiệm vụ TV5 mở rộng 1: Chuyển dữ liệu Oxigraph sang NetworkX để vẽ trực quan."""
    print("\n" + "=" * 60)
    print("PHẦN TV5 MỞ RỘNG 1: VẼ ĐỒ THỊ CÓ HƯỚNG TỪ OXIGRAPH")
    print("=" * 60)

    # Duyệt toàn bộ bộ ba trong Store của Oxigraph để dựng các cạnh có hướng
    do_thi = dung_do_thi(store)

    if do_thi.number_of_nodes() == 0:
        print("Kho dữ liệu đang rỗng nên chưa thể vẽ đồ thị.")
        return None

    os.makedirs(thu_muc_xuat, exist_ok=True)

    # Vẽ đồ thị tĩnh ra file ảnh PNG bằng matplotlib, bố trí theo cột để dễ đọc
    vi_tri_chuan = bo_tri_phan_tang(do_thi)
    vi_tri = {dinh: (x * 10.0, (1 - y) * 6.0) for dinh, (x, y) in vi_tri_chuan.items()}

    fig, ax = plt.subplots(figsize=(13, 7.5))
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_xlim(-1.4, 11.4)
    ax.set_ylim(-0.9, 6.7)
    ax.axis("off")

    # Mỗi nhóm đỉnh một màu nền nhạt cùng viền đậm, tên Literal dài được xuống dòng
    cac_nhan_dinh = {}
    for ma_nhom, thong_tin in NHOM_DINH.items():
        cac_dinh = [d for d, dl in do_thi.nodes(data=True) if dl["nhom"] == ma_nhom]
        if not cac_dinh:
            continue
        nhan = {d: textwrap.fill(d, width=14) if ma_nhom == "literal" else d for d in cac_dinh}
        cac_nhan_dinh.update(
            nx.draw_networkx_labels(
                do_thi.subgraph(cac_dinh),
                pos=vi_tri,
                labels=nhan,
                ax=ax,
                font_size=9,
                font_weight="bold",
                font_color="#1F2933",
                bbox={
                    "boxstyle": "round,pad=0.5,rounding_size=0.6",
                    "fc": thong_tin["mau"],
                    "ec": thong_tin["vien"],
                    "lw": 1.4,
                    "ls": "--" if ma_nhom == "literal" else "-",
                },
            )
        )
    fig.canvas.draw()

    # Cạnh có hướng được cắt đúng tại viền của nhãn đỉnh để mũi tên không bị lệch
    for dinh_dau, dinh_cuoi, du_lieu in do_thi.edges(data=True):
        ax.annotate(
            "",
            xy=vi_tri[dinh_cuoi],
            xytext=vi_tri[dinh_dau],
            arrowprops={
                "arrowstyle": "-|>",
                "color": MAU_CANH,
                "lw": 1.4,
                "mutation_scale": 14,
                "patchA": cac_nhan_dinh[dinh_dau].get_bbox_patch(),
                "patchB": cac_nhan_dinh[dinh_cuoi].get_bbox_patch(),
                "shrinkA": 1,
                "shrinkB": 1,
            },
            zorder=1,
        )
    nhan_canh = nx.get_edge_attributes(do_thi, "label")
    nx.draw_networkx_edge_labels(
        do_thi,
        pos=vi_tri,
        edge_labels=nhan_canh,
        ax=ax,
        font_color=MAU_NHAN_CANH,
        font_size=8,
        label_pos=0.5,
        bbox={"boxstyle": "round,pad=0.15", "fc": "#FFFFFF", "ec": "none", "alpha": 0.95},
    )
    cac_nhom_co_mat = [m for m in NHOM_DINH if any(dl["nhom"] == m for _, dl in do_thi.nodes(data=True))]
    ax.legend(
        handles=[
            Patch(fc=NHOM_DINH[m]["mau"], ec=NHOM_DINH[m]["vien"], label=NHOM_DINH[m]["ten"])
            for m in cac_nhom_co_mat
        ],
        loc="lower center",
        bbox_to_anchor=(0.5, -0.02),
        ncol=len(cac_nhom_co_mat),
        frameon=False,
        fontsize=9,
    )
    ax.set_title("Đồ thị quản lý môn học trong Oxigraph", fontsize=14, fontweight="bold", color="#1F3A5F")
    plt.tight_layout()
    ten_file_anh = os.path.join(thu_muc_xuat, "do_thi_mon_hoc.png")
    plt.savefig(ten_file_anh, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)

    # Xuất thêm đồ thị tương tác HTML bằng pyvis để kéo thả xem trực tiếp trên trình duyệt
    mang_html = Network(
        height="600px",
        width="100%",
        directed=True,
        bgcolor="#FFFFFF",
        font_color="#1F2933",
        cdn_resources="in_line",
    )
    for dinh, du_lieu in do_thi.nodes(data=True):
        thong_tin = NHOM_DINH[du_lieu["nhom"]]
        mang_html.add_node(
            dinh,
            label=dinh,
            title=f"{thong_tin['ten']}: {dinh}",
            shape="box",
            color={"background": thong_tin["mau"], "border": thong_tin["vien"]},
        )
    for dinh_dau, dinh_cuoi, du_lieu in do_thi.edges(data=True):
        nhan = du_lieu.get("label", "")
        mang_html.add_edge(dinh_dau, dinh_cuoi, label=nhan, title=nhan, color=MAU_CANH)
    ten_file_html = os.path.join(thu_muc_xuat, "do_thi_mon_hoc.html")
    noi_dung_html = mang_html.generate_html()
    with open(ten_file_html, "w", encoding="utf-8") as tep_html:
        tep_html.write(noi_dung_html)

    print(f"Đã vẽ xong {do_thi.number_of_nodes()} đỉnh và {do_thi.number_of_edges()} cạnh.")
    print(f"Đã lưu ảnh đồ thị tại file: {ten_file_anh}")
    print(f"Đã lưu đồ thị tương tác tại file: {ten_file_html}")
    return do_thi


def tv5_suy_dien_construct(store):
    """Nhiệm vụ TV5 (Đặc sản Oxigraph): Dùng SPARQL CONSTRUCT suy diễn cạnh tri thức ngầm định."""
    cau_construct = f"""
    PREFIX qlmh: <{BASE_URI}>
    CONSTRUCT {{
        ?s ?p ?o .
    }}
    WHERE {{
        {{
            ?s qlmh:dang_ky_hoc ?mon .
            ?o qlmh:dang_ky_hoc ?mon .
            FILTER(STR(?s) < STR(?o))
            BIND(qlmh:hoc_cung_lop AS ?p)
        }}
        UNION
        {{
            ?s qlmh:giang_day ?mon .
            ?o qlmh:dang_ky_hoc ?mon .
            BIND(qlmh:day_sinh_vien AS ?p)
        }}
        UNION
        {{
            ?s qlmh:dang_ky_hoc ?mon .
            ?mon qlmh:thuoc_khoa ?o .
            BIND(qlmh:hoc_tai_khoa AS ?p)
        }}
    }}
    """
    do_thi_goc = dung_do_thi(store, kem_suy_dien=False)
    da_co = set()
    cac_canh_moi = []
    for bo_ba in store.query(cau_construct):
        u = rut_gon_ten(bo_ba.subject.value)
        qh = rut_gon_ten(bo_ba.predicate.value)
        v = rut_gon_ten(bo_ba.object.value)
        khoa = (u, qh, v)
        if khoa in da_co:
            continue
        if do_thi_goc.has_edge(u, v) and qh in do_thi_goc[u][v]["quan_he"].split(" / "):
            continue
        da_co.add(khoa)
        cac_canh_moi.append({"nguon": u, "quan_he": qh, "dich": v})
    cac_canh_moi.sort(key=lambda c: (c["quan_he"], c["nguon"], c["dich"]))
    return cac_canh_moi


def tv5_nap_du_lieu_mo_rong(store=None):
    """Bộ dữ liệu Đại học Mở rộng của TV5: giữ đủ 15 bộ ba gốc và bổ sung Named Graphs,
    chuỗi môn tiên quyết nhiều tầng (DAG) cùng trọng số cạnh chuẩn RDF-star (RDF 1.2).
    """
    with io.StringIO() as bo_dem:
        goc_stdout = sys.stdout
        try:
            sys.stdout = bo_dem
            store = tv2_nap_du_lieu(store)
        finally:
            sys.stdout = goc_stdout

    lenh_update = f"""
    PREFIX qlmh: <{BASE_URI}>
    INSERT DATA {{
        qlmh:mon_nhap_mon_lt qlmh:ten_mon "Nhập môn lập trình" ;
                             qlmh:thuoc_khoa qlmh:khoa_cntt .
        qlmh:mon_ctdl_nang_cao qlmh:ten_mon "CTDL nâng cao" ;
                               qlmh:thuoc_khoa qlmh:khoa_cntt .
        qlmh:mon_do_an_tot_nghiep qlmh:ten_mon "Đồ án tốt nghiệp" ;
                                  qlmh:thuoc_khoa qlmh:khoa_cntt .

        qlmh:gv_hung qlmh:giang_day qlmh:mon_nhap_mon_lt , qlmh:mon_ctdl_nang_cao .
        qlmh:gv_lan qlmh:giang_day qlmh:mon_do_an_tot_nghiep .
        qlmh:sv_dung qlmh:dang_ky_hoc qlmh:mon_python , qlmh:mon_ltdt .

        # Chuỗi môn tiên quyết (DAG) gắn trọng số độ khó / tín chỉ bằng RDF-star:
        # Nhánh 1: 2 cạnh nhưng tổng trọng số 5 + 5 = 10 (BFS chọn nhánh này)
        qlmh:mon_nhap_mon_lt qlmh:tien_quyet qlmh:mon_ctdl_nang_cao .
        <<qlmh:mon_nhap_mon_lt qlmh:tien_quyet qlmh:mon_ctdl_nang_cao>> qlmh:trong_so 5.0 .
        qlmh:mon_ctdl_nang_cao qlmh:tien_quyet qlmh:mon_do_an_tot_nghiep .
        <<qlmh:mon_ctdl_nang_cao qlmh:tien_quyet qlmh:mon_do_an_tot_nghiep>> qlmh:trong_so 5.0 .

        # Nhánh 2: 3 cạnh nhưng tổng trọng số 2 + 3 + 2 = 7 (Dijkstra đọc RDF-star chọn nhánh này)
        qlmh:mon_nhap_mon_lt qlmh:tien_quyet qlmh:mon_python .
        <<qlmh:mon_nhap_mon_lt qlmh:tien_quyet qlmh:mon_python>> qlmh:trong_so 2.0 .
        qlmh:mon_python qlmh:tien_quyet qlmh:mon_ltdt .
        <<qlmh:mon_python qlmh:tien_quyet qlmh:mon_ltdt>> qlmh:trong_so 3.0 .
        qlmh:mon_ltdt qlmh:tien_quyet qlmh:mon_do_an_tot_nghiep .
        <<qlmh:mon_ltdt qlmh:tien_quyet qlmh:mon_do_an_tot_nghiep>> qlmh:trong_so 2.0 .

        # Nhánh 3: 3 cạnh qua Cơ sở dữ liệu (2 + 2.5 + 3.5 = 8)
        qlmh:mon_python qlmh:tien_quyet qlmh:mon_csd_lieu .
        <<qlmh:mon_python qlmh:tien_quyet qlmh:mon_csd_lieu>> qlmh:trong_so 2.5 .
        qlmh:mon_csd_lieu qlmh:tien_quyet qlmh:mon_do_an_tot_nghiep .
        <<qlmh:mon_csd_lieu qlmh:tien_quyet qlmh:mon_do_an_tot_nghiep>> qlmh:trong_so 3.5 .

        # Đồ thị con có tên (Named Graphs — thành phần thứ 4 của Quad) tách riêng hai học kỳ
        GRAPH qlmh:hk1_2026 {{
            qlmh:mon_nhap_mon_lt qlmh:mo_trong_hoc_ky qlmh:hk1_2026 ;
                                 qlmh:hoc_tai_phong qlmh:phong_b101 .
            qlmh:mon_python qlmh:mo_trong_hoc_ky qlmh:hk1_2026 ;
                            qlmh:hoc_tai_phong qlmh:phong_b102 .
        }}
        GRAPH qlmh:hk2_2026 {{
            qlmh:mon_ctdl_nang_cao qlmh:mo_trong_hoc_ky qlmh:hk2_2026 ;
                                   qlmh:hoc_tai_phong qlmh:phong_b203 .
            qlmh:mon_do_an_tot_nghiep qlmh:mo_trong_hoc_ky qlmh:hk2_2026 ;
                                      qlmh:hoc_tai_phong qlmh:phong_b203 .
            qlmh:sv_an qlmh:dang_ky_hoc qlmh:mon_do_an_tot_nghiep .
        }}
    }}
    """
    store.update(lenh_update)
    return store


def _kiem_tra_dinh_danh_hop_le(ten):
    """Chỉ cho phép mã định danh thực thể/quan hệ an toàn khi ghép vào SPARQL Update."""
    ten = (ten or "").strip()
    if not ten or any(ch in ten for ch in ' \t\r\n<>"{}|^`\\'):
        raise ValueError(f"Định danh không hợp lệ: {ten!r} (dùng chữ không khoảng trắng, ví dụ sv_nam).")
    return ten


def tv5_cap_nhat_bo_ba(
    store,
    hanh_dong,
    chu_ngu,
    vi_ngu,
    tan_ngu,
    la_literal=False,
    trong_so=None,
    do_thi_con=None,
):
    """Thêm hoặc xóa trực tiếp bộ ba trên Store bằng SPARQL Update (hỗ trợ Named Graph & RDF-star)."""
    s = _kiem_tra_dinh_danh_hop_le(chu_ngu)
    p = _kiem_tra_dinh_danh_hop_le(vi_ngu)
    if la_literal:
        gia_tri_lit = (tan_ngu or "").strip()
        if not gia_tri_lit:
            raise ValueError("Giá trị Literal không được để trống.")
        thoat = gia_tri_lit.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ")
        o_sparql = f'"{thoat}"'
    else:
        o_sparql = f"qlmh:{_kiem_tra_dinh_danh_hop_le(tan_ngu)}"

    g_ten = None
    if do_thi_con and do_thi_con not in ("mac_dinh", "DefaultGraph"):
        g_ten = _kiem_tra_dinh_danh_hop_le(do_thi_con)

    bo_ba_sparql = f"qlmh:{s} qlmh:{p} {o_sparql} ."
    if hanh_dong == "them":
        dong_star = ""
        if trong_so not in (None, ""):
            w = float(trong_so)
            if w <= 0:
                raise ValueError("Trọng số cạnh phải lớn hơn 0.")
            dong_star = f" <<qlmh:{s} qlmh:{p} {o_sparql}>> qlmh:trong_so {w} ."
        than = bo_ba_sparql + dong_star
        khung = f"GRAPH qlmh:{g_ten} {{ {than} }}" if g_ten else than
        store.update(f"PREFIX qlmh: <{BASE_URI}>\nINSERT DATA {{ {khung} }}")
    elif hanh_dong == "xoa":
        # Xóa ở cả đồ thị mặc định lẫn Named Graph (kèm bộ reifier trọng số RDF 1.2 / RDF-star nếu có)
        hang_bo_ba = f"<<( qlmh:{s} qlmh:{p} {o_sparql} )>>"
        store.update(
            f"""
            PREFIX qlmh: <{BASE_URI}>
            PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
            DELETE {{ ?r ?rp ?ro }} WHERE {{ ?r rdf:reifies {hang_bo_ba} ; ?rp ?ro }};
            DELETE {{ GRAPH ?g {{ ?r ?rp ?ro }} }} WHERE {{ GRAPH ?g {{ ?r rdf:reifies {hang_bo_ba} ; ?rp ?ro }} }};
            DELETE DATA {{ {bo_ba_sparql} }};
            DELETE WHERE {{ GRAPH ?g {{ {bo_ba_sparql} }} }}
            """
        )
    else:
        raise ValueError("Hành động chỉ nhận 'them' hoặc 'xoa'.")
    return store


def tv5_thu_tu_hoc_topo(store):
    """Rút trích đồ thị con môn tiên quyết từ Store và sắp xếp Tô-pô (Topological Sort) chia chặng học."""
    do_thi = dung_do_thi(store, kem_suy_dien=False)
    dag = nx.DiGraph()
    for u, v, dl in do_thi.edges(data=True):
        if "tien_quyet" in dl["quan_he"].split(" / "):
            dag.add_edge(u, v, trong_so=dl.get("trong_so", 1.0))

    if dag.number_of_edges() == 0:
        return {
            "co_tien_quyet": False,
            "hop_le_dag": True,
            "so_mon": 0,
            "thu_tu_hoc": [],
            "cac_chang": [],
            "chu_trinh": [],
        }

    if not nx.is_directed_acyclic_graph(dag):
        vong = [u for u, _ in nx.find_cycle(dag)]
        return {
            "co_tien_quyet": True,
            "hop_le_dag": False,
            "so_mon": dag.number_of_nodes(),
            "thu_tu_hoc": [],
            "cac_chang": [],
            "chu_trinh": vong,
        }

    cac_chang = [sorted(tang) for tang in nx.topological_generations(dag)]
    thu_tu = [dinh for tang in cac_chang for dinh in tang]
    return {
        "co_tien_quyet": True,
        "hop_le_dag": True,
        "so_mon": len(thu_tu),
        "thu_tu_hoc": thu_tu,
        "cac_chang": cac_chang,
        "chu_trinh": [],
    }


def tv5_xuat_dinh_dang_rdf(store, dinh_dang="turtle"):
    """Xuất dữ liệu từ Store ra 5 chuẩn W3C thực tế của Oxigraph: Turtle, TriG, N-Triples, N-Quads, JSON-LD."""
    bang = {
        "turtle": (RdfFormat.TURTLE, "du_lieu_oxigraph.ttl", True),
        "trig": (RdfFormat.TRIG, "du_lieu_oxigraph.trig", False),
        "ntriples": (RdfFormat.N_TRIPLES, "du_lieu_oxigraph.nt", True),
        "nquads": (RdfFormat.N_QUADS, "du_lieu_oxigraph.nq", False),
        "jsonld": (RdfFormat.JSON_LD, "du_lieu_oxigraph.jsonld", False),
    }
    khoa = (dinh_dang or "turtle").lower()
    if khoa not in bang:
        raise ValueError(f"Định dạng không hỗ trợ: {dinh_dang}")

    fmt, ten_tep, don_do_thi = bang[khoa]
    bo_dem = io.BytesIO()
    cac_quad_thuan = [
        q for q in store
        if not isinstance(q.subject, BlankNode) and not isinstance(q.object, (BlankNode, Triple))
    ]
    if not fmt.supports_rdf_star:
        # JSON-LD chưa hỗ trợ RDF 1.2 reification nên tuần tự hóa tập bộ bốn chuẩn
        serialize(cac_quad_thuan, bo_dem, fmt)
    elif don_do_thi:
        # Gộp các bộ ba hiển thị sang Turtle / N-Triples kèm tiền tố qlmh gọn gàng
        store_tam = Store()
        for q in store:
            if isinstance(q.graph_name, DefaultGraph):
                store_tam.add(q)
            elif not isinstance(q.subject, BlankNode) and not isinstance(q.object, (BlankNode, Triple)):
                store_tam.add(Quad(q.subject, q.predicate, q.object))
        if fmt == RdfFormat.TURTLE:
            store_tam.dump(bo_dem, fmt, from_graph=DefaultGraph(), prefixes={"qlmh": BASE_URI})
        else:
            store_tam.dump(bo_dem, fmt, from_graph=DefaultGraph())
    else:
        if fmt == RdfFormat.TRIG:
            store.dump(bo_dem, fmt, prefixes={"qlmh": BASE_URI})
        else:
            store.dump(bo_dem, fmt)

    return {
        "dinh_dang": khoa,
        "ten_chuan": fmt.name,
        "ten_tep": ten_tep,
        "duoi_file": ten_tep.rsplit(".", 1)[-1],
        "kieu_mime": fmt.media_type,
        "mime": fmt.media_type,
        "noi_dung": bo_dem.getvalue().decode("utf-8"),
    }


def tv5_mo_rong_2_do_toc_do(so_bo_ba=5000, kiem_tra_rocksdb=True):
    """Nhiệm vụ TV5 mở rộng 2: Thực nghiệm tốc độ nhân Rust của Oxigraph (add, extend, bulk_extend,
    SPARQL so với quét chỉ mục nội bộ quads_for_pattern và lưu trữ bền vững RocksDB trên ổ đĩa).
    """
    print("\n" + "=" * 60)
    print(f"PHẦN TV5 MỞ RỘNG 2: ĐO TỐC ĐỘ OXIGRAPH & ROCKSDB ({so_bo_ba} BỘ BA)")
    print("=" * 60)

    vi_ngu_dang_ky = NamedNode(BASE_URI + "dang_ky_hoc")
    mon_muc_tieu = NamedNode(BASE_URI + "mon_gia_lap_1")
    danh_sach_quad = [
        Quad(
            NamedNode(f"{BASE_URI}sv_gia_lap_{i}"),
            vi_ngu_dang_ky,
            NamedNode(f"{BASE_URI}mon_gia_lap_{i % 50}"),
        )
        for i in range(so_bo_ba)
    ]

    # 1. Nạp từng bộ ba bằng store.add
    store_toc_do = Store()
    bat_dau_nap = time.perf_counter()
    for q in danh_sach_quad:
        store_toc_do.add(q)
    thoi_gian_nap_ms = (time.perf_counter() - bat_dau_nap) * 1000

    # 2. Nạp cả lô theo giao dịch bằng store.extend
    store_nap_lo = Store()
    bat_dau_nap_lo = time.perf_counter()
    store_nap_lo.extend(danh_sach_quad)
    thoi_gian_nap_lo_ms = (time.perf_counter() - bat_dau_nap_lo) * 1000

    # 3. Nạp khối tốc độ cao đặc trưng của nhân Rust bằng store.bulk_extend
    store_bulk = Store()
    bat_dau_bulk = time.perf_counter()
    store_bulk.bulk_extend(danh_sach_quad)
    thoi_gian_bulk_ms = (time.perf_counter() - bat_dau_bulk) * 1000

    # 4. Truy vấn qua bộ phân tích SPARQL store.query
    cau_truy_van_toc_do = """
    PREFIX qlmh: <http://ueh.edu.vn/qlmh/>
    SELECT ?sv WHERE {
        ?sv qlmh:dang_ky_hoc qlmh:mon_gia_lap_1 .
    }
    """
    bat_dau_truy_van = time.perf_counter()
    ket_qua_toc_do = list(store_toc_do.query(cau_truy_van_toc_do))
    thoi_gian_truy_van_ms = (time.perf_counter() - bat_dau_truy_van) * 1000

    so_lan_lap = 10
    bat_dau_lap = time.perf_counter()
    for _ in range(so_lan_lap):
        list(store_toc_do.query(cau_truy_van_toc_do))
    thoi_gian_truy_van_tb_ms = (time.perf_counter() - bat_dau_lap) * 1000 / so_lan_lap

    # 5. Quét trực tiếp cây chỉ mục hoán vị nội bộ (POSG) bằng quads_for_pattern
    bat_dau_chi_muc = time.perf_counter()
    ket_qua_chi_muc = []
    for _ in range(so_lan_lap):
        ket_qua_chi_muc = list(store_toc_do.quads_for_pattern(None, vi_ngu_dang_ky, mon_muc_tieu))
    thoi_gian_chi_muc_tb_ms = (time.perf_counter() - bat_dau_chi_muc) * 1000 / so_lan_lap

    # 6. Kiểm chứng động cơ lưu trữ bền vững RocksDB trên ổ đĩa (tắt Store mở lại vẫn bảo toàn)
    thong_tin_rocksdb = None
    if kiem_tra_rocksdb:
        thu_muc_tam = tempfile.mkdtemp(prefix="oxigraph_rocksdb_")
        try:
            t0_ghi = time.perf_counter()
            kho_dia = Store(thu_muc_tam)
            kho_dia.bulk_extend(danh_sach_quad)
            kho_dia.flush()
            ghi_rocksdb_ms = (time.perf_counter() - t0_ghi) * 1000
            cac_tep_dia = os.listdir(thu_muc_tam)
            so_tep_sst = sum(1 for t in cac_tep_dia if t.endswith(".sst"))
            dung_luong_kb = round(
                sum(
                    os.path.getsize(os.path.join(thu_muc_tam, t))
                    for t in cac_tep_dia
                    if os.path.isfile(os.path.join(thu_muc_tam, t))
                )
                / 1024,
                1,
            )
            del kho_dia

            t0_doc = time.perf_counter()
            kho_mo_lai = Store.read_only(thu_muc_tam)
            so_bo_ba_mo_lai = len(kho_mo_lai)
            so_khop_dia = len(list(kho_mo_lai.quads_for_pattern(None, vi_ngu_dang_ky, mon_muc_tieu)))
            doc_rocksdb_ms = (time.perf_counter() - t0_doc) * 1000
            del kho_mo_lai

            thong_tin_rocksdb = {
                "ho_tro": True,
                "ghi_ms": ghi_rocksdb_ms,
                "ghi_dia_ms": ghi_rocksdb_ms,
                "mo_lai_ms": doc_rocksdb_ms,
                "so_tep_sst": so_tep_sst,
                "dung_luong_kb": dung_luong_kb,
                "tong_so_tep": len(cac_tep_dia),
                "so_bo_ba_bao_toan": so_bo_ba_mo_lai,
                "bao_toan_100": so_bo_ba_mo_lai == so_bo_ba and so_khop_dia == len(ket_qua_toc_do),
            }
        finally:
            shutil.rmtree(thu_muc_tam, ignore_errors=True)

    print(f"Tổng số bộ ba giả lập đã nạp: {len(store_toc_do)}")
    print(f"Nạp từng bộ ba (add)      : {thoi_gian_nap_ms:.2f} ms")
    print(f"Nạp giao dịch (extend)    : {thoi_gian_nap_lo_ms:.2f} ms")
    print(f"Nạp khối Rust (bulk_extend): {thoi_gian_bulk_ms:.2f} ms")
    print(f"Truy vấn SPARQL lần đầu   : {thoi_gian_truy_van_ms:.2f} ms ({len(ket_qua_toc_do)} kết quả)")
    print(f"Truy vấn SPARQL TB ({so_lan_lap} lần): {thoi_gian_truy_van_tb_ms:.2f} ms")
    print(f"Quét chỉ mục POSG TB      : {thoi_gian_chi_muc_tb_ms:.2f} ms ({len(ket_qua_chi_muc)} kết quả)")
    if thong_tin_rocksdb:
        print(
            f"Lưu đĩa RocksDB           : ghi {thong_tin_rocksdb['ghi_ms']:.2f} ms "
            f"({thong_tin_rocksdb['so_tep_sst']} tệp .sst), mở lại {thong_tin_rocksdb['mo_lai_ms']:.2f} ms, "
            f"bảo toàn {thong_tin_rocksdb['so_bo_ba_bao_toan']}/{so_bo_ba} bộ ba."
        )

    return {
        "so_bo_ba": so_bo_ba,
        "so_bo_ba_trong_store": len(store_toc_do),
        "thoi_gian_nap_ms": thoi_gian_nap_ms,
        "thoi_gian_nap_lo_ms": thoi_gian_nap_lo_ms,
        "thoi_gian_bulk_ms": thoi_gian_bulk_ms,
        "thoi_gian_bulk_extend_ms": thoi_gian_bulk_ms,
        "so_ket_qua": len(ket_qua_toc_do),
        "so_ket_qua_pattern": len(ket_qua_chi_muc),
        "thoi_gian_truy_van_ms": thoi_gian_truy_van_ms,
        "thoi_gian_truy_van_tb_ms": thoi_gian_truy_van_tb_ms,
        "thoi_gian_chi_muc_tb_ms": thoi_gian_chi_muc_tb_ms,
        "thoi_gian_pattern_tb_ms": thoi_gian_chi_muc_tb_ms,
        "so_lan_lap": so_lan_lap,
        "rocksdb": thong_tin_rocksdb,
    }


def tv5_mo_rong_3_duong_di_ngan_nhat(
    store,
    dinh_dau="sv_an",
    dinh_cuoi="Lý thuyết đồ thị",
    vo_huong=False,
    thuat_toan="bfs",
):
    """Nhiệm vụ TV5 mở rộng 3: Tìm đường đi tối ưu giữa hai đỉnh trên dữ liệu Oxigraph.

    - thuat_toan="bfs" (mặc định): Duyệt chiều rộng tìm đường ít bước cạnh nhất.
    - thuat_toan="dijkstra": Thuật toán Dijkstra tìm đường có tổng trọng số RDF-star nhỏ nhất.
    """
    kieu_tt = "dijkstra" if str(thuat_toan).lower() == "dijkstra" else "bfs"
    ten_tt = "DIJKSTRA (TRỌNG SỐ RDF-STAR)" if kieu_tt == "dijkstra" else "BFS (ÍT CẠNH NHẤT)"
    print("\n" + "=" * 60)
    print(f"PHẦN TV5 MỞ RỘNG 3: ĐƯỜNG ĐI NGẮN NHẤT — {ten_tt}")
    print("=" * 60)

    do_thi = dung_do_thi(store)

    ket_qua = {
        "dinh_dau": dinh_dau,
        "dinh_cuoi": dinh_cuoi,
        "vo_huong": vo_huong,
        "thuat_toan": kieu_tt,
        "tim_thay": False,
        "duong_di": [],
        "cac_buoc": [],
        "tong_trong_so": 0.0,
        "thong_bao": "",
    }

    if dinh_dau not in do_thi or dinh_cuoi not in do_thi:
        ket_qua["thong_bao"] = f"Không tìm thấy đỉnh {dinh_dau} hoặc {dinh_cuoi} trong đồ thị."
        print(ket_qua["thong_bao"])
        return ket_qua

    if vo_huong:
        do_thi_tim = nx.Graph()
        for d, dl in do_thi.nodes(data=True):
            do_thi_tim.add_node(d, **dl)
        for u, v, dl in do_thi.edges(data=True):
            w = dl.get("trong_so", 1.0)
            if not do_thi_tim.has_edge(u, v) or w < do_thi_tim[u][v].get("trong_so", 1.0):
                do_thi_tim.add_edge(u, v, trong_so=w)
    else:
        do_thi_tim = do_thi

    try:
        if kieu_tt == "dijkstra":
            duong_di = nx.dijkstra_path(do_thi_tim, source=dinh_dau, target=dinh_cuoi, weight="trong_so")
        else:
            duong_di = nx.shortest_path(do_thi_tim, source=dinh_dau, target=dinh_cuoi)
    except nx.NetworkXNoPath:
        huong = "vô hướng" if vo_huong else "có hướng"
        ket_qua["thong_bao"] = f"Không có đường đi {huong} từ {dinh_dau} đến {dinh_cuoi}."
        print(ket_qua["thong_bao"])
        return ket_qua

    so_buoc = len(duong_di) - 1
    ket_qua["tim_thay"] = True
    ket_qua["duong_di"] = duong_di
    tong_w = 0.0
    for chi_so in range(so_buoc):
        u = duong_di[chi_so]
        v = duong_di[chi_so + 1]
        if do_thi.has_edge(u, v) and (not vo_huong or not do_thi.has_edge(v, u) or do_thi[u][v]["trong_so"] <= do_thi[v][u]["trong_so"]):
            dl_canh, xuoi_chieu = do_thi[u][v], True
        else:
            dl_canh, xuoi_chieu = do_thi[v][u], False
        ten_canh = dl_canh["quan_he"]
        w_buoc = float(dl_canh.get("trong_so", 1.0))
        tong_w += w_buoc
        ket_qua["cac_buoc"].append(
            {
                "tu": u,
                "den": v,
                "quan_he": ten_canh,
                "xuoi_chieu": xuoi_chieu,
                "trong_so": w_buoc,
                "co_trong_so_star": bool(dl_canh.get("co_trong_so_star", False)),
            }
        )

    ket_qua["tong_trong_so"] = round(tong_w, 3)
    ket_qua["co_trong_so_star"] = any(b["co_trong_so_star"] for b in ket_qua["cac_buoc"])
    print(
        f"Đường đi ({kieu_tt.upper()}) từ {dinh_dau} đến {dinh_cuoi}: "
        f"{so_buoc} bước | tổng trọng số = {ket_qua['tong_trong_so']}"
    )
    print("  Thứ tự đỉnh: " + " => ".join(duong_di))
    for i, b in enumerate(ket_qua["cac_buoc"], start=1):
        ky_hieu_w = f" (w={b['trong_so']})" if b["co_trong_so_star"] else ""
        if b["xuoi_chieu"]:
            print(f"  Bước {i}: {b['tu']} ==[{b['quan_he']}{ky_hieu_w}]==> {b['den']}")
        else:
            print(f"  Bước {i}: {b['tu']} <=[{b['quan_he']}{ky_hieu_w}]== {b['den']} (đi ngược chiều cạnh)")
    return ket_qua


def main():
    """Hàm điều phối chạy tuần tự toàn bộ quy trình từ TV2 đến TV5."""
    print("KHỞI CHẠY CHƯƠNG TRÌNH ĐỒ ÁN OXIGRAPH QUẢN LÝ MÔN HỌC")
    store = Store()
    store = tv2_nap_du_lieu(store)
    tv3_truy_van_co_ban(store)
    tv4_truy_van_nang_cao(store)

    # Phần TV5 trên kho 15 bộ ba gốc + kiểm chứng các tính năng đặc sản của Oxigraph
    tv5_mo_rong_1_ve_do_thi(store)
    canh_suy_dien = tv5_suy_dien_construct(store)
    print(f"Suy diễn SPARQL CONSTRUCT phát hiện thêm {len(canh_suy_dien)} cạnh tri thức ngầm định:")
    for c in canh_suy_dien:
        print(f"  + {c['nguon']} ==[{c['quan_he']}]==> {c['dich']}")

    tv5_mo_rong_2_do_toc_do()
    tv5_mo_rong_3_duong_di_ngan_nhat(store)

    # Minh họa đối sánh BFS vs Dijkstra trên kho mở rộng có trọng số RDF-star & Named Graphs
    store_mo_rong = tv5_nap_du_lieu_mo_rong()
    so_named_graphs = len(list(store_mo_rong.named_graphs()))
    print("\n" + "=" * 60)
    print(f"PHẦN TV5 CHUYÊN SÂU: KHO MỞ RỘNG ({so_named_graphs} NAMED GRAPHS, RDF-STAR & DAG TIÊN QUYẾT)")
    print("=" * 60)
    tv5_mo_rong_3_duong_di_ngan_nhat(
        store_mo_rong, "mon_nhap_mon_lt", "mon_do_an_tot_nghiep", thuat_toan="bfs"
    )
    tv5_mo_rong_3_duong_di_ngan_nhat(
        store_mo_rong, "mon_nhap_mon_lt", "mon_do_an_tot_nghiep", thuat_toan="dijkstra"
    )
    topo = tv5_thu_tu_hoc_topo(store_mo_rong)
    print("Thứ tự học Tô-pô theo từng chặng tiên quyết:")
    for chi_so, chang in enumerate(topo["cac_chang"], start=1):
        print(f"  Chặng {chi_so}: {', '.join(chang)}")

    print("\nHoàn tất toàn bộ chương trình.")


if __name__ == "__main__":
    main()
