# Tóm tắt ôn bài thuyết trình cho cả nhóm

Tài liệu này giúp cả 5 thành viên hiểu nhanh luồng chạy từ đầu đến cuối của đồ án, sẵn sàng trả lời và thuyết trình khi giảng viên gọi ngẫu nhiên bất kỳ ai trong nhóm.

## Bức tranh tổng thể luồng dữ liệu

Dữ liệu đi theo một đường thẳng xuyên suốt 5 thành viên:

1. TV1 thiết kế bảng các bộ ba Chủ ngữ, Vị ngữ, Tân ngữ về chủ đề Quản lý môn học.
2. TV2 chuyển từng dòng trong bảng của TV1 thành đối tượng `Quad` chứa `NamedNode` và `Literal`, rồi nạp vào kho `Store` của Oxigraph và trả về `store`.
3. TV3 nhận `store` từ TV2, chạy truy vấn SPARQL `SELECT` với `WHERE` để lấy thông tin chi tiết và tìm các đỉnh kế cận.
4. TV4 nhận `store` từ TV2, chạy truy vấn `ASK` để kiểm tra có liên thông giữa hai đỉnh hay không và tìm đường đi qua nhiều cạnh nối tiếp nhau.
5. TV5 nhận `store` để vẽ đồ thị có hướng ra ảnh và file HTML, tìm đường đi ngắn nhất giữa hai đỉnh, đồng thời chạy thêm hàm đo tốc độ nạp và truy vấn 5000 bộ ba giả lập.

---

## Phần tóm tắt riêng của từng thành viên

Mỗi thành viên sau khi viết xong code của mình hãy tự điền lại 3 đến 5 dòng thật ngắn gọn giải thích phần việc mình đã làm vào đúng mục bên dưới.

### Mục TV1: Lý thuyết RDF và bảng dữ liệu mẫu

* Ý 1: Oxigraph là hệ quản trị cơ sở dữ liệu đồ thị hỗ trợ mô hình RDF và ngôn ngữ truy vấn SPARQL. Trong đồ án, nhóm sử dụng thư viện PyOxigraph trên Python để lưu trữ và truy vấn dữ liệu RDF.

* Ý 2: RDF biểu diễn thông tin bằng bộ ba Subject – Predicate – Object. Subject là chủ ngữ, Predicate là quan hệ có hướng và Object là đối tượng kết thúc hoặc giá trị Literal.

* Ý 3: Nhóm chọn ví dụ quản lý môn học tại trường đại học, xây dựng mô hình gồm 12 thực thể có định danh và 3 giá trị Literal, với tổng cộng 15 bộ ba RDF.

* Ý 4: Các quan hệ chính gồm đăng ký học (dang_ky_hoc), giảng dạy (giang_day), thuộc khoa (thuoc_khoa), mở trong học kỳ (mo_trong_hoc_ky) và học tại phòng (hoc_tai_phong). Quan hệ ten_mon dùng để biểu diễn tên môn học dưới dạng Literal.

* Ý 5: TV1 chịu trách nhiệm xây dựng sơ đồ đồ thị, bảng dữ liệu mẫu và bàn giao cho TV2. TV2 sử dụng PyOxigraph để chuyển các định danh thực thể thành NamedNode, các giá trị văn bản thành Literal và nạp dữ liệu vào Store.
### Mục TV2: Nạp dữ liệu vào Oxigraph Store

* Em tạo môi trường ảo `.venv`, cài thư viện bằng `python -m pip install -r requirements.txt`, rồi chạy chương trình bằng `.venv/bin/python main.py` trên macOS.
* Hàm `tv2_nap_du_lieu(store=None)` tạo kho trong bộ nhớ nếu chưa có, hoặc nhận và trả lại chính kho được truyền vào để TV3 đến TV5 dùng tiếp.
* Em chuyển đủ 15 bộ ba của TV1 thành `Quad`: chủ ngữ và vị ngữ là `NamedNode` dùng chung `BASE_URI`; tân ngữ là `NamedNode` hoặc `Literal` cho ba tên môn tiếng Việt.
* Em dùng `store.extend(...)` để nạp cả lô trong một giao dịch. Store giữ dữ liệu đã có và tự loại bộ ba trùng; gọi lại hàm trên kho mẫu vẫn có 15 bộ ba.
* Kết quả mong đợi: TV3 tìm được tên môn `Lý thuyết đồ thị` của `sv_an`, TV4 kiểm tra bằng `ASK` trả về `True`, và TV5 tiếp tục vẽ đồ thị, tìm đường đi.

Ghi chú bàn giao và lệnh tái kiểm tra: [GHI_CHU_BAN_GIAO_TV2.md](GHI_CHU_BAN_GIAO_TV2.md). Hai ảnh minh chứng nằm trong `docs/tv2/`: `cai_dat_pyoxigraph.png` và `kiem_tra_nap_du_lieu.png`.

### Mục TV3: Truy vấn SPARQL cơ bản SELECT và WHERE

* SPARQL truy vấn bằng cách đối chiếu mẫu bộ ba chứa biến dấu hỏi chấm như `?mon`, `?sv` trong khối `WHERE` với đồ thị có hướng đang lưu trong `Store` của Oxigraph, rồi lấy ra các biến cần thiết qua từ khóa `SELECT`.
* Hàm `tv3_truy_van_co_ban(store)` nhận `store` có 15 bộ ba từ TV2, khai báo `PREFIX qlmh:` cho gọn đường dẫn và gọi `store.query(...)` để duyệt qua từng dòng kết quả trả về.
* Truy vấn tìm đỉnh kế cận cố định đỉnh gốc `qlmh:mon_ltdt` và đặt biến ở cạnh cùng đỉnh đích, lấy ra đủ 4 đỉnh kề đi ra gồm `phong_b101`, `hk1_2026`, `khoa_cntt` và tên môn `Lý thuyết đồ thị`.
* Truy vấn ghép nhiều mẫu kết hợp `OPTIONAL` liệt kê đủ cả 3 môn của `khoa_cntt` kèm giảng viên và phòng học, trong đó `mon_python` chưa có cạnh phòng học vẫn được giữ lại với nhãn `Chưa xếp phòng`.
* Truy vấn dùng `FILTER` minh họa hai kiểu lọc thực tế: lọc văn bản bằng `CONTAINS` tìm các môn chứa chữ `Python` hoặc `dữ liệu`, và lọc loại trừ `!=` để tìm bạn học chung môn với `sv_an` là `sv_binh`.

### Mục TV4: Truy vấn nâng cao ASK và chuỗi nhiều cạnh

* Ý 1: `ASK` chỉ trả về `True` hoặc `False` để kiểm tra có tồn tại dữ liệu khớp hay không. TV4 dùng nó để hỏi "có đường đi giữa hai đỉnh không", ví dụ `sv_an` tới `mon_ltdt` là `True`, `sv_an` tới `phong_b102` là `False`.
* Ý 2: Đường đi nhiều cạnh được kiểm tra bằng cách ghép các mẫu bộ ba dùng chung một biến (`sv_an dang_ky_hoc ?mon . ?mon thuoc_khoa khoa_cntt`), hoặc viết gọn bằng Property Path: dấu `/` cho số cạnh cố định, dấu `+` cho độ dài bất kỳ.
* Ý 3: `SELECT` tìm đỉnh trung gian nhờ hai mẫu bộ ba dùng chung biến `?trung_gian`: mẫu 1 đi ra từ `sv_an`, mẫu 2 đi tiếp từ `?trung_gian`. Biến đặt ở vị trí quan hệ cũng cho biết tên cạnh. Property Path `+` thì chỉ cho biết đích đến được, không cho biết đỉnh trung gian.
* Ý 4: Hai đường đi minh họa có thật trong dữ liệu: `sv_an → mon_ltdt → khoa_cntt` (qua `dang_ky_hoc` và `thuoc_khoa`) và `sv_an → mon_ltdt → "Lý thuyết đồ thị"` (qua `dang_ky_hoc` và `ten_mon`, đích là Literal).
* Ý 5: Truy vấn cho biết thông tin gián tiếp như sinh viên thuộc khoa nào; cạnh có hướng nên `khoa_cntt` không đi ngược về `sv_an` (`False`).

Hàm nằm trong `main.py`: `tv4_truy_van_nang_cao`. Chạy kiểm thử: `python docs/tv4/kiem_tra_tv4.py`. Ghi chú bàn giao: [GHI_CHU_BAN_GIAO_TV4.md](GHI_CHU_BAN_GIAO_TV4.md). Hình minh họa: [Hình 4.1](docs/tv4/hinh_4_1_duong_di_sv_an_den_khoa.png) và [Hình 4.2](docs/tv4/hinh_4_2_duong_di_sv_an_den_ten_mon.png). Ảnh kết quả và log nằm trong `docs/tv4/`.

### Mục TV5: Dựng khung Git, 3 phần mở rộng và giao diện web

* Mở đầu dự án: Em dựng sẵn cấu trúc file `main.py` theo từng hàm nối tiếp nhau và hướng dẫn Git trong `README.md` để 4 bạn còn lại code mà không đè lên nhau.
* Mở rộng 1: Hàm `tv5_mo_rong_1_ve_do_thi` quét từng bộ ba trong `Store` đưa sang `nx.DiGraph`, chia đỉnh theo nhóm màu (sinh viên, giảng viên, môn học, khoa, học kỳ, phòng học, Literal) rồi bố trí theo cột để ít cạnh cắt nhau và vẽ ra ảnh `do_thi_mon_hoc.png` cùng trang kéo thả `do_thi_mon_hoc.html`.
* Mở rộng 2: Hàm `tv5_mo_rong_2_do_toc_do` tự sinh 5000 bộ ba giả lập vào một `Store` riêng và dùng `time.perf_counter` bấm giờ nạp bằng `add` so với `extend`, cùng giờ truy vấn SPARQL lần đầu và trung bình 10 lần, tính bằng mili giây.
* Mở rộng 3: Hàm `tv5_mo_rong_3_duong_di_ngan_nhat` lấy các cạnh từ Oxigraph sang `nx.DiGraph` rồi gọi `nx.shortest_path` để in ra đường đi ít bước nhất giữa hai đỉnh; có chế độ vô hướng để đi ngược chiều cạnh khi đồ thị có hướng không có đường.
* Giao diện web: chạy `python giao_dien_tv5.py` để xem đồ thị kéo thả, tô sáng đường đi, đo hiệu năng và chạy truy vấn SPARQL trên cùng `Store`. Giao diện chỉ dùng thư viện chuẩn của Python nên không cần cài thêm gì.

Hướng dẫn dùng giao diện: [README_GIAO_DIEN.md](README_GIAO_DIEN.md). Ghi chú bàn giao: [GHI_CHU_BAN_GIAO_TV5.md](GHI_CHU_BAN_GIAO_TV5.md). Ảnh minh chứng nằm trong `docs/tv5/`.
