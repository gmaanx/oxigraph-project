"""TV4: vẽ hình minh họa đường đi và xuất ảnh kết quả chạy truy vấn.

Chạy từ thư mục gốc dự án:  python docs/tv4/ve_hinh_tv4.py
Đường đi được lấy từ kết quả SELECT trên Store (không gán cứng); đồ thị nền và bố cục
dùng lại đúng hàm dung_do_thi / bo_tri_phan_tang của TV5 nên giữ nguyên đồ thị gốc của TV1.
"""
import contextlib
import io
import os
import sys
import textwrap

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import main as ct
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

THU_MUC = os.path.dirname(os.path.abspath(__file__))
MAU_VAI_TRO = {"bat_dau": "#2E8B57", "trung_gian": "#E08A00", "dich": "#7A3EB1"}
MAU_DUONG_DI = "#D62828"


def ve_duong_di(store, dong_ket_qua, ten_file, tieu_de, cau_truy_van, cac_buoc_giai_thich, la_literal_dich):
    """Vẽ toàn bộ đồ thị, làm nổi bật đường đi sv_an -> trung gian -> đích lấy từ một dòng kết quả SELECT."""
    do_thi = ct.dung_do_thi(store)
    vi_tri_chuan = ct.bo_tri_phan_tang(do_thi)
    vi_tri = {d: (x * 10.0, (1 - y) * 6.0) for d, (x, y) in vi_tri_chuan.items()}

    dich = dong_ket_qua.get("dich", dong_ket_qua.get("ten"))
    duong_di = ["sv_an", dong_ket_qua["trung_gian"], dich]
    cac_canh_duong_di = [(duong_di[0], duong_di[1], dong_ket_qua["quan_he_1"]),
                         (duong_di[1], duong_di[2], dong_ket_qua["quan_he_2"])]
    for u, v, q in cac_canh_duong_di:  # kiểm tra đúng là cạnh có thật trong đồ thị dựng từ Store
        assert do_thi.has_edge(u, v) and do_thi[u][v]["quan_he"] == q, f"Cạnh {u}-{q}->{v} không có trong Store"
    vai_tro = {duong_di[0]: "bat_dau", duong_di[1]: "trung_gian", duong_di[2]: "dich"}

    fig = plt.figure(figsize=(13, 10), facecolor="white")
    ax = fig.add_axes([0.01, 0.39, 0.98, 0.55])
    ax.set_xlim(-1.4, 11.4)
    ax.set_ylim(-0.6, 6.6)
    ax.axis("off")
    fig.text(0.5, 0.965, tieu_de, ha="center", fontsize=15, fontweight="bold", color="#1F3A5F")

    cac_nhan = {}
    for dinh, du_lieu in do_thi.nodes(data=True):
        nhom = ct.NHOM_DINH[du_lieu["nhom"]]
        tren_duong_di = dinh in vai_tro
        la_lit = du_lieu["nhom"] == "literal"
        chu = '"' + textwrap.fill(dinh, 12) + '"' if la_lit else dinh
        cac_nhan[dinh] = ax.text(
            *vi_tri[dinh], chu, ha="center", va="center", fontsize=10 if tren_duong_di else 9,
            fontweight="bold", color="#1F2933" if tren_duong_di else "#8A94A0", zorder=4,
            bbox={"boxstyle": "round,pad=0.5,rounding_size=0.6", "fc": nhom["mau"],
                  "ec": MAU_VAI_TRO[vai_tro[dinh]] if tren_duong_di else nhom["vien"],
                  "lw": 3.4 if tren_duong_di else 1.0, "ls": "--" if la_lit else "-",
                  "alpha": 1.0 if tren_duong_di else 0.45})
    fig.canvas.draw()

    tap_canh = {(u, v) for u, v, _ in cac_canh_duong_di}
    for u, v, du_lieu in do_thi.edges(data=True):
        noi_bat = (u, v) in tap_canh
        ax.annotate("", xy=vi_tri[v], xytext=vi_tri[u], zorder=3 if noi_bat else 1, arrowprops={
            "arrowstyle": "-|>", "color": MAU_DUONG_DI if noi_bat else "#C9CFD6",
            "lw": 3.4 if noi_bat else 1.0, "mutation_scale": 20 if noi_bat else 11,
            "patchA": cac_nhan[u].get_bbox_patch(), "patchB": cac_nhan[v].get_bbox_patch(),
            "shrinkA": 1, "shrinkB": 1})
        xm, ym = (vi_tri[u][0] + vi_tri[v][0]) / 2, (vi_tri[u][1] + vi_tri[v][1]) / 2
        if noi_bat:
            so = [(a, b) for a, b, _ in cac_canh_duong_di].index((u, v)) + 1
            ax.text(xm, ym, f"({so}) {du_lieu['quan_he']}", ha="center", va="center", fontsize=10,
                    fontweight="bold", color=MAU_DUONG_DI, zorder=5,
                    bbox={"boxstyle": "round,pad=0.2", "fc": "white", "ec": MAU_DUONG_DI, "lw": 1.2})
        else:
            ax.text(xm, ym, du_lieu["quan_he"], ha="center", va="center", fontsize=7.5, color="#B7BEC7",
                    zorder=2, bbox={"boxstyle": "round,pad=0.1", "fc": "white", "ec": "none", "alpha": 0.9})

    chu_giai = [
        Patch(fc="white", ec=MAU_VAI_TRO["bat_dau"], lw=3, label="Đỉnh bắt đầu"),
        Patch(fc="white", ec=MAU_VAI_TRO["trung_gian"], lw=3, label="Đỉnh trung gian"),
        Patch(fc="white", ec=MAU_VAI_TRO["dich"], lw=3, label='Đỉnh đích (Literal)' if la_literal_dich else "Đỉnh đích"),
        Line2D([0], [0], color=MAU_DUONG_DI, lw=3, label="Cạnh đang truy vấn"),
        Line2D([0], [0], color="#C9CFD6", lw=1, label="Cạnh khác của đồ thị"),
    ]
    fig.legend(handles=chu_giai, loc="center", bbox_to_anchor=(0.5, 0.355), ncol=5, frameon=False, fontsize=9.5)

    # Khung giải thích: câu truy vấn và từng bước dò tìm
    ax_chu = fig.add_axes([0.03, 0.02, 0.94, 0.30])
    ax_chu.axis("off")
    ax_chu.add_patch(plt.Rectangle((0, 0), 1, 1, fc="#F6F8FA", ec="#D0D7DE", transform=ax_chu.transAxes))
    ax_chu.text(0.015, 0.93, "Câu truy vấn SPARQL", fontsize=10.5, fontweight="bold", va="top", color="#1F3A5F")
    ax_chu.text(0.015, 0.84, cau_truy_van, fontsize=9, va="top", family="DejaVu Sans Mono", color="#24292F")
    ax_chu.text(0.015, 0.50, "Các bước dò tìm", fontsize=10.5, fontweight="bold", va="top", color="#1F3A5F")
    ax_chu.text(0.015, 0.41, "\n".join(cac_buoc_giai_thich), fontsize=9.3, va="top", color="#24292F", linespacing=1.5)
    duong = os.path.join(THU_MUC, ten_file)
    fig.savefig(duong, dpi=150, facecolor="white")
    plt.close(fig)
    print("Đã lưu", duong)


def ve_anh_dau_ra(cac_dong, ten_file, tieu_de):
    """Hiển thị đoạn chữ đầu ra thật của chương trình dưới dạng ảnh kiểu cửa sổ dòng lệnh."""
    cao = 0.30 * len(cac_dong) + 0.9
    fig = plt.figure(figsize=(14, cao), facecolor="#1E1E2E")
    fig.text(0.015, 1 - 0.35 / cao, tieu_de, color="#89B4FA", fontsize=11, fontweight="bold", va="center")
    for i, dong in enumerate(cac_dong):
        mau = "#A6E3A1" if dong.strip().endswith("True") else "#F38BA8" if dong.strip().endswith("False") else "#CDD6F4"
        fig.text(0.015, 1 - (0.85 + 0.30 * i) / cao, dong, color=mau, fontsize=10.2,
                 family="DejaVu Sans", va="center")
    duong = os.path.join(THU_MUC, ten_file)
    fig.savefig(duong, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)
    print("Đã lưu", duong)


def main():
    store = ct.tv2_nap_du_lieu(ct.Store())
    bo_dem = io.StringIO()
    with contextlib.redirect_stdout(bo_dem):
        ket_qua = ct.tv4_truy_van_nang_cao(store)
    dong_chu = bo_dem.getvalue().splitlines()

    b1 = ket_qua["select"]["B1_sv_an_den_khoa"][0]
    ve_duong_di(
        store, b1, "hinh_4_1_duong_di_sv_an_den_khoa.png",
        "Hình 4.1. Đường đi sv_an → mon_ltdt → khoa_cntt",
        "SELECT ?quan_he_1 ?trung_gian ?quan_he_2 ?dich WHERE {\n"
        "    qlmh:sv_an ?quan_he_1 ?trung_gian .          # mẫu bộ ba 1\n"
        "    ?trung_gian ?quan_he_2 ?dich .               # mẫu bộ ba 2, dùng chung ?trung_gian\n"
        "    FILTER(?dich = qlmh:khoa_cntt)\n}",
        ["(1) Xuất phát từ đỉnh bắt đầu sv_an. Mẫu bộ ba 1 tìm cạnh đi ra từ sv_an: ?trung_gian = mon_ltdt, quan hệ dang_ky_hoc.",
         "(2) Từ đỉnh trung gian mon_ltdt, mẫu bộ ba 2 tìm cạnh đi ra tới ?dich; FILTER giữ lại đích khoa_cntt, quan hệ thuoc_khoa.",
         "(3) Hai mẫu dùng chung biến ?trung_gian nên nối thành một chuỗi: sv_an → mon_ltdt → khoa_cntt (1 dòng kết quả).",
         "Các đỉnh và cạnh mờ là phần còn lại của đồ thị TV1, không thuộc đường đi này."],
        False)

    b2 = ket_qua["select"]["B2_sv_an_den_ten_mon"][0]
    ve_duong_di(
        store, b2, "hinh_4_2_duong_di_sv_an_den_ten_mon.png",
        'Hình 4.2. Đường đi sv_an → mon_ltdt → "Lý thuyết đồ thị"',
        "SELECT ?quan_he_1 ?trung_gian ?quan_he_2 ?ten WHERE {\n"
        "    qlmh:sv_an ?quan_he_1 ?trung_gian .          # mẫu bộ ba 1\n"
        "    ?trung_gian ?quan_he_2 ?ten .                # mẫu bộ ba 2, dùng chung ?trung_gian\n"
        "    FILTER(isLiteral(?ten))                      # chỉ nhận đích là giá trị văn bản\n}",
        ["(1) Từ đỉnh bắt đầu sv_an, mẫu bộ ba 1 cho ?trung_gian = mon_ltdt qua quan hệ dang_ky_hoc.",
         '(2) Từ mon_ltdt, mẫu bộ ba 2 cho ?ten = "Lý thuyết đồ thị" qua quan hệ ten_mon.',
         "(3) Đích là Literal (ô nét đứt): giá trị văn bản gắn vào môn học, không phải thực thể có định danh.",
         "FILTER(isLiteral(?ten)) loại các đích là thực thể như khoa_cntt, hk1_2026, phong_b101."],
        True)

    chi_so_b = next(i for i, d in enumerate(dong_chu) if d.startswith("B. "))
    chi_so_a = next(i for i, d in enumerate(dong_chu) if d.startswith("A. "))
    ve_anh_dau_ra(dong_chu[chi_so_a:chi_so_b - 1] , "ket_qua_ask.png", "Kết quả chạy: python main.py (phần TV4, truy vấn ASK)")
    ve_anh_dau_ra(dong_chu[chi_so_b:], "ket_qua_select.png", "Kết quả chạy: python main.py (phần TV4, truy vấn SELECT)")


if __name__ == "__main__":
    main()
