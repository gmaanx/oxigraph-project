# Hướng dẫn chạy và sử dụng giao diện TV5

Giao diện web chạy ngay trên máy của bạn, giúp xem đồ thị quản lý môn học đang nằm trong Oxigraph, tìm đường đi ngắn nhất, đo tốc độ và chạy truy vấn SPARQL mà không cần gõ lệnh Python cho từng thao tác.

![Giao diện tổng quan](docs/tv5/giao_dien_tong_quan.png)

## 1. Yêu cầu

* Python 3.10 trở lên, nên dùng 3.12 hoặc 3.13 như hướng dẫn trong [README.md](README.md).
* Các thư viện trong `requirements.txt` (`pyoxigraph`, `networkx`, `matplotlib`, `pyvis`). Giao diện **không cần cài thêm thư viện nào khác**: máy chủ dùng thư viện chuẩn của Python, còn phần hiển thị dùng HTML, CSS và JavaScript thuần nên chạy được cả khi không có mạng Internet.
* Một trình duyệt hiện đại như Chrome, Edge, Firefox hoặc Safari.

## 2. Cài đặt và khởi động

Mở Terminal hoặc PowerShell trong thư mục `oxigraph-project`, sau đó chạy lần lượt.

Trên macOS hoặc Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python giao_dien_tv5.py
```

Trên Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python giao_dien_tv5.py
```

Nếu PowerShell chặn script kích hoạt, gọi thẳng file trong `.venv`:

```powershell
.\.venv\Scripts\python.exe giao_dien_tv5.py
```

Nếu đã tạo `.venv` từ trước thì chỉ cần kích hoạt rồi chạy lệnh cuối cùng.

Khi khởi động thành công, cửa sổ dòng lệnh in ra:

```text
Giao diện đã sẵn sàng tại: http://127.0.0.1:8000
Nhấn Ctrl+C trong cửa sổ này để dừng.
```

Trình duyệt tự mở trang. Nếu không tự mở, hãy sao chép địa chỉ trên vào thanh địa chỉ. Để tắt giao diện, quay lại cửa sổ dòng lệnh và nhấn **Ctrl + C**.

Các tùy chọn khi chạy:

| Lệnh | Tác dụng |
| :--- | :--- |
| `python giao_dien_tv5.py --cong 9000` | Đổi cổng nếu cổng 8000 đang bị chương trình khác dùng |
| `python giao_dien_tv5.py --khong-mo-trinh-duyet` | Không tự mở trình duyệt khi khởi động |

Nếu cổng đã chọn đang bận, chương trình tự thử 9 cổng kế tiếp và in ra địa chỉ thật.

## 3. Cách sử dụng

Màn hình chia hai phần: **đồ thị** ở bên trái và **bảng điều khiển** nhiều tab ở bên phải. Dữ liệu luôn lấy trực tiếp từ `Store` do hàm `tv2_nap_du_lieu` nạp, nên khi bảng dữ liệu của TV1 và TV2 thay đổi thì giao diện tự cập nhật theo, không cần sửa code giao diện.

### 3.1. Khung đồ thị

| Thao tác | Kết quả |
| :--- | :--- |
| Rê chuột vào một đỉnh | Làm nổi bật đỉnh đó cùng các cạnh và đỉnh kề, phần còn lại mờ đi |
| Bấm vào một đỉnh | Mở tab **Khám phá** với danh sách cạnh đi ra, đi vào của đỉnh |
| Kéo một đỉnh | Di chuyển đỉnh, các cạnh đi theo |
| Kéo vào vùng nền | Dịch chuyển cả đồ thị |
| Cuộn chuột hoặc nút **+** **−** | Phóng to và thu nhỏ |
| Nút vuông ở góc phải thanh công cụ | Đưa đồ thị về vừa khung nhìn |
| **Phân tầng** | Xếp đỉnh theo cột: sinh viên và giảng viên, môn học, rồi khoa, học kỳ, phòng học và tên môn. Thứ tự được tính để ít cạnh cắt nhau |
| **Lực đẩy** | Các đỉnh tự giãn ra như một mô hình lò xo, hợp để quan sát cấu trúc khi dữ liệu nhiều hơn |
| Ô **Tìm đỉnh** | Gõ không dấu cũng được, ví dụ `ly thuyet` sẽ tìm ra `Lý thuyết đồ thị`. Nhấn Enter để chọn đỉnh đầu tiên tìm thấy |
| Các nhãn ở góc dưới | Bấm vào một nhóm màu để ẩn hoặc hiện nhóm đỉnh đó |

Ý nghĩa màu sắc: mỗi nhóm đỉnh một màu nhạt cùng tông viền đậm (sinh viên xanh dương, giảng viên xanh lá, môn học vàng nhạt, khoa tím nhạt, học kỳ nâu nhạt, phòng học xám). Giá trị Literal như tên môn có nền trắng và viền nét đứt. Màu đỏ gạch chỉ dùng cho tên quan hệ trên cạnh và đường đi được tô sáng.

Dải số liệu dưới đồ thị cho biết số bộ ba, số đỉnh, số cạnh, số thực thể so với số Literal và số loại quan hệ.

### 3.2. Tab Khám phá

Hiện chi tiết đỉnh đang chọn gồm nhóm, đường dẫn đầy đủ, bậc ra, bậc vào và danh sách cạnh. Bấm vào tên một đỉnh kề để nhảy sang đỉnh đó. Hai liên kết ở cuối giúp đặt nhanh đỉnh đang chọn làm điểm đầu hoặc điểm cuối của tab Đường đi.

Nút **Tạo ảnh PNG và HTML tương tác** gọi lại hàm `tv5_mo_rong_1_ve_do_thi` rồi lưu `do_thi_mon_hoc.png` và `do_thi_mon_hoc.html` vào thư mục `xuat_do_thi/`. Thư mục này được Git bỏ qua.

### 3.3. Tab Đường đi

1. Chọn **đỉnh bắt đầu** và **đỉnh kết thúc**. Mặc định là `sv_an` và `Lý thuyết đồ thị`.
2. Bấm **Tìm đường đi**. Đường đi ngắn nhất được tô sáng màu đỏ gạch trên đồ thị, kèm danh sách từng bước và tên quan hệ.
3. Nếu thông báo không có đường đi, hãy đánh dấu **Bỏ qua chiều của cạnh**. Khi đó đồ thị được coi là vô hướng và các bước đi ngược chiều cạnh được ghi chú rõ. Ví dụ từ `sv_an` đến `gv_minh` không có đường đi có hướng, nhưng có đường vô hướng gồm 2 bước qua `mon_ltdt`.
4. Bấm **Xóa tô sáng** để quay lại đồ thị đầy đủ.

### 3.4. Tab Hiệu năng

Nhập số bộ ba giả lập (từ 100 đến 200000, mặc định 5000) rồi bấm **Chạy đo tốc độ**. Chương trình tạo một `Store` riêng, **không đụng tới dữ liệu thật**, rồi đo:

* thời gian nạp khi dùng `add` từng bộ ba;
* thời gian nạp khi dùng `extend` cả lô trong một giao dịch;
* thời gian chạy truy vấn SPARQL lần đầu và thời gian trung bình của 10 lần chạy.

Giao diện lưu 8 lần đo gần nhất để so sánh. Thời gian phụ thuộc cấu hình máy và tải hệ thống lúc đó, nên hãy chạy vài lần và lấy giá trị ổn định khi đưa vào báo cáo.

### 3.5. Tab SPARQL

Chọn một truy vấn mẫu hoặc tự gõ truy vấn, rồi bấm **Chạy truy vấn** hoặc nhấn **Ctrl + Enter**. Hỗ trợ `SELECT`, `ASK` và `CONSTRUCT`. Có thể bỏ dòng `PREFIX qlmh: <http://ueh.edu.vn/qlmh/>`, giao diện sẽ tự thêm khi truy vấn dùng tiền tố `qlmh:`. Câu truy vấn sai được báo lỗi ngay bên dưới. Giao diện chỉ hiển thị tối đa 500 dòng kết quả.

### 3.6. Tab Bộ ba

Bảng toàn bộ bộ ba trong `Store`. Ô lọc hỗ trợ gõ không dấu. Bấm vào tên thực thể để chuyển sang đồ thị và xem chi tiết.

## 4. Cấu trúc các tệp của giao diện

```text
giao_dien_tv5.py        # Máy chủ cục bộ và các API, dùng lại hàm trong main.py
giao_dien/
├── index.html          # Khung trang
├── style.css           # Giao diện và bảng màu
└── app.js              # Vẽ đồ thị SVG, bố trí, gọi API
docs/tv5/
├── kiem_tra_tv5.py     # Script kiểm tra tự động
└── ...                 # Ảnh minh chứng cho báo cáo
```

Giao diện dùng lại ba hàm `tv5_mo_rong_*` và các hàm `dung_do_thi`, `bo_tri_phan_tang` trong `main.py`, nên kết quả trên giao diện và kết quả khi chạy `python main.py` luôn khớp nhau.

Các API nội bộ dành cho ai muốn mở rộng thêm:

| Địa chỉ | Phương thức | Chức năng |
| :--- | :--- | :--- |
| `/api/do-thi` | GET | Đỉnh, cạnh, nhóm, bộ ba và thống kê |
| `/api/duong-di?tu=...&den=...&vo_huong=0` | GET | Tìm đường đi ngắn nhất |
| `/api/do-toc-do?so_bo_ba=5000` | GET | Đo tốc độ nạp và truy vấn |
| `/api/sparql` | POST | Chạy truy vấn, nhận `{"truy_van": "..."}` |
| `/api/xuat-do-thi` | POST | Tạo lại ảnh PNG và HTML |

## 5. Kiểm tra nhanh trước khi nộp

```bash
python docs/tv5/kiem_tra_tv5.py | tee docs/tv5/kiem_tra_tv5.txt
```

Script kiểm tra đồ thị, đường đi, đo tốc độ và gọi thử từng API của giao diện, rồi in `KẾT QUẢ: Tất cả kiểm tra TV5 đều đạt.` nếu mọi thứ ổn. File `.txt` sinh ra là log để đưa vào báo cáo.

## 6. Xử lý sự cố thường gặp

| Hiện tượng | Cách xử lý |
| :--- | :--- |
| `ModuleNotFoundError: No module named 'pyoxigraph'` | Chưa kích hoạt `.venv` hoặc chưa cài thư viện. Chạy lại `pip install -r requirements.txt` sau khi kích hoạt `.venv` |
| `Cổng 8000 đang bận` | Chương trình tự thử cổng kế tiếp. Có thể chỉ định cổng khác bằng `--cong 9000` |
| Trình duyệt không tự mở | Sao chép địa chỉ `http://127.0.0.1:...` trong cửa sổ dòng lệnh vào trình duyệt |
| Trang báo "Mất kết nối máy chủ" | Cửa sổ dòng lệnh đã bị tắt. Chạy lại `python giao_dien_tv5.py` rồi tải lại trang |
| Đỉnh mới của TV1 có màu xám, thuộc nhóm "Khác" | Giao diện nhận nhóm theo tiền tố tên (`sv_`, `gv_`, `mon_`, `khoa_`, `hk`, `phong_`). Thêm nhóm mới vào bảng `NHOM_DINH` trong `main.py` |
| Nút Xuất đồ thị báo lỗi | Kiểm tra đã cài `matplotlib` và `pyvis` bằng `pip install -r requirements.txt` |

## 7. Lưu ý

* Giao diện chỉ mở ở địa chỉ `127.0.0.1` nên chỉ máy của bạn truy cập được, người khác trong cùng mạng không vào được.
* `Store` nằm trong bộ nhớ, nên tắt chương trình là dữ liệu hết, giống cách TV2 đã mô tả. Mỗi lần khởi động giao diện sẽ nạp lại 15 bộ ba mẫu.
* Tab SPARQL dùng `store.query`, vì vậy chỉ dành cho truy vấn đọc, không thay đổi dữ liệu.
