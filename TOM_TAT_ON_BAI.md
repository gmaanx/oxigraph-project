# Bản tóm tắt ôn bài thuyết trình và vấn đáp cho cả nhóm

Tài liệu này tổng hợp ngắn gọn mạch chạy từ đầu đến cuối của đồ án, tóm tắt phần việc riêng của từng thành viên và các câu hỏi giảng viên thường hỏi để cả 5 bạn đọc hiểu nhanh trước buổi thuyết trình.

## 1. Bức tranh tổng thể luồng dữ liệu xuyên suốt 5 phần

Toàn bộ chương trình trong [main.py](main.py) và giao diện web [giao_dien_web.py](giao_dien_web.py) đi theo một đường thẳng duy nhất:

1. **TV1 — Minh Khôi:** Thiết kế mô hình dữ liệu RDF cho bài toán Quản lý môn học gồm **12 thực thể**, **3 giá trị `Literal`**, **6 loại quan hệ**, tổng cộng **15 bộ ba** Chủ ngữ – Vị ngữ – Tân ngữ trong [DATA_TV1.md](DATA_TV1.md).
2. **TV2 — Nhật Mai:** Cài đặt `pyoxigraph`, viết hàm `tv2_nap_du_lieu(store)` chuyển 15 bộ ba của TV1 thành đối tượng `Quad` chứa `NamedNode` và `Literal`, nạp lô vào `Store` bằng `store.extend(...)` rồi trả về `store`.
3. **TV3 — Duy Lợi:** Nhận `store` từ TV2, viết hàm `tv3_truy_van_co_ban(store)` chạy các truy vấn SPARQL cơ bản dùng `SELECT`, `WHERE`, `OPTIONAL`, `FILTER` để tìm đỉnh kế cận và lọc dữ liệu; đồng thời xây dựng giao diện web tương tác và Slide phần 2.
4. **TV4 — Vân Lâm:** Nhận `store` từ TV2, viết hàm `tv4_truy_van_nang_cao(store)` dùng lệnh `ASK` kiểm tra tính liên thông đúng/sai giữa hai đỉnh, ghép nhiều mẫu bộ ba và Property Path (`/`, `+`) để tìm đường đi qua nhiều đỉnh trung gian kèm 4 hình minh họa.
5. **TV5 — Gia Mẫn:** Dựng khung Git, điều phối gộp mã nguồn, phát triển chuyên sâu 3 phần mở rộng khai thác đặc sản của Oxigraph (`tv5_mo_rong_1_ve_do_thi` + suy diễn `SPARQL CONSTRUCT` + xuất 5 chuẩn W3C; `tv5_mo_rong_2_do_toc_do` đo nhân Rust `bulk_extend`, chỉ mục `POSG` `quads_for_pattern` và lưu đĩa `RocksDB`; `tv5_mo_rong_3_duong_di_ngan_nhat` đối sánh `BFS` với `Dijkstra` đọc trọng số `RDF-star`, `Named Graphs`, `SPARQL Update` và sắp xếp `Tô-pô`), đồng bộ báo cáo tổng và tài liệu ôn bài.

---

## 2. Tóm tắt phần việc riêng của từng thành viên

### Mục TV1 — Minh Khôi: Lý thuyết RDF và bảng dữ liệu mẫu

* **Phần mềm & mô hình:** Oxigraph là hệ quản trị cơ sở dữ liệu đồ thị hỗ trợ mô hình dữ liệu chuẩn **RDF** và ngôn ngữ truy vấn **SPARQL**, tích hợp vào Python qua thư viện `pyoxigraph`.
* **Ánh xạ lý thuyết đồ thị:** Mỗi bộ ba `Subject – Predicate – Object` biểu diễn một cạnh có hướng nối từ đỉnh bắt đầu `Subject` sang đỉnh kết thúc hoặc giá trị `Object`, với tên cạnh là `Predicate`.
* **Quy mô bộ dữ liệu mẫu:** Bài toán Quản lý môn học gồm **12 thực thể có định danh** (3 sinh viên, 3 môn học, 2 giảng viên, 1 khoa, 1 học kỳ, 2 phòng học) và **3 giá trị `Literal`** (tên tiếng Việt của 3 môn học), tạo thành **15 bộ ba RDF**.
* **6 loại cạnh quan hệ:** `dang_ky_hoc`, `ten_mon` (dẫn tới `Literal`), `giang_day`, `thuoc_khoa`, `mo_trong_hoc_ky` và `hoc_tai_phong`.
* **Tài liệu đối chiếu:** Bảng dữ liệu tại [DATA_TV1.md](DATA_TV1.md), sơ đồ tại `docs/tv1/hinh_1_1_so_do_rdf.png` và Phần 1 báo cáo.

### Mục TV2 — Nhật Mai: Cài đặt `pyoxigraph` và nạp dữ liệu vào `Store`

* **Thiết lập môi trường:** Tạo môi trường ảo `.venv`, cài thư viện từ `requirements.txt` (`pyoxigraph`, `networkx`, `matplotlib`, `pyvis`) và chạy kiểm chứng không lỗi phụ thuộc.
* **Cơ chế hàm `tv2_nap_du_lieu(store=None)`:** Tự khởi tạo `Store()` trong bộ nhớ RAM nếu chưa truyền vào, hoặc nhận kho có sẵn, nạp dữ liệu rồi trả lại chính `store` đó cho TV3, TV4, TV5 dùng tiếp.
* **Ánh xạ kiểu dữ liệu RDF:** Chủ ngữ và vị ngữ luôn bọc trong `NamedNode(BASE_URI + ten)` với tiền tố chung `http://ueh.edu.vn/qlmh/`; tân ngữ dùng `NamedNode` cho thực thể và dùng `Literal(...)` cho 3 tên môn học tiếng Việt.
* **Nạp lô không trùng lặp:** Đóng gói từng dòng thành `Quad(chu_ngu, vi_ngu, tan_ngu)` đưa vào đồ thị mặc định qua `store.extend(...)` trong một giao dịch; `Store` tự loại bỏ bộ ba trùng và giữ nguyên dữ liệu cũ nếu gọi lại hàm.
* **Tài liệu đối chiếu:** Hàm `tv2_nap_du_lieu` trong [main.py](main.py), script kiểm thử `docs/tv2/kiem_tra_tv2.py` và [GHI_CHU_BAN_GIAO_TV2.md](GHI_CHU_BAN_GIAO_TV2.md).

### Mục TV3 — Duy Lợi: Ngôn ngữ SPARQL, truy vấn cơ bản và giao diện tương tác

* **Nguyên lý SPARQL:** Truy vấn bằng cách **so khớp mẫu đồ thị con** chứa các biến bắt đầu bằng dấu `?` (như `?sv`, `?mon`) trong khối `WHERE` với các bộ ba đang lưu trong `Store`, sau đó trích xuất các biến cần lấy qua `SELECT`.
* **Tìm đỉnh kế cận & ghép mẫu:** Cố định `qlmh:mon_ltdt ?quan_he ?dinh_ke` để lấy đủ 4 đỉnh kề đi ra từ môn Lý thuyết đồ thị; dùng biến chung `?mon` nối hai mẫu bộ ba để lấy danh sách 3 lượt sinh viên đăng ký kèm tên môn.
* **Xử lý khuyết cạnh với `OPTIONAL`:** Liệt kê cả 3 môn thuộc `khoa_cntt` kèm giảng viên và phòng học; nhờ `OPTIONAL`, môn `mon_python` chưa xếp phòng vẫn được giữ lại với nhãn `"Chưa xếp phòng"` thay vì bị loại bỏ.
* **Lọc điều kiện với `FILTER`:** Minh họa lọc chuỗi bằng `CONTAINS` tìm môn có chữ `"Python"` hoặc `"dữ liệu"`, và lọc loại trừ `FILTER(?ban_cung_lop != qlmh:sv_an)` để tìm bạn học chung môn với `sv_an` là `sv_binh`.
* **Giao diện web cục bộ:** Chạy `python giao_dien_web.py` mở máy chủ chuẩn Python không cần cài thêm thư viện, cho phép kéo thả đồ thị, tìm đường đi, đo hiệu năng và gõ chạy SPARQL trực tiếp trên trình duyệt.

### Mục TV4 — Vân Lâm: Truy vấn nâng cao `ASK` và đường đi nhiều cạnh

* **Kiểm tra liên thông bằng `ASK`:** Chỉ trả về `True` hoặc `False` thông qua `bool(store.query(...))`. Kiểm chứng cả cạnh trực tiếp (`sv_an` → `mon_ltdt`: `True`), đường đi nhiều bước (`sv_an` → `khoa_cntt`: `True`) và 3 trường hợp `False` (không đăng ký, khác nhánh phòng học, đi ngược chiều cạnh từ `khoa_cntt` về `sv_an`).
* **Hai cách viết đường đi nhiều cạnh:** Ghép các mẫu bộ ba nối tiếp qua biến chung (`qlmh:sv_an qlmh:dang_ky_hoc ?mon . ?mon qlmh:thuoc_khoa qlmh:khoa_cntt`) hoặc dùng Property Path dấu `/` cho số cạnh cố định và dấu `+` cho độ dài bất kỳ.
* **Bóc tách đỉnh trung gian bằng `SELECT`:** Đặt biến ở cả cạnh lẫn đỉnh trung gian (`?quan_he_1`, `?trung_gian`, `?quan_he_2`, `?dich`) để in rõ từng chặng như `sv_an --[dang_ky_hoc]--> mon_ltdt --[thuoc_khoa]--> khoa_cntt` và dùng `FILTER(isLiteral(?ten))` khi đích là văn bản.
* **Điểm khác biệt cốt lõi cần nhớ:** Toán tử Property Path `+` chỉ trả về **đỉnh đích đến được** chứ không cho biết đã đi qua những đỉnh trung gian nào; muốn lấy đỉnh trung gian bằng SPARQL phải khai báo tường minh từng bước cạnh.
* **Tài liệu đối chiếu:** Hàm `tv4_truy_van_nang_cao` trong [main.py](main.py), 4 hình minh họa và bộ kiểm thử `docs/tv4/kiem_tra_tv4.py`.

### Mục TV5 — Gia Mẫn: Khung dự án, 3 phần mở rộng chuyên sâu Oxigraph và tổng hợp báo cáo

* **Mở rộng 1 — Trực quan hóa, suy diễn `SPARQL CONSTRUCT` & xuất chuẩn W3C:** Quét `Store` sang `nx.DiGraph` (hỗ trợ cả `DefaultGraph`, `NamedGraph` và trọng số `RDF-star`), phân loại 7 nhóm màu, bố trí phân tầng 3 cột ít cắt cạnh để xuất `do_thi_mon_hoc.png` và `do_thi_mon_hoc.html`. Bổ sung `tv5_suy_dien_construct` dùng lệnh `CONSTRUCT` tự động suy diễn **7 cạnh tri thức ẩn** (`hoc_cung_lop`, `day_sinh_vien`, `hoc_tai_khoa`) từ 15 bộ ba gốc và `tv5_xuat_dinh_dang_rdf` xuất đủ **5 chuẩn W3C** (`Turtle`, `TriG`, `N-Triples`, `N-Quads`, `JSON-LD`).
* **Mở rộng 2 — Thực nghiệm tốc độ nhân Rust, chỉ mục `POSG` & lưu đĩa `RocksDB` (`tv5_mo_rong_2_do_toc_do`):** Trên 5.000 bộ ba giả lập, đối chiếu 3 chế độ nạp (`add` ~`6.27 ms`, `extend` ~`5.89 ms`, `bulk_extend` nhân Rust ~`6.26 ms`), so sánh truy vấn `SPARQL SELECT` (~`0.08 ms`) với quét trực tiếp cây chỉ mục `POSG` qua `quads_for_pattern` (~`0.034 ms`, nhanh gấp ~2,3 lần), đồng thời kiểm chứng động cơ **`RocksDB`** ghi xuống ổ đĩa (5 tệp `.sst`, `710.4 KB`), đóng kho và mở lại `Store.read_only` bảo toàn **100%** (5.000/5.000 bộ ba).
* **Mở rộng 3 — `BFS` vs `Dijkstra` trên trọng số `RDF-star`, `Named Graphs`, `SPARQL Update` & `Tô-pô`:** Khai thác chuẩn **RDF 1.2 / RDF-star** (`<<?s ?p ?o>> qlmh:trong_so ?w`) gắn trọng số độ khó lên cạnh tiên quyết và **2 `Named Graphs`** (`hk1_2026`, `hk2_2026`). Chứng minh sự khác biệt giữa `BFS` (chọn đường 2 bước nhưng tổng trọng số `10.0`) và `Dijkstra` (chọn đường 3 bước tối ưu tổng trọng số `7.0`), kết hợp `tv5_thu_tu_hoc_topo` chia 4 chặng học tuần tự (bắt chu trình tự động khi thêm/xóa cạnh sống bằng `SPARQL Update`).
* **Tài liệu đối chiếu:** Các hàm `tv5_*` trong [main.py](main.py), `docs/tv5/kiem_tra_tv5.py`, báo cáo tổng hợp [BAO_CAO_CHUNG.md](BAO_CAO_CHUNG.md) và file Word `BAO_CAO_DO_AN_OXIGRAPH.docx`.

---

## 3. Lệnh chạy nhanh khi lên bảng thuyết trình & Demo

```bash
# 1. Chạy một mạch toàn bộ chương trình dòng lệnh từ TV2 đến TV5
python main.py

# 2. Mở giao diện web trực quan trên trình duyệt (mặc định cổng 8000)
python giao_dien_web.py
```

---

## 4. Các câu hỏi vấn đáp giảng viên thường hỏi nhất

1. **Hỏi: Vì sao đồ thị có 12 thực thể nhưng khi vẽ bằng NetworkX lại hiện 15 đỉnh?**
   * **Đáp:** Vì trong RDF, 3 giá trị văn bản `Literal` (`"Lý thuyết đồ thị"`, `"Cơ sở dữ liệu"`, `"Lập trình Python"`) nằm ở vị trí Tân ngữ (`Object`) cuối cạnh `ten_mon`. Khi biểu diễn trực quan mọi bộ ba thành cạnh nối Chủ ngữ → Tân ngữ, 3 `Literal` này tạo thành 3 nút lá viền nét đứt bên cạnh 12 đỉnh thực thể viền liền, tổng cộng là 15 đỉnh và 15 cạnh.
2. **Hỏi: Sự khác nhau giữa `NamedNode` và `Literal` trong PyOxigraph là gì?**
   * **Đáp:** `NamedNode` đại diện cho một tài nguyên hoặc mối quan hệ có mã định danh IRI duy nhất (có thể làm cả Chủ ngữ, Vị ngữ hoặc Tân ngữ để nối tiếp sang cạnh khác), còn `Literal` chỉ là giá trị dữ liệu thô như chuỗi chữ hoặc con số, chỉ đứng ở vị trí Tân ngữ (nút lá, không có cạnh đi ra).
3. **Hỏi: Vì sao trong `Quad(s, p, o)` tên gọi là bộ bốn (Quad) trong khi lý thuyết RDF gọi là bộ ba (Triple)?**
   * **Đáp:** Oxigraph quản lý một tập hợp đồ thị (RDF Dataset), thành phần thứ 4 của `Quad` là tên đồ thị con (`graph_name`). Khi bỏ trống thành phần thứ 4 như trong code của nhóm, bộ ba tự động được lưu vào đồ thị mặc định (`DefaultGraph`).
4. **Hỏi: Lệnh `ASK` khác lệnh `SELECT` ở điểm nào?**
   * **Đáp:** `ASK` chỉ kiểm tra sự tồn tại của mẫu khớp và dừng ngay khi tìm thấy kết quả đầu tiên để trả về `True` hoặc `False`, rất nhanh khi chỉ cần kiểm tra liên thông; còn `SELECT` tìm tất cả các phép gán thỏa mãn và trả về bảng giá trị của các biến.
5. **Hỏi: Vì sao từ `sv_an` có đường đi tới `khoa_cntt` nhưng từ `khoa_cntt` về `sv_an` lại ra `False`? Và vì sao `sv_an` không có đường đi có hướng tới `gv_minh`?**
   * **Đáp:** Vì đồ thị RDF là **đồ thị có hướng**. Mọi cạnh đều đi từ `sv_an` → `mon_ltdt` → `khoa_cntt` nên không thể đi ngược mũi tên từ `khoa_cntt` về `sv_an`. Tương tự, cạnh `giang_day` có chiều đi từ `gv_minh` → `mon_ltdt` (ngược chiều với `sv_an` → `mon_ltdt`), nên chỉ khi bật chế độ vô hướng (`vo_huong=True`) mới đi qua `mon_ltdt` tới `gv_minh` được.
6. **Hỏi: Đã có SPARQL Property Path (`+`) rồi, tại sao Phần 5 vẫn cần thuật toán `shortest_path` và `dijkstra_path` của NetworkX?**
   * **Đáp:** Toán tử `+` trong SPARQL chỉ cho biết đỉnh đích nào đến được từ đỉnh nguồn, hoàn toàn **không trả về danh sách các đỉnh trung gian, không tìm đường ít cạnh nhất và không cộng tối ưu trọng số cạnh**. Chuyển sang `nx.DiGraph` mới chạy được cả `BFS` (ít bước cạnh nhất) lẫn `Dijkstra` (tổng trọng số `RDF-star` nhỏ nhất) và sắp xếp `Tô-pô` phát hiện chu trình.
7. **Hỏi: Chủ đề chính của nhóm là Oxigraph — vậy Oxigraph mạnh ở điểm nào so với các thư viện RDF thuần Python như `RDFLib` hay CSDL đồ thị khác?**
   * **Đáp:** Oxigraph có 4 điểm mạnh cốt lõi mà nhóm đã kiểm chứng thực nghiệm trong Phần 5:
     1. **Nhân viết bằng Rust & động cơ lưu trữ RocksDB:** Tốc độ nạp khối `bulk_extend` hàng ngàn bộ ba chỉ vài mili-giây và lưu bền vững xuống ổ đĩa thành các tệp `.sst` (tắt chương trình mở lại bằng `Store.read_only` vẫn bảo toàn 100%).
     2. **Hệ thống cây chỉ mục hoán vị bộ bốn (`SPOG`, `POSG`, `OSPG`, `GSPO`):** Cho phép tra cứu theo bất kỳ chiều nào (chủ ngữ, vị ngữ hay tân ngữ) mà không phải quét toàn bộ kho; gọi thẳng `quads_for_pattern` chỉ mất ~`0.034 ms`.
     3. **Tuân thủ trọn bộ chuẩn W3C & RDF 1.2 (`RDF-star`):** Hỗ trợ `SELECT`, `ASK`, `CONSTRUCT` (suy diễn cạnh mới), `SPARQL Update` (`INSERT DATA` / `DELETE`), `Named Graphs` (quản lý nhiều đồ thị con theo học kỳ) và xuất trực tiếp 5 định dạng `Turtle`, `TriG`, `N-Triples`, `N-Quads`, `JSON-LD`.
     4. **Triển khai nhúng siêu gọn (`pyoxigraph`):** Cài một gói duy nhất, không cần dựng máy chủ Java/Docker nặng nề như Jena Fuseki hay GraphDB.
8. **Hỏi: Vì sao RDF truyền thống khó chạy thuật toán Dijkstra và nhóm đã giải quyết bằng tính năng gì của Oxigraph?**
   * **Đáp:** Một bộ ba RDF chuẩn chỉ có `Chủ ngữ – Vị ngữ – Tân ngữ`, không có trường lưu trọng số trên cạnh như Property Graph. Nhóm khai thác chuẩn **RDF 1.2 / RDF-star** của Oxigraph với cú pháp `<<?mon_truoc qlmh:tien_quyet ?mon_sau>> qlmh:trong_so 2.0` để gắn trực tiếp trọng số lên từng cạnh, nhờ đó thuật toán `Dijkstra` tìm được lộ trình học 3 bước có tổng độ khó `7.0` tối ưu hơn đường tắt 2 bước của `BFS` (`10.0`).
