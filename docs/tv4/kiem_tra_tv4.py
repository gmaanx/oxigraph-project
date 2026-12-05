"""TV4: kiểm thử tự động hàm tv4_truy_van_nang_cao. Chạy từ thư mục gốc dự án:
    python docs/tv4/kiem_tra_tv4.py | tee docs/tv4/kiem_tra_tv4.txt
Mỗi trường hợp in: câu truy vấn, kết quả thực tế, ý nghĩa, kết luận (ĐẠT / KHÔNG ĐẠT).
"""
import contextlib
import io
import os
import subprocess
import sys

GOC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
sys.path.insert(0, GOC)
import main as ct

so_that_bai = 0


def ghi(stt, ten, cau, thuc_te, ky_vong, y_nghia):
    global so_that_bai
    dat = thuc_te == ky_vong
    so_that_bai += 0 if dat else 1
    print(f"\n--- Trường hợp {stt}: {ten}")
    print("Truy vấn :", " ".join(cau.split()))
    print("Kết quả  :", thuc_te)
    print("Ý nghĩa  :", y_nghia)
    print("Kết luận :", "ĐẠT" if dat else f"KHÔNG ĐẠT (kỳ vọng {ky_vong})")


store = ct.tv2_nap_du_lieu(ct.Store())
truoc = set(store)  # ảnh chụp toàn bộ bộ ba trước khi chạy TV4

with contextlib.redirect_stdout(io.StringIO()):
    kq = ct.tv4_truy_van_nang_cao(store)

ghi(1, "ASK quan hệ trực tiếp sv_an -> mon_ltdt",
    "ASK { qlmh:sv_an qlmh:dang_ky_hoc qlmh:mon_ltdt . }", kq["ask"]["A1_truc_tiep"], True,
    "Có đúng một cạnh dang_ky_hoc nối thẳng hai đỉnh.")
ghi(2, "ASK đường đi nhiều cạnh sv_an -> khoa_cntt",
    "ASK { qlmh:sv_an qlmh:dang_ky_hoc ?mon . ?mon qlmh:thuoc_khoa qlmh:khoa_cntt . }",
    (kq["ask"]["A2_hai_canh_mau_ba"], kq["ask"]["A2b_hai_canh_property_path"], kq["ask"]["A4_do_dai_tuy_y"]),
    (True, True, True),
    "Có đường 2 cạnh qua mon_ltdt; cách ghép mẫu bộ ba, Property Path dấu / và dấu + cho cùng kết luận.")
ghi(3, "ASK đường đi sv_an -> Literal \"Lý thuyết đồ thị\"",
    "ASK { qlmh:sv_an qlmh:dang_ky_hoc ?mon . ?mon qlmh:ten_mon \"Lý thuyết đồ thị\" . }",
    kq["ask"]["A3_toi_literal"], True, "Từ sv_an đi được tới giá trị văn bản tên môn qua mon_ltdt.")
ghi(4, "ASK trường hợp không có đường đi",
    "ASK { qlmh:sv_an qlmh:dang_ky_hoc qlmh:mon_csd_lieu . } / ASK { sv_an (!x)+ phong_b102 } / ASK { khoa_cntt (!x)+ sv_an }",
    (kq["ask"]["A5_khong_co_truc_tiep"], kq["ask"]["A5b_khong_co_duong_di"], kq["ask"]["A5c_nguoc_chieu"]),
    (False, False, False),
    "Không có cạnh trực tiếp, không có đường đi tới phong_b102, và cạnh có hướng nên không đi ngược khoa_cntt -> sv_an.")

b1 = kq["select"]["B1_sv_an_den_khoa"]
b2 = kq["select"]["B2_sv_an_den_ten_mon"]
ghi(5, "SELECT lấy đỉnh trung gian và đỉnh đích",
    "SELECT ?quan_he_1 ?trung_gian ?quan_he_2 ?dich WHERE { qlmh:sv_an ?quan_he_1 ?trung_gian . ?trung_gian ?quan_he_2 ?dich . FILTER(...) }",
    ([(d["quan_he_1"], d["trung_gian"], d["quan_he_2"], d["dich"]) for d in b1],
     [(d["quan_he_1"], d["trung_gian"], d["quan_he_2"], d["ten"]) for d in b2],
     len(kq["select"]["B3_moi_duong_di_2_canh"]), [d["mon_cung_khoa"] for d in kq["select"]["B4_ba_canh"]],
     len(kq["select"]["B5_property_path"])),
    ([("dang_ky_hoc", "mon_ltdt", "thuoc_khoa", "khoa_cntt")],
     [("dang_ky_hoc", "mon_ltdt", "ten_mon", "Lý thuyết đồ thị")],
     4, ["mon_csd_lieu", "mon_python"], 5),
    "Lấy đúng đỉnh trung gian mon_ltdt, đỉnh đích và tên hai quan hệ; B3 có 4 đường 2 cạnh, B4 có 2 đường 3 cạnh, B5 chỉ trả 5 đỉnh đích.")

so_bo_ba_sau = set(store)
ghi("5b", "Store không bị thay đổi sau khi chạy TV4", "so sánh tập bộ ba trước và sau",
    (len(so_bo_ba_sau), so_bo_ba_sau == truoc), (15, True), "Chỉ đọc, không ghi vào Store.")

tien_trinh = subprocess.run([sys.executable, "main.py"], cwd=GOC, capture_output=True, text=True, encoding="utf-8")
dau_ra = tien_trinh.stdout
ghi(6, "Chạy liên tục python main.py (TV2 -> TV5)", "python main.py",
    (tien_trinh.returncode, all(m in dau_ra for m in (
        "PHẦN TV2", "PHẦN TV3", "PHẦN TV4", "PHẦN TV5 MỞ RỘNG 1", "PHẦN TV5 MỞ RỘNG 2", "PHẦN TV5 MỞ RỘNG 3",
        "Hoàn tất toàn bộ chương trình."))),
    (0, True), "Mã thoát 0 và đủ các phần TV2, TV3, TV4, TV5; không có Traceback.")

print("\nTỔNG KẾT:", "TẤT CẢ ĐẠT" if so_that_bai == 0 else f"{so_that_bai} trường hợp KHÔNG ĐẠT")
sys.exit(1 if so_that_bai else 0)
