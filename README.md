# Hướng dẫn sử dụng giao diện web Oxigraph — Nhóm 4

Giao diện web chạy cục bộ, dùng để xem và thao tác với dữ liệu RDF trong `Store` của Oxigraph. Người dùng có thể xem đồ thị, bật các cạnh suy diễn từ `SPARQL CONSTRUCT`, tìm đường đi bằng BFS hoặc Dijkstra với trọng số RDF-star, đo hiệu năng, chạy truy vấn SPARQL và xuất dữ liệu sang năm định dạng RDF chuẩn W3C.

![Giao diện Oxigraph - Nhóm 4](docs/tv5/giao_dien_tong_quan.png)

---

## 1. Cài đặt và khởi chạy

### Bước 1: Mở terminal tại thư mục dự án

Mở thư mục dự án trong VS Code, rồi nhấn **``Ctrl + ` ``** để mở terminal.

Không dùng nút **Run Code** ở góc trên bên phải VS Code vì nút này có thể chạy bằng Python ngoài môi trường ảo `.venv`.

### Bước 2: Tạo môi trường ảo `.venv`

Chỉ cần thực hiện bước này khi cài đặt lần đầu.

**Windows (PowerShell hoặc CMD):**

```powershell
py -3.12 -m venv .venv
```

Có thể dùng `python -m venv .venv` nếu lệnh `python` trên máy đang trỏ tới Python 3.10 trở lên.

**macOS / Linux:**

```bash
python3 -m venv .venv
```

### Bước 3: Cài đặt thư viện

Thực hiện khi cài đặt lần đầu hoặc khi tệp `requirements.txt` thay đổi.

**Windows (PowerShell hoặc CMD):**

```powershell
.\.venv\Scripts\pip.exe install -r requirements.txt
```

**macOS / Linux:**

```bash
./.venv/bin/pip install -r requirements.txt
```

### Bước 4: Khởi chạy máy chủ

**Windows (PowerShell hoặc CMD):**

```powershell
.\.venv\Scripts\python.exe giao_dien_web.py
```

**macOS / Linux:**

```bash
./.venv/bin/python giao_dien_web.py
```

Các lệnh trên gọi trực tiếp Python trong `.venv`, nên không cần kích hoạt môi trường ảo trước.

Trình duyệt sẽ tự mở địa chỉ `http://127.0.0.1:8000`. Nếu cổng `8000` đang được sử dụng, máy chủ sẽ chọn cổng kế tiếp. Giữ terminal mở trong lúc sử dụng giao diện. Để dừng máy chủ, quay lại terminal và nhấn **`Ctrl + C`**.

Có thể thêm các tùy chọn sau khi khởi chạy:

| Tùy chọn | Tác dụng |
| :--- | :--- |
| `--cong 9000` | Chạy máy chủ tại cổng chỉ định, ví dụ `9000` |
| `--khong-mo-trinh-duyet` | Chạy máy chủ nhưng không tự mở trình duyệt |

Ví dụ trên Windows:

```powershell
.\.venv\Scripts\python.exe giao_dien_web.py --cong 9000
.\.venv\Scripts\python.exe giao_dien_web.py --khong-mo-trinh-duyet
```

---

## 2. Sử dụng giao diện

### 2.1. Thanh công cụ phía trên và khung đồ thị bên trái

| Điều khiển / Thao tác | Chức năng |
| :--- | :--- |
| **`15 bộ ba gốc` / `Mở rộng`** | Chuyển giữa bộ dữ liệu gốc gồm 15 bộ ba và bộ dữ liệu mở rộng. Bộ mở rộng có hai Named Graph theo học kỳ và chuỗi môn tiên quyết có trọng số RDF-star. |
| **`CONSTRUCT +7`** | Hiện hoặc ẩn các cạnh suy diễn từ `SPARQL CONSTRUCT`. Các cạnh này được vẽ bằng nét đứt màu xanh lá. |
| **`Phân tầng` / `Lực đẩy`** | Chọn cách bố trí đồ thị: xếp đỉnh thành ba cột theo tầng hoặc sắp xếp theo mô hình lực đẩy – lò xo. |
| **Ô `Tìm đỉnh (/)`** | Nhấn `/` để đưa con trỏ vào ô tìm kiếm. Có thể tìm bằng chữ không dấu, chẳng hạn `ly thuyet` để tìm `Lý thuyết đồ thị`. Nhấn `Enter` để chọn kết quả. |
| **Kéo thả và điều chỉnh khung nhìn** | Kéo đỉnh để đổi vị trí, kéo nền để di chuyển khung nhìn. Cuộn chuột hoặc dùng nút `−`, `+` để thu phóng; bấm `Khớp khung` để xem toàn bộ đồ thị. |
| **Chú giải màu bên dưới đồ thị** | Bấm vào nhãn nhóm như `Sinh viên`, `Giảng viên`, `Môn học` để ẩn hoặc hiện các đỉnh thuộc nhóm đó. |
| **Năm ô thống kê** | Hiển thị số bộ ba RDF, số đỉnh, số cạnh, tỷ lệ thực thể/literal và số quan hệ. |

### 2.2. Các tab công cụ bên phải

#### Tab `Khám phá`

Tab này hiển thị thông tin của đỉnh đang chọn: mã đỉnh, nhóm màu, IRI đầy đủ, bậc vào, bậc ra và các cạnh nối với đỉnh. Thông tin cạnh có thể kèm nhãn `CONSTRUCT`, trọng số `w=...` và Named Graph theo học kỳ.

Bấm **`Đặt đỉnh đầu`** hoặc **`Đặt đỉnh cuối`** để dùng đỉnh đang chọn trong bài toán tìm đường.

Bấm **`Xuất PNG & HTML`** để xuất đồ thị thành ảnh PNG và trang HTML tương tác. Thao tác này gọi chức năng `tv5_mo_rong_1_ve_do_thi`.

#### Tab `Đường đi`

Chọn **`BFS · Ít cạnh`** để tìm đường có ít cạnh nhất, hoặc **`Dijkstra · RDF-star`** để tìm đường có tổng trọng số nhỏ nhất.

Bấm **`Mẫu tiên quyết RDF-star`** để nạp bộ dữ liệu mở rộng và chọn sẵn cặp `mon_nhap_mon_lt → mon_do_an_tot_nghiep`. Đường tìm được sẽ được tô đỏ, kèm hiệu ứng chuyển động dọc theo đường đi.

Tích **`Đồ thị vô hướng`** nếu muốn tìm đường mà không xét chiều mũi tên, chẳng hạn từ `sv_an` đến `gv_minh`.

Bảng **`Lộ trình học Tô-pô`** chia các môn thành từng chặng dựa trên quan hệ tiên quyết. Nếu đồ thị có chu trình, bảng sẽ hiển thị cảnh báo.

#### Tab `Hiệu năng`

Nhập số lượng bộ ba từ `100` đến `200.000`, hoặc chọn nhanh một trong các mốc `1.000`, `5.000`, `20.000`, `100.000`, rồi bấm **`Đo tốc độ`**.

Kết quả cho phép so sánh thời gian nạp dữ liệu bằng `add`, `extend`, `bulk_extend`, thời gian truy vấn SPARQL trung bình (`SPARQL TB`) và thời gian tra cứu qua `quads_for_pattern` ở phép đo chỉ mục POSG.

Phần **`RocksDB`** kiểm tra khả năng lưu dữ liệu trên đĩa: ghi tệp `.sst`, đóng kho, mở lại ở chế độ `read_only` và đối chiếu dữ liệu sau khi mở lại.

#### Tab `SPARQL`

Chọn truy vấn mẫu hoặc tự nhập câu lệnh `SELECT`, `ASK`, `CONSTRUCT`. Trình truy vấn hỗ trợ cú pháp RDF-star `<<?s ?p ?o>>` và truy vấn Named Graph bằng `GRAPH ?hoc_ky`.

Bấm **`Chạy truy vấn`** hoặc nhấn **`Ctrl + Enter`** để thực thi. Khi truy vấn dùng tiền tố `qlmh:` nhưng chưa khai báo, hệ thống sẽ tự bổ sung khai báo `PREFIX` tương ứng.

#### Tab `Bộ ba`

Trong biểu mẫu **`SPARQL Update`**, nhập `Chủ ngữ`, `Vị ngữ`, `Tân ngữ`. Có thể thêm `Trọng số`, `Named Graph` hoặc chọn `Literal` tùy theo dữ liệu cần nhập. Bấm **`Thêm (INSERT)`** để thêm bộ ba và cập nhật đồ thị.

Bấm biểu tượng **`×`** ở cuối một hàng để xóa bộ ba đó bằng `DELETE`. Bấm **`Khôi phục`** để đưa kho dữ liệu về trạng thái chuẩn.

Trong khung **`Xuất chuẩn W3C`**, chọn `Turtle`, `TriG`, `N-Triples`, `N-Quads` hoặc `JSON-LD` để xem dữ liệu xuất từ Oxigraph. Có thể sao chép nội dung hoặc bấm **`Tải tệp`** để lưu về máy.

---

## 3. API nội bộ của `giao_dien_web.py`

Trong bảng dưới đây, dấu `|` phân tách các giá trị có thể chọn cho một tham số; khi gọi API, chỉ truyền một giá trị.

| Đường dẫn | Phương thức | Chức năng |
| :--- | :---: | :--- |
| `/api/do-thi?suy_dien=0\|1` | `GET` | Lấy dữ liệu đồ thị gồm đỉnh, cạnh, nhóm màu, bộ ba, Named Graph, lộ trình Tô-pô và thống kê. Với `suy_dien=1`, kết quả có thêm các cạnh suy diễn từ `CONSTRUCT`. |
| `/api/duong-di?tu=...&den=...&vo_huong=0&thuat_toan=bfs\|dijkstra` | `GET` | Tìm đường đi bằng BFS hoặc Dijkstra với trọng số RDF-star. |
| `/api/do-toc-do?so_bo_ba=5000` | `GET` | Đo hiệu năng của `add`, `extend`, `bulk_extend`, truy vấn SPARQL, tra cứu chỉ mục POSG và lưu trữ RocksDB. |
| `/api/xuat-rdf?dinh_dang=turtle\|trig\|ntriples\|nquads\|jsonld` | `GET` | Xuất dữ liệu trong `Store` hiện tại sang định dạng RDF được chọn. |
| `/api/sparql` | `POST` | Thực thi truy vấn `SELECT`, `ASK` hoặc `CONSTRUCT`. |
| `/api/che-do-du-lieu` | `POST` | Chuyển giữa bộ dữ liệu `"goc"` gồm 15 bộ ba và bộ dữ liệu `"mo_rong"`. |
| `/api/cap-nhat-bo-ba` | `POST` | Thêm hoặc xóa bộ ba bằng `SPARQL Update`. |
| `/api/xuat-do-thi` | `POST` | Xuất đồ thị thành `do_thi_mon_hoc.png` và `do_thi_mon_hoc.html` trong thư mục `xuat_do_thi/`. |
