# Ghi chú bàn giao TV4

Nhánh Git: **`tv4`**. Phụ trách: truy vấn nâng cao `ASK` và đường đi nhiều đỉnh.

## 1. Đã thay đổi những gì

* **Nền code:** dùng bản `oxigraph-project-tv5` vì đây là bản đầy đủ nhất. Bản `main` là khung cũ: thiếu hàm đồ thị dùng chung (`dung_do_thi`, `bo_tri_phan_tang`, `NHOM_DINH`), các hàm TV5 bản mới, giao diện web và `docs/tv5`. Không có chức năng nào của `main` bị mất khi dùng bản TV5.
* **`main.py`:** thêm 2 hàm phụ `tv4_chay_ask`, `tv4_chay_select` và hằng `PREFIX_QLMH` (đặt ngay trên `tv4_truy_van_nang_cao`); bổ sung nhóm truy vấn A (ASK) và B (SELECT) vào vùng code của TV4. **Giữ nguyên** hai truy vấn có sẵn (ASK `sv_an`–`mon_ltdt`, SELECT chuỗi tới tên môn) và cách `main()` gọi hàm. Không sửa hàm của TV2, TV3, TV5.
* Hàm trả về `dict` `{"ask": {...}, "select": {...}}` để giao diện TV5 dùng lại được; chỉ đọc `Store`, không tạo Store mới.
* **`BAO_CAO_CHUNG.md`:** viết Phần 4 (4.1 đến 4.5), đổi trạng thái TV4 thành "Đã hoàn thành". **`TOM_TAT_ON_BAI.md`:** điền mục TV4 (5 ý).
* **`docs/tv4/`:** 2 hình đường đi, 2 ảnh kết quả, log kiểm thử, log chạy toàn bộ, 2 script (`ve_hinh_tv4.py`, `kiem_tra_tv4.py`).

## 2. Cách chạy và kiểm tra

```bash
pip install -r requirements.txt
python main.py                                   # xem phần TV4 (mục A và B)
python docs/tv4/kiem_tra_tv4.py | tee docs/tv4/kiem_tra_tv4.txt   # kiểm thử, phải ra "TẤT CẢ ĐẠT"
python docs/tv4/ve_hinh_tv4.py                   # vẽ lại 4 ảnh
```

Môi trường đã thử: Python 3.12, `pyoxigraph` 0.5.13 (`requirements.txt` không ghim phiên bản; nếu máy khác bị lỗi cú pháp thì kiểm tra phiên bản này).

## 3. Kết quả kiểm thử thực tế

| TH | Nội dung | Kết quả |
| :-: | :--- | :--- |
| 1 | ASK trực tiếp `sv_an` → `mon_ltdt` | `True` |
| 2 | ASK nhiều cạnh `sv_an` → `khoa_cntt` (mẫu bộ ba, dấu `/`, dấu `+`) | `True`, `True`, `True` |
| 3 | ASK `sv_an` → Literal `"Lý thuyết đồ thị"` | `True` |
| 4 | Không có đường đi: trực tiếp tới `mon_csd_lieu`; tới `phong_b102`; `khoa_cntt` → `sv_an` | `False`, `False`, `False` |
| 5 | SELECT lấy đỉnh trung gian và đích | `mon_ltdt`, `khoa_cntt`, `"Lý thuyết đồ thị"`; B3 4 đường, B4 2 đường, B5 5 đỉnh |
| 5b | Store sau khi chạy TV4 | vẫn 15 bộ ba, giống hệt trước |
| 6 | `python main.py` từ TV2 đến TV5 | mã thoát 0, đủ các phần, không Traceback |

Hai file ảnh `ket_qua_ask.png`, `ket_qua_select.png` là ảnh dựng từ **đúng đầu ra chữ** của chương trình (không phải ảnh chụp cửa sổ). Nếu thầy cô yêu cầu ảnh chụp màn hình thật, chạy `python main.py` rồi chụp phần TV4.

## 4. Gửi TV3 làm Slide

Hình dùng cho slide (đều trong `docs/tv4/`):

| File | Chú thích ngắn |
| :--- | :--- |
| `hinh_4_1_duong_di_sv_an_den_khoa.png` | Đường đi 2 cạnh `sv_an → mon_ltdt → khoa_cntt`; hai mẫu bộ ba nối nhau qua biến `?trung_gian`. |
| `hinh_4_2_duong_di_sv_an_den_ten_mon.png` | Đường đi tới Literal `"Lý thuyết đồ thị"`; ô nét đứt là giá trị văn bản, không phải thực thể. |
| `ket_qua_ask.png` | Kết quả ASK: 5 `True`/`False` cho quan hệ trực tiếp và đường đi, 3 `False` cho trường hợp không có đường đi. |
| `ket_qua_select.png` | Kết quả SELECT: đỉnh trung gian, đỉnh đích, đường đi 3 cạnh và giới hạn của Property Path. |

Đoạn chữ cho slide:

> **Truy vấn nâng cao (TV4).** Lệnh `ASK` trả lời đúng/sai việc hai đỉnh có đường đi hay không, ví dụ `sv_an` tới `khoa_cntt` là `True`, còn `khoa_cntt` về `sv_an` là `False` vì cạnh có hướng. Để lấy ra các đỉnh trên đường đi, ta dùng `SELECT` với nhiều mẫu bộ ba nối nhau qua một biến trung gian: `sv_an → mon_ltdt → khoa_cntt`. Property Path (`/`, `+`) kiểm tra được đường đi nhưng không trả về đỉnh trung gian.

## 5. Hướng dẫn Git (chưa push, do không có quyền vào kho)

```bash
git fetch origin
git switch -c tv4 origin/tv3      # nếu nhánh tv3 chưa có thì tách từ nhánh code mới nhất của nhóm
# chép vào đúng các file dưới đây, rồi:
git add main.py BAO_CAO_CHUNG.md TOM_TAT_ON_BAI.md GHI_CHU_BAN_GIAO_TV4.md docs/tv4
git commit -m "TV4: bổ sung ASK kiểm tra đường đi, SELECT đường đi nhiều đỉnh, báo cáo và hình minh họa"
git push -u origin tv4
```

Chỉ commit file thuộc TV4. Nếu gộp vào nhánh khác bị xung đột `main.py`, chỉ cần giữ phần thêm mới: hằng `PREFIX_QLMH`, hai hàm `tv4_chay_*` và thân hàm `tv4_truy_van_nang_cao`.

## 6. Hỏi đáp chuẩn bị bảo vệ

**Tại sao dùng ASK? ASK trả về gì?** Khi chỉ cần biết "có hay không" thì `ASK` gọn hơn `SELECT`. Nó chỉ trả về `True` hoặc `False`, không trả về dòng dữ liệu nào.

**Làm sao biết hai đỉnh có đường đi?** Viết các mẫu bộ ba nối tiếp nhau trong `ASK`; nếu Store tìm được dữ liệu khớp hết các mẫu thì kết quả là `True`. Ví dụ `sv_an dang_ky_hoc ?mon . ?mon thuoc_khoa khoa_cntt`. Với độ dài bất kỳ thì dùng Property Path dấu `+`.

**Vì sao phải kết hợp nhiều mẫu bộ ba trong SELECT?** Mỗi mẫu chỉ mô tả một cạnh. Đường đi nhiều cạnh cần nhiều mẫu, và chúng được nối thành chuỗi nhờ biến dùng chung (tân ngữ mẫu 1 là chủ ngữ mẫu 2).

**Đỉnh trung gian có vai trò gì?** Là điểm nối giữa hai cạnh. Không có nó (`mon_ltdt`) thì `sv_an` và `khoa_cntt` không liên hệ được vì không có cạnh trực tiếp.

**Truy vấn nhiều cạnh khác một cạnh thế nào?** Một cạnh chỉ đọc thông tin liền kề; nhiều cạnh suy ra thông tin gián tiếp, như sinh viên thuộc khoa nào, nhờ nối các cạnh qua đỉnh trung gian.

**Giới hạn của SPARQL khi lấy toàn bộ đường đi?** Property Path (`+`, `*`) chỉ cho biết đỉnh nào đến được, không trả về các đỉnh trung gian. Muốn lấy đỉnh trung gian bằng `SELECT` thì phải biết trước số cạnh và viết từng mẫu. Tìm đường đi ngắn nhất độ dài tùy ý nên dùng `networkx` như TV5.

**`(!qlmh:khong_ton_tai)+` nghĩa là gì?** Đi một hay nhiều bước theo bất kỳ quan hệ nào, trừ quan hệ `khong_ton_tai` (không có trong dữ liệu). Đây là cách viết "mọi quan hệ" mà không cần liệt kê 6 tên quan hệ.

**Literal khác thực thể thế nào?** Thực thể (`mon_ltdt`) có định danh URI và có thể có cạnh đi ra; Literal (`"Lý thuyết đồ thị"`) chỉ là giá trị văn bản ở cuối đường, không có cạnh đi ra. `isLiteral(?ten)` dùng để chọn đích là Literal.

**Vì sao `khoa_cntt` → `sv_an` là `False` dù có đường `sv_an` → `khoa_cntt`?** Đồ thị RDF có hướng, truy vấn đi theo chiều Chủ ngữ → Tân ngữ.
