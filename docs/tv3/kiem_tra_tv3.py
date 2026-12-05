"""Kiểm tra tự động phần TV3: các truy vấn SPARQL cơ bản SELECT, WHERE, OPTIONAL và FILTER.

Chạy từ thư mục gốc dự án:
    python docs/tv3/kiem_tra_tv3.py
"""

import contextlib
import io
import os
import sys

THU_MUC_TV3 = os.path.dirname(os.path.abspath(__file__))
THU_MUC_GOC = os.path.dirname(os.path.dirname(THU_MUC_TV3))
sys.path.insert(0, THU_MUC_GOC)
os.chdir(THU_MUC_GOC)

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from main import tv2_nap_du_lieu, tv3_truy_van_co_ban  # noqa: E402

with contextlib.redirect_stdout(io.StringIO()):
    store = tv2_nap_du_lieu()

bo_dem = io.StringIO()
with contextlib.redirect_stdout(bo_dem):
    ket_qua = tv3_truy_van_co_ban(store)

print("=" * 60)
print("KIỂM TRA TỰ ĐỘNG PHẦN TV3: TRUY VẤN SPARQL CƠ BẢN")
print("=" * 60)

# 1. Đỉnh kế cận đi ra từ mon_ltdt phải có đúng 4 cạnh
dinh_ke = ket_qua["dinh_ke_mon_ltdt"]
assert len(dinh_ke) == 4
assert {m["dinh_ke"] for m in dinh_ke} == {
    "phong_b101",
    "hk1_2026",
    "Lý thuyết đồ thị",
    "khoa_cntt",
}
print("1. Đỉnh kế cận của mon_ltdt: ĐẠT, đủ 4 cạnh đi ra.")

# 2. Danh sách sinh viên đăng ký môn học phải có đúng 3 dòng
dang_ky = ket_qua["sinh_vien_dang_ky"]
assert len(dang_ky) == 3
assert (dang_ky[0]["sv"], dang_ky[0]["ten_mon"]) == ("sv_an", "Lý thuyết đồ thị")
print("2. Kết hợp mẫu SELECT và WHERE cho sinh viên đăng ký: ĐẠT, đủ 3 dòng.")

# 3. OPTIONAL phải giữ lại mon_python với trạng thái Chưa xếp phòng
mon_cntt = {m["mon"]: m for m in ket_qua["mon_hoc_khoa_cntt"]}
assert set(mon_cntt) == {"mon_csd_lieu", "mon_ltdt", "mon_python"}
assert mon_cntt["mon_python"]["phong"] == "Chưa xếp phòng"
assert mon_cntt["mon_ltdt"]["phong"] == "phong_b101"
print("3. Truy vấn OPTIONAL cho phòng học: ĐẠT, giữ nguyên mon_python chưa xếp phòng.")

# 4. FILTER với CONTAINS và phép khác !=
loc_ten = [m["mon"] for m in ket_qua["loc_ten_mon"]]
assert loc_ten == ["mon_csd_lieu", "mon_python"]
ban_lop = ket_qua["ban_cung_lop_sv_an"]
assert len(ban_lop) == 1 and ban_lop[0]["ban_cung_lop"] == "sv_binh"
print("4. Truy vấn FILTER theo từ khóa và loại trừ đỉnh: ĐẠT.")

print("KẾT QUẢ: Tất cả kiểm tra TV3 đều đạt.")
