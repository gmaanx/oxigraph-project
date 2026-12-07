# Báo cáo chung đồ án môn Lý thuyết đồ thị

Đề tài: Tìm hiểu hệ quản trị cơ sở dữ liệu đồ thị Oxigraph qua thư viện `pyoxigraph` trên Python với bài toán Quản lý môn học tại trường đại học.

## Thông tin phân công công việc (Nhóm 04)

| Thành viên | Họ và tên | MSSV | Tài khoản GitHub | Nội dung phụ trách chính | Hoàn thành |
| :---: | :--- | :---: | :--- | :--- | :---: |
| **TV1** | Minh Khôi | `[Điền MSSV]` | `lekhoi-lab` | Cơ sở lý thuyết Oxigraph & RDF, sơ đồ đồ thị, bảng 15 bộ ba dữ liệu mẫu (`du_lieu_mon_hoc.ttl`), Slide phần 1 | 100% |
| **TV2** | Nhật Mai | `[Điền MSSV]` | `khoaitimz` | Cài đặt môi trường `pyoxigraph`, hiện thực hàm `tv2_nap_du_lieu` nạp dữ liệu vào `Store` | 100% |
| **TV3** | Duy Lợi | `[Điền MSSV]` | `loii00` | Lý thuyết SPARQL, hàm truy vấn cơ bản `tv3_truy_van_co_ban`, thiết kế giao diện web tương tác kết nối máy chủ và Slide phần 2 | 100% |
| **TV4** | Vân Lâm | `31251022996` | `lamnguyen31251022996-cmd` | Hàm truy vấn nâng cao `tv4_truy_van_nang_cao` với `ASK`, đường đi nhiều cạnh và hình minh họa các bước dò tìm | 100% |
| **TV5** | Gia Mẫn | `[Điền MSSV]` | `gmaanx` | Khởi tạo khung Git, điều phối gộp mã nguồn, 3 phần mở rộng chuyên sâu Oxigraph (`CONSTRUCT`, `RDF-star`, `Named Graphs`, `RocksDB`, `Dijkstra`, `Tô-pô`, chuẩn W3C), đồng bộ báo cáo tổng và tóm tắt ôn bài | 100% |

## Kiểm tra đạo văn

Báo cáo, bộ dữ liệu mẫu và mã nguồn thực nghiệm do 5 thành viên Nhóm 04 trực tiếp xây dựng. Kết quả kiểm tra mức độ trùng lặp (đạo văn) của bản báo cáo hoàn chỉnh được đính kèm dưới đây:

*[Chèn ảnh chụp màn hình kết quả kiểm tra đạo văn tại đây trước khi nộp lên LMS]*

---

## Phần 1: Cơ sở lý thuyết mô hình RDF và bộ dữ liệu mẫu

Phụ trách: Thành viên 1.

### 1.1. Tổng quan về Oxigraph

Oxigraph là một hệ quản trị cơ sở dữ liệu đồ thị hỗ trợ mô hình dữ liệu RDF (Resource Description Framework) và ngôn ngữ truy vấn SPARQL. Phần mềm được thiết kế nhằm lưu trữ, quản lý và truy vấn dữ liệu có cấu trúc dạng đồ thị, trong đó thông tin được biểu diễn thông qua các thực thể và mối quan hệ giữa chúng.

Khác với cách tổ chức dữ liệu truyền thống chủ yếu dựa trên các bảng và hàng, mô hình RDF cho phép biểu diễn thông tin thành những bộ ba có liên kết với nhau. Nhờ vậy, dữ liệu có thể thể hiện được các mối quan hệ phức tạp giữa nhiều đối tượng trong cùng một hệ thống.

Trong phạm vi đồ án, nhóm sử dụng thư viện PyOxigraph trên ngôn ngữ Python để làm việc với Oxigraph. PyOxigraph cung cấp các thành phần hỗ trợ tạo, lưu trữ và truy vấn dữ liệu RDF thông qua một kho dữ liệu có tên là Store. Dữ liệu sau khi được nạp vào Store có thể được khai thác bằng ngôn ngữ SPARQL ở các phần tiếp theo của đồ án.

Oxigraph được lựa chọn trong đồ án vì có khả năng lưu trữ dữ liệu theo mô hình RDF, hỗ trợ truy vấn SPARQL và có thể tích hợp vào chương trình Python thông qua PyOxigraph.

### 1.2. Cơ sở lý thuyết về mô hình RDF

#### 1.2.1. Khái niệm RDF

RDF là viết tắt của Resource Description Framework, một mô hình tiêu chuẩn dùng để biểu diễn thông tin dưới dạng đồ thị. RDF cho phép mô tả các đối tượng, thuộc tính và mối quan hệ giữa những đối tượng trong một hệ thống.

Cấu trúc cơ bản của RDF là bộ ba (Triple), bao gồm ba thành phần:

- Chủ ngữ (Subject): Đại diện cho đối tượng bắt đầu của một mối quan hệ.
- Vị ngữ (Predicate): Đại diện cho thuộc tính hoặc mối quan hệ được thiết lập giữa Chủ ngữ và Tân ngữ.
- Tân ngữ (Object): Đại diện cho đối tượng kết thúc của mối quan hệ hoặc một giá trị dữ liệu cụ thể.

Một bộ ba RDF có cấu trúc tổng quát:

Subject – Predicate – Object

Ví dụ:

sv_an – dang_ky_hoc – mon_ltdt

Bộ ba trên thể hiện sinh viên Nguyễn Văn An đăng ký học môn Lý thuyết đồ thị.

Trong ví dụ này:
- Subject: `sv_an`
- Predicate: `dang_ky_hoc`
- Object: `mon_ltdt`

Một đồ thị RDF được hình thành từ tập hợp nhiều bộ ba có liên quan với nhau. Các bộ ba có thể sử dụng chung những thực thể, nhờ đó tạo thành một mạng lưới thông tin có liên kết.

#### 1.2.2. Cách biểu diễn đỉnh và cạnh trong RDF

Trong mô hình đồ thị trực quan, các thành phần của RDF được thể hiện như sau:

- Đỉnh (Vertex/Node): Tương ứng với các đối tượng hoặc giá trị xuất hiện ở vị trí Subject và Object.
- Cạnh có hướng (Directed Edge): Được thể hiện bằng mối quan hệ có tên Predicate, nối từ Subject đến Object.
- Giá trị Literal: Là các giá trị dữ liệu cụ thể như văn bản, số hoặc ngày tháng, có thể xuất hiện ở vị trí Object.

Ví dụ:

`sv_an` → `dang_ky_hoc` → `mon_ltdt`

Mũi tên có hướng đi từ sinh viên đến môn học, trong đó nhãn `dang_ky_hoc` thể hiện ý nghĩa của mối quan hệ.

Ngoài việc biểu diễn mối quan hệ giữa hai thực thể, RDF còn cho phép mô tả thuộc tính của một thực thể bằng cách sử dụng Literal.

Ví dụ:

`mon_ltdt` → `ten_mon` → `"Lý thuyết đồ thị"`

Trong trường hợp này, `"Lý thuyết đồ thị"` là một giá trị Literal, thể hiện tên môn học chứ không phải một mã định danh thực thể.

Theo cấu trúc RDF, Subject là một IRI hoặc Blank Node; Predicate là một IRI; Object có thể là IRI, Blank Node hoặc Literal. Trong cách biểu diễn trực quan của đồ án, Predicate được thể hiện bằng nhãn trên cạnh có hướng, còn Literal được biểu diễn thành nút giá trị ở cuối cạnh.

Như vậy, việc sử dụng bộ ba RDF cho phép biểu diễn cả mối quan hệ giữa các thực thể và những thuộc tính mô tả từng thực thể trong cùng một đồ thị.

### 1.3. Xây dựng mô hình đồ thị minh họa quản lý môn học

#### 1.3.1. Mô tả bài toán

Để minh họa khả năng biểu diễn dữ liệu bằng mô hình RDF và lưu trữ trong Oxigraph, nhóm lựa chọn bài toán quản lý môn học tại trường đại học.

Bài toán mô phỏng một hệ thống quản lý có các đối tượng chính bao gồm sinh viên, môn học, giảng viên, khoa, học kỳ và phòng học.

Hệ thống thể hiện các mối quan hệ cơ bản như:
- Sinh viên đăng ký học môn học.
- Giảng viên phụ trách giảng dạy môn học.
- Môn học thuộc một khoa.
- Môn học được mở trong một học kỳ.
- Môn học được tổ chức tại một phòng học.
- Tên môn học được lưu dưới dạng giá trị văn bản.

Thông qua mô hình này, nhóm có thể biểu diễn những thông tin liên quan thành các bộ ba RDF, sau đó sử dụng chúng làm dữ liệu đầu vào để nạp vào Store của Oxigraph.

#### 1.3.2. Danh sách các đỉnh trong đồ thị

Mô hình dữ liệu mẫu được xây dựng với 12 thực thể có định danh riêng, thuộc 6 nhóm đối tượng:

| STT | Tên định danh | Ý nghĩa |
| :---: | :--- | :--- |
| 1 | `sv_an` | Sinh viên Nguyễn Văn An |
| 2 | `sv_binh` | Sinh viên Trần Thị Bình |
| 3 | `sv_chi` | Sinh viên Lê Minh Chi |
| 4 | `mon_ltdt` | Môn Lý thuyết đồ thị |
| 5 | `mon_csd_lieu` | Môn Cơ sở dữ liệu |
| 6 | `mon_python` | Môn Lập trình Python |
| 7 | `gv_minh` | Giảng viên Trần Minh |
| 8 | `gv_lan` | Giảng viên Nguyễn Thị Lan |
| 9 | `khoa_cntt` | Khoa Công nghệ thông tin |
| 10 | `hk1_2026` | Học kỳ 1 năm 2026 |
| 11 | `phong_b101` | Phòng học B1.01 |
| 12 | `phong_b102` | Phòng học B1.02 |

Các định danh được đặt tên không dấu, viết thường và sử dụng dấu gạch dưới để thuận tiện cho việc xây dựng dữ liệu và lập trình.

Ngoài 12 thực thể trên, mô hình còn có 3 giá trị Literal tương ứng với tên của 3 môn học. Khi biểu diễn trên sơ đồ, các giá trị này được thể hiện như những nút giá trị ở cuối cạnh `ten_mon`.

#### 1.3.3. Bảng các bộ ba dữ liệu RDF

Dựa trên các thực thể và mối quan hệ đã xác định, nhóm xây dựng 15 bộ ba dữ liệu mẫu như sau:

| STT | Subject | Predicate | Object |
| :---: | :--- | :--- | :--- |
| 1 | `sv_an` | `dang_ky_hoc` | `mon_ltdt` |
| 2 | `mon_ltdt` | `ten_mon` | `"Lý thuyết đồ thị"` |
| 3 | `gv_minh` | `giang_day` | `mon_ltdt` |
| 4 | `sv_binh` | `dang_ky_hoc` | `mon_ltdt` |
| 5 | `sv_chi` | `dang_ky_hoc` | `mon_csd_lieu` |
| 6 | `mon_csd_lieu` | `ten_mon` | `"Cơ sở dữ liệu"` |
| 7 | `mon_python` | `ten_mon` | `"Lập trình Python"` |
| 8 | `gv_lan` | `giang_day` | `mon_csd_lieu` |
| 9 | `gv_minh` | `giang_day` | `mon_python` |
| 10 | `mon_ltdt` | `thuoc_khoa` | `khoa_cntt` |
| 11 | `mon_csd_lieu` | `thuoc_khoa` | `khoa_cntt` |
| 12 | `mon_python` | `thuoc_khoa` | `khoa_cntt` |
| 13 | `mon_ltdt` | `mo_trong_hoc_ky` | `hk1_2026` |
| 14 | `mon_ltdt` | `hoc_tai_phong` | `phong_b101` |
| 15 | `mon_csd_lieu` | `hoc_tai_phong` | `phong_b102` |

Các bộ ba trên thể hiện sáu loại mối quan hệ chính:

- `dang_ky_hoc`: Quan hệ đăng ký học giữa sinh viên và môn học.
- `ten_mon`: Thuộc tính thể hiện tên môn học bằng giá trị Literal.
- `giang_day`: Quan hệ giữa giảng viên và môn học được phụ trách.
- `thuoc_khoa`: Quan hệ giữa môn học và khoa quản lý.
- `mo_trong_hoc_ky`: Quan hệ giữa môn học và học kỳ được mở.
- `hoc_tai_phong`: Quan hệ giữa môn học và phòng học được sử dụng.

Các bộ ba có thể liên kết với nhau thông qua những thực thể xuất hiện ở nhiều vị trí khác nhau. Ví dụ, thực thể `mon_ltdt` vừa xuất hiện trong bộ ba mô tả sinh viên đăng ký học, vừa xuất hiện trong bộ ba mô tả giảng viên giảng dạy, khoa quản lý và học kỳ tổ chức.

Điều này giúp tạo thành một đồ thị dữ liệu có nhiều mối liên kết thay vì những thông tin riêng lẻ, đồng thời tạo điều kiện cho việc truy vấn dữ liệu ở các phần tiếp theo của đồ án. Toàn bộ 15 bộ ba trên cũng được xuất kèm dưới dạng tệp dữ liệu chuẩn W3C RDF Turtle tại `du_lieu_mon_hoc.ttl`.

#### 1.3.4. Sơ đồ đồ thị có hướng minh họa

Từ danh sách thực thể và 15 bộ ba dữ liệu đã xây dựng, nhóm biểu diễn mô hình quản lý môn học dưới dạng đồ thị có hướng như sau:

![Hình 1.1. Sơ đồ đồ thị RDF minh họa hệ thống quản lý môn học tại trường đại học](docs/tv1/hinh_1_1_so_do_rdf.png)

*Hình 1.1:* Sơ đồ đồ thị RDF minh họa hệ thống quản lý môn học tại trường đại học. Sơ đồ thể hiện hướng liên kết từ Subject đến Object, trong đó Predicate được ghi trên từng cạnh để mô tả ý nghĩa của mối quan hệ; ba nút viền nét đứt thể hiện giá trị tên môn học kiểu `Literal`, còn 12 đỉnh viền liền thể hiện các thực thể được quản lý trong hệ thống (mã nguồn Mermaid tham chiếu tại [DATA_TV1.md](DATA_TV1.md)).

#### 1.3.5. Nhận xét về mô hình dữ liệu

Mô hình minh họa gồm 12 thực thể có định danh, 3 giá trị Literal và 15 bộ ba dữ liệu RDF. Các bộ ba được tổ chức thành một đồ thị có hướng, thể hiện mối quan hệ giữa sinh viên, môn học, giảng viên, khoa, học kỳ và phòng học.

Thông qua mô hình này, có thể nhận thấy RDF cho phép biểu diễn thông tin một cách linh hoạt bằng các bộ ba, trong đó một thực thể có thể tham gia nhiều mối quan hệ khác nhau. Điều này giúp việc mở rộng dữ liệu và khai thác thông tin trở nên thuận tiện.

Bộ dữ liệu trên là dữ liệu giả lập phục vụ mục đích minh họa trong đồ án, không phải dữ liệu đăng ký học thực tế của trường đại học. Danh sách thực thể và bảng 15 bộ ba này là dữ liệu đầu vào chuẩn xuyên suốt từ Phần 2 đến Phần 5 của đồ án.


---

## Phần 2: Cài đặt môi trường và nạp dữ liệu vào Oxigraph Store

Phụ trách: Thành viên 2.

### 2.1. Cài đặt môi trường

Trên macOS, mở Terminal trong thư mục dự án và chạy:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

File `requirements.txt` cài `pyoxigraph` để làm việc với RDF, cùng `networkx`, `matplotlib` và `pyvis` cho các phần mở rộng của TV5. Môi trường `.venv` được Git bỏ qua. Có thể chạy trực tiếp bằng `.venv/bin/python main.py` khi chưa kích hoạt môi trường.

Môi trường đã kiểm tra ngày 01/12/2026: macOS, Python **3.14.5**, PyOxigraph **0.5.13**, nhánh Git `tv2`. Lệnh `python -m pip check` trả về `No broken requirements found.`

![Hình 2.1. Xác nhận PyOxigraph đã cài đặt, phiên bản Python và kiểm tra thư viện](docs/tv2/cai_dat_pyoxigraph.png)

*Hình 2.1:* Ảnh trình bày đầu ra lệnh thực tế, kèm [log cài đặt](docs/tv2/cai_dat_pyoxigraph.txt). Thông báo `Requirement already satisfied` xác nhận PyOxigraph đã có trong `.venv` từ bước cài trước đó; ảnh ghi lại bước xác nhận cài đặt.

### 2.2. Biểu diễn và nạp dữ liệu RDF

Hàm `tv2_nap_du_lieu(store=None)` chuyển đủ 15 dòng trong bảng `DATA_TV1.md` thành dữ liệu RDF:

* `Store`: kho dữ liệu RDF. Khi không truyền đối số hoặc truyền `None`, hàm tạo một kho mới trong bộ nhớ. Khi nhận một kho có sẵn, hàm nạp vào và trả lại chính kho đó.
* `NamedNode`: định danh thực thể hoặc quan hệ bằng IRI. Ví dụ `sv_an` được chuyển thành `http://ueh.edu.vn/qlmh/sv_an` nhờ tiền tố `BASE_URI`.
* `Literal`: giá trị văn bản, dùng cho ba tên môn học tiếng Việt, chẳng hạn `Literal("Lý thuyết đồ thị")`.
* `Quad`: biểu diễn chủ ngữ, vị ngữ, tân ngữ và đồ thị. Khi không truyền thành phần đồ thị, bộ ba nằm trong đồ thị mặc định để TV3 và TV4 truy vấn trực tiếp.
* `store.add(Quad(...))` thêm một bộ ba. Trong phần cài đặt hoàn chỉnh, `store.extend(...)` nạp cả 15 bộ ba trong một giao dịch. Store tự loại bộ ba trùng nhau và giữ lại dữ liệu đã có.

Ví dụ một bộ ba liên kết hai thực thể:

```python
Quad(
    NamedNode(BASE_URI + "sv_an"),
    NamedNode(BASE_URI + "dang_ky_hoc"),
    NamedNode(BASE_URI + "mon_ltdt"),
)
```

Dữ liệu gồm 12 thực thể, 6 loại quan hệ và 3 giá trị Literal. Hàm trả về `store` để các phần truy vấn, vẽ đồ thị và tìm đường đi tiếp tục sử dụng. Dữ liệu trong `Store()` chỉ tồn tại trong phiên chạy; nếu cần lưu lâu dài có thể truyền một `Store` được mở bằng đường dẫn.

### 2.3. Kiểm tra kết quả

Chạy toàn bộ chương trình bằng `.venv/bin/python main.py`. Phần TV2 trên kho mới phải in:

```text
Đã nạp xong dữ liệu. Tổng số bộ ba hiện có trong Store: 15
```

Kiểm tra nạp lại mà không tạo dữ liệu trùng:

```python
from main import tv2_nap_du_lieu

store = tv2_nap_du_lieu()
assert len(store) == 15
assert tv2_nap_du_lieu(store) is store
assert len(store) == 15
```

Truy vấn mẫu của TV3 tìm được tên môn `Lý thuyết đồ thị` mà `sv_an` đăng ký; truy vấn `ASK` của TV4 trả về `True`. Phần TV5 tiếp tục dùng kho này để vẽ đồ thị và tìm đường đi.

Kết quả kiểm tra thực tế:

| Nội dung kiểm tra | Kết quả |
| :--- | :--- |
| Bộ dữ liệu ban đầu | 15 bộ ba, 12 thực thể, 3 Literal, 6 loại quan hệ |
| Nạp lại trên cùng kho | Vẫn 15 bộ ba, trả về chính `Store` đầu vào |
| Kho có dữ liệu từ trước | Giữ nguyên dữ liệu cũ; kho kiểm tra có 15 bộ ba mẫu + 1 bộ ba riêng |
| Truy vấn `SELECT` của TV3 | Tên môn của `sv_an`: `Lý thuyết đồ thị` |
| Truy vấn `ASK` của TV4 | `True` |
| Chạy toàn bộ TV2–TV5 | Hoàn tất; xuất ảnh PNG, HTML và tìm được đường đi 2 bước từ `sv_an` tới tên môn |

![Hình 2.2. Kết quả kiểm tra nạp dữ liệu và truy vấn TV2](docs/tv2/kiem_tra_nap_du_lieu.png)

*Hình 2.2:* Đầu ra kiểm tra tự động có [log đối chiếu](docs/tv2/kiem_tra_nap_du_lieu.txt). Chạy lại từ thư mục gốc dự án bằng:

```bash
.venv/bin/python - < docs/tv2/kiem_tra_tv2.py
```

Bộ ba riêng chỉ phục vụ kiểm tra bảo toàn dữ liệu và nằm trong kho trong bộ nhớ của lần kiểm tra; chương trình chính vẫn khởi tạo bộ dữ liệu mẫu gồm 15 bộ ba.

### 2.4. Lưu ý kỹ thuật khi sử dụng kho dữ liệu

* Hàm `tv2_nap_du_lieu` sử dụng đúng 15 dòng dữ liệu chuẩn hóa trong `DATA_TV1.md`; toàn bộ định danh thực thể và không gian tên `http://ueh.edu.vn/qlmh/` được giữ đồng nhất cho các bước truy vấn SPARQL phía sau.
* Chỉ truyền `NamedNode` cho định danh thực thể và cạnh quan hệ; ba tên môn học dùng `Literal`. Khi trực quan hóa toàn bộ bộ ba sang đồ thị, mô hình hiển thị tổng cộng 15 đỉnh gồm 12 thực thể và 3 nút giá trị tên môn.
* `Store()` mặc định khởi tạo trong bộ nhớ RAM và không sinh tệp cơ sở dữ liệu rác trên ổ đĩa. Hàm bảo toàn dữ liệu có sẵn trong kho và tự động loại bỏ bộ ba trùng lặp khi nạp lại. Chi tiết đối chiếu lưu tại [GHI_CHU_BAN_GIAO_TV2.md](GHI_CHU_BAN_GIAO_TV2.md).

---

## Phần 3: Ngôn ngữ truy vấn SPARQL và truy vấn cơ bản

Phụ trách: Thành viên 3.

### 3.1. Cơ chế hoạt động của ngôn ngữ truy vấn SPARQL trong Oxigraph

SPARQL là ngôn ngữ truy vấn tiêu chuẩn của W3C dành riêng cho dữ liệu biểu diễn theo mô hình đồ thị RDF. Thay vì quét các bảng hàng cột và kết nối khóa ngoại như SQL trong cơ sở dữ liệu quan hệ, SPARQL hoạt động dựa trên nguyên lý **so khớp mẫu đồ thị con** trên đồ thị có hướng đang lưu trong `Store` của Oxigraph.

Cụ thể, một câu truy vấn SPARQL mô tả một khuôn mẫu gồm một hoặc nhiều bộ ba có chứa **biến chưa biết**, ký hiệu bắt đầu bằng dấu hỏi chấm như `?mon`, `?sv` hoặc `?ten_mon`. Khi gọi phương thức `store.query(cau_truy_van)`, bộ máy truy vấn của Oxigraph sẽ:

1. Phân tích cú pháp câu lệnh SPARQL và chuyển các mẫu bộ ba trong khối `WHERE` thành biểu thức đại số truy vấn đồ thị.
2. Tra cứu trực tiếp trên các chỉ mục nội bộ của `Store` để tìm mọi nhánh con trong đồ thị khớp đồng thời tất cả các cạnh và đỉnh cố định trong mẫu.
3. Gán từng đỉnh hoặc giá trị `Literal` khớp được vào các biến tương ứng, áp dụng điều kiện lọc nếu có, rồi trả về tập hợp các phép gán thỏa mãn dưới dạng đối tượng `QuerySolutions`.

Khi một biến như `?mon` xuất hiện ở vị trí tân ngữ của mẫu bộ ba thứ nhất và đồng thời xuất hiện ở vị trí chủ ngữ của mẫu bộ ba thứ hai, SPARQL tự động thực hiện phép nối tại đúng đỉnh chung đó trên đồ thị.

### 3.2. Các thành phần cú pháp cơ bản

Trong phạm vi truy vấn cơ bản, câu lệnh SPARQL sử dụng các từ khóa cốt lõi sau:

* **`PREFIX`:** Đặt tên viết tắt cho đường dẫn không gian tên `http://ueh.edu.vn/qlmh/`. Nhờ khai báo `PREFIX qlmh: <http://ueh.edu.vn/qlmh/>`, ta viết ngắn gọn `qlmh:sv_an` thay vì phải lặp lại toàn bộ IRI đầy đủ.
* **`SELECT`:** Liệt kê danh sách các biến cần lấy ra sau khi khớp mẫu thành công, ví dụ `SELECT ?sv ?mon ?ten_mon`.
* **`WHERE { ... }`:** Chứa tập hợp các mẫu bộ ba cần đối chiếu với đồ thị trong `Store`, mỗi mẫu kết thúc bằng dấu chấm `.`.
* **`OPTIONAL { ... }`:** Cho phép khớp mở rộng không bắt buộc. Nếu một đỉnh chưa có cạnh tương ứng trong khối `OPTIONAL` thì dòng kết quả chính vẫn được giữ lại và biến không khớp nhận giá trị rỗng `None`, rất hữu ích khi một môn học chưa được xếp phòng học.
* **`FILTER(...)`:** Đặt điều kiện sàng lọc kết quả sau khi khớp mẫu, chẳng hạn lọc chuỗi văn bản bằng `CONTAINS`, đổi chữ thường bằng `LCASE` hoặc loại trừ một đỉnh bằng phép so sánh `!=`.
* **`ORDER BY`:** Sắp xếp thứ tự các dòng kết quả trả về theo giá trị của biến chỉ định để bảng kết quả nhất quán ở mọi lần chạy.

### 3.3. Cài đặt các truy vấn cơ bản trong hàm `tv3_truy_van_co_ban`

Hàm `tv3_truy_van_co_ban(store)` trong `main.py` nhận kho `store` đã nạp 15 bộ ba từ TV2 và triển khai 4 nhóm truy vấn minh họa trọn vẹn các thao tác cơ bản trên đồ thị có hướng:

#### Nhóm 1: Tìm các đỉnh kế cận đi ra trực tiếp từ một đỉnh

Để tìm toàn bộ các đỉnh kề mà đỉnh `mon_ltdt` có cạnh có hướng đi trực tiếp tới, ta cố định chủ ngữ `qlmh:mon_ltdt` và đặt biến ở cả vị trí cạnh `?quan_he` lẫn đỉnh đích `?dinh_ke`:

```sparql
PREFIX qlmh: <http://ueh.edu.vn/qlmh/>
SELECT ?quan_he ?dinh_ke WHERE {
    qlmh:mon_ltdt ?quan_he ?dinh_ke .
}
ORDER BY ?quan_he
```

#### Nhóm 2: Kết hợp hai mẫu bộ ba để tra cứu sinh viên và tên môn đăng ký

Biến `?mon` đóng vai trò cầu nối giữa cạnh `dang_ky_hoc` đi từ sinh viên vào môn học và cạnh `ten_mon` đi từ môn học ra giá trị `Literal`:

```sparql
PREFIX qlmh: <http://ueh.edu.vn/qlmh/>
SELECT ?sv ?mon ?ten_mon WHERE {
    ?sv qlmh:dang_ky_hoc ?mon .
    ?mon qlmh:ten_mon ?ten_mon .
}
ORDER BY ?sv ?mon
```

#### Nhóm 3: Truy vấn kết hợp `OPTIONAL` cho dữ liệu khuyết cạnh

Trong 3 môn thuộc `khoa_cntt`, hai môn `mon_ltdt` và `mon_csd_lieu` đã có cạnh `hoc_tai_phong`, riêng `mon_python` chưa có phòng học. Nhờ đặt mẫu phòng học vào khối `OPTIONAL`, cả 3 môn đều xuất hiện đầy đủ thay vì làm rơi mất `mon_python`:

```sparql
PREFIX qlmh: <http://ueh.edu.vn/qlmh/>
SELECT ?mon ?ten_mon ?gv ?phong WHERE {
    ?mon qlmh:thuoc_khoa qlmh:khoa_cntt .
    ?mon qlmh:ten_mon ?ten_mon .
    ?gv qlmh:giang_day ?mon .
    OPTIONAL { ?mon qlmh:hoc_tai_phong ?phong . }
}
ORDER BY ?mon
```

#### Nhóm 4: Lọc dữ liệu có điều kiện bằng `FILTER`

Hàm minh họa hai tình huống lọc phổ biến gồm lọc văn bản trên `Literal` và lọc loại trừ trên định danh đỉnh:

```sparql
PREFIX qlmh: <http://ueh.edu.vn/qlmh/>
SELECT ?mon ?ten_mon ?gv WHERE {
    ?gv qlmh:giang_day ?mon .
    ?mon qlmh:ten_mon ?ten_mon .
    FILTER(CONTAINS(LCASE(STR(?ten_mon)), "python") || CONTAINS(LCASE(STR(?ten_mon)), "dữ liệu"))
}
ORDER BY ?mon
```

Và tìm sinh viên khác học chung môn với `sv_an` bằng cách khớp hai đỉnh cùng nối vào `?mon` rồi dùng `FILTER(?ban_cung_lop != qlmh:sv_an)` để không lặp lại chính `sv_an`:

```sparql
PREFIX qlmh: <http://ueh.edu.vn/qlmh/>
SELECT ?ban_cung_lop ?mon ?ten_mon WHERE {
    qlmh:sv_an qlmh:dang_ky_hoc ?mon .
    ?ban_cung_lop qlmh:dang_ky_hoc ?mon .
    ?mon qlmh:ten_mon ?ten_mon .
    FILTER(?ban_cung_lop != qlmh:sv_an)
}
ORDER BY ?ban_cung_lop
```

### 3.4. Kết quả chạy thực tế

Khi chạy `python main.py` trên bộ 15 bộ ba dữ liệu mẫu, phần TV3 in ra kết quả khớp hoàn toàn với sơ đồ đồ thị của TV1 và dữ liệu nạp của TV2:

```text
============================================================
PHẦN TV3: TRUY VẤN SPARQL CƠ BẢN VỚI SELECT VÀ WHERE
============================================================
1. Các đỉnh kế cận đi ra trực tiếp từ đỉnh mon_ltdt:
  * mon_ltdt ==[hoc_tai_phong]==> phong_b101
  * mon_ltdt ==[mo_trong_hoc_ky]==> hk1_2026
  * mon_ltdt ==[ten_mon]==> Lý thuyết đồ thị
  * mon_ltdt ==[thuoc_khoa]==> khoa_cntt

2. Danh sách sinh viên và tên môn học đã đăng ký:
  * Sinh viên: sv_an | Mã môn: mon_ltdt | Tên môn: Lý thuyết đồ thị
  * Sinh viên: sv_binh | Mã môn: mon_ltdt | Tên môn: Lý thuyết đồ thị
  * Sinh viên: sv_chi | Mã môn: mon_csd_lieu | Tên môn: Cơ sở dữ liệu

3. Các môn thuộc khoa_cntt kèm giảng viên và phòng học nếu có:
  * mon_csd_lieu: Cơ sở dữ liệu | Giảng viên: gv_lan | Phòng: phong_b102
  * mon_ltdt: Lý thuyết đồ thị | Giảng viên: gv_minh | Phòng: phong_b101
  * mon_python: Lập trình Python | Giảng viên: gv_minh | Phòng: Chưa xếp phòng

4a. Lọc bằng FILTER các môn có tên chứa từ khóa Python hoặc dữ liệu:
  * mon_csd_lieu: Cơ sở dữ liệu | Phụ trách: gv_lan
  * mon_python: Lập trình Python | Phụ trách: gv_minh

4b. Lọc bằng FILTER tìm sinh viên khác học chung môn với sv_an:
  * Bạn cùng lớp: sv_binh | Học chung môn: mon_ltdt tức Lý thuyết đồ thị
```

Ngoài việc in ra màn hình, hàm `tv3_truy_van_co_ban` cũng trả về một `dict` chứa kết quả của từng câu truy vấn để thuận tiện kiểm tra tự động bằng script [docs/tv3/kiem_tra_tv3.py](docs/tv3/kiem_tra_tv3.py), đồng thời toàn bộ các câu truy vấn trên đã được tích hợp sẵn vào danh sách mẫu trong thẻ **SPARQL** của giao diện web.

---

## Phần 4: Truy vấn nâng cao với ASK và đường đi qua nhiều đỉnh

Phụ trách: Thành viên 4.

### 4.1. Giới thiệu truy vấn nâng cao

Truy vấn cơ bản của TV3 dùng `SELECT` và `WHERE` để đọc thông tin quanh một đỉnh, ví dụ tìm tên môn mà `sv_an` đăng ký. Phần này mở rộng theo hai hướng, đều viết trong hàm `tv4_truy_van_nang_cao(store)`:

* **Kiểm tra đường đi bằng `ASK`:** chỉ cần biết giữa hai đỉnh có đường đi hay không, câu trả lời là `True` hoặc `False`.
* **Tìm đường đi bằng `SELECT`:** liệt kê các đỉnh trung gian và đỉnh đích nằm trên đường đi, kèm tên các quan hệ trên từng cạnh.

Hai khái niệm cần phân biệt xuyên suốt phần này:

| Khái niệm | Ý nghĩa trong đồ thị | Ví dụ |
| :--- | :--- | :--- |
| Quan hệ trực tiếp | Hai đỉnh nối với nhau bằng **một** cạnh | `sv_an` → `mon_ltdt` |
| Đường đi gián tiếp | Hai đỉnh nối với nhau qua **một hay nhiều đỉnh trung gian**, theo đúng chiều các cạnh | `sv_an` → `mon_ltdt` → `khoa_cntt` |

Hàm giữ nguyên hai truy vấn đã có sẵn trong khung (một `ASK` quan hệ trực tiếp và một `SELECT` chuỗi hai cạnh), sau đó bổ sung thêm hai nhóm truy vấn A và B bên dưới. Hàm chỉ đọc dữ liệu từ `Store` của TV2, không ghi thêm bộ ba nào, và trả về `dict` kết quả có cấu trúc để giao diện web có thể dùng lại. Hai hàm phụ `tv4_chay_ask` và `tv4_chay_select` đặt ngay trước hàm chính, dùng để chạy truy vấn và gom kết quả.

### 4.2. Kiểm tra sự tồn tại của đường đi bằng ASK

**Khái niệm.** `ASK` kiểm tra xem khối `WHERE` có khớp với ít nhất một nhóm dữ liệu trong `Store` hay không. Kết quả chỉ có một giá trị logic: `True` nếu khớp, `False` nếu không. `ASK` không trả về danh sách đỉnh, nên nó trả lời được câu hỏi "có đường đi không" nhưng không cho biết đường đi qua đâu.

**Cú pháp và phân tích** (câu hỏi sv_an có tới được khoa_cntt qua đúng hai cạnh hay không):

```sparql
PREFIX qlmh: <http://ueh.edu.vn/qlmh/>
ASK {
    qlmh:sv_an qlmh:dang_ky_hoc ?mon .        # mẫu 1: cạnh đi ra từ sv_an
    ?mon qlmh:thuoc_khoa qlmh:khoa_cntt .     # mẫu 2: từ đỉnh ?mon đi tiếp tới khoa_cntt
}
```

* `PREFIX qlmh:` khai báo tiền tố, `qlmh:sv_an` là cách viết ngắn của `<http://ueh.edu.vn/qlmh/sv_an>`.
* Mỗi dòng trong khối là một mẫu bộ ba Chủ ngữ – Vị ngữ – Tân ngữ. Dấu chấm ngăn cách hai mẫu.
* `?mon` là biến. Vì cả hai mẫu cùng dùng `?mon`, Store phải tìm một đỉnh vừa là đích của cạnh `dang_ky_hoc` từ `sv_an`, vừa là đỉnh xuất phát của cạnh `thuoc_khoa` tới `khoa_cntt`. Đây chính là chỗ hai cạnh được nối thành đường đi.

Cùng ý nghĩa có thể viết gọn bằng Property Path: `qlmh:sv_an qlmh:dang_ky_hoc/qlmh:thuoc_khoa qlmh:khoa_cntt`, trong đó dấu `/` nghĩa là đi hết cạnh thứ nhất rồi tới cạnh thứ hai. Với đường đi có độ dài bất kỳ, chương trình dùng `qlmh:sv_an (!qlmh:khong_ton_tai)+ qlmh:khoa_cntt`: dấu `+` nghĩa là đi một hay nhiều bước, còn `!qlmh:khong_ton_tai` nghĩa là "mọi quan hệ trừ quan hệ này". Vì quan hệ `khong_ton_tai` không có trong dữ liệu, cụm này tương đương "bất kỳ quan hệ nào".

**Kết quả thực tế** (lấy từ `python main.py`, phần TV4):

| Mã | Nội dung kiểm tra | Loại | Kết quả |
| :--- | :--- | :--- | :---: |
| A1 | `sv_an` `dang_ky_hoc` `mon_ltdt` | Quan hệ trực tiếp | `True` |
| A2 | `sv_an` → `?mon` → `khoa_cntt` (ghép hai mẫu bộ ba) | Đường đi 2 cạnh | `True` |
| A2b | Như A2 nhưng viết bằng `dang_ky_hoc/thuoc_khoa` | Đường đi 2 cạnh | `True` |
| A3 | `sv_an` → `?mon` → `"Lý thuyết đồ thị"` | Đường đi 2 cạnh tới Literal | `True` |
| A4 | `sv_an` tới `khoa_cntt` với dấu `+` | Đường đi độ dài bất kỳ | `True` |
| A5 | `sv_an` `dang_ky_hoc` `mon_csd_lieu` | Quan hệ trực tiếp | `False` |
| A5b | `sv_an` tới `phong_b102` với dấu `+` | Đường đi độ dài bất kỳ | `False` |
| A5c | `khoa_cntt` tới `sv_an` với dấu `+` | Đường đi ngược chiều | `False` |

Ba kết quả `False` ứng với ba lý do khác nhau: `sv_an` không đăng ký `mon_csd_lieu` nên không có cạnh trực tiếp (A5); `phong_b102` chỉ liên kết với `mon_csd_lieu`, mà từ `sv_an` không đi tới được đỉnh này (A5b); và các cạnh có hướng, nên có đường từ `sv_an` tới `khoa_cntt` không có nghĩa là có đường theo chiều ngược lại (A5c).

![Hình 4.1. Kết quả chạy các truy vấn ASK](docs/tv4/ket_qua_ask.png)

*Hình 4.1:* Kết quả các truy vấn `ASK` khi chạy chương trình, đối chiếu tại [log kiểm thử TV4](docs/tv4/kiem_tra_tv4.txt).

### 4.3. Tìm đường đi qua nhiều đỉnh liên tiếp

**Nguyên lý.** Để lấy ra các đỉnh trên đường đi, ta thay `ASK` bằng `SELECT` và đặt các biến vào những vị trí cần biết. Hai mẫu bộ ba liên tiếp được nối với nhau nhờ **đỉnh trung gian dùng chung**: tân ngữ của mẫu 1 chính là chủ ngữ của mẫu 2.

```
mẫu 1:   sv_an      ?quan_he_1   ?trung_gian
mẫu 2:   ?trung_gian ?quan_he_2   ?dich
```

**Đường đi có thật trong dữ liệu.** Đường đi `sv_an → mon_ltdt → khoa_cntt` gồm hai cạnh: `dang_ky_hoc` (bộ ba số 1) và `thuoc_khoa` (bộ ba số 10 trong bảng dữ liệu TV1). Trong đó `sv_an` là đỉnh bắt đầu, `mon_ltdt` là đỉnh trung gian và `khoa_cntt` là đỉnh đích.

```sparql
SELECT ?quan_he_1 ?trung_gian ?quan_he_2 ?dich WHERE {
    qlmh:sv_an ?quan_he_1 ?trung_gian .
    ?trung_gian ?quan_he_2 ?dich .
    FILTER(?dich = qlmh:khoa_cntt)
}
```

Kết quả: `sv_an --[dang_ky_hoc]--> mon_ltdt --[thuoc_khoa]--> khoa_cntt` (1 dòng). Tên hai quan hệ cũng là biến nên được trả về cùng đường đi.

Đường đi thứ hai tới giá trị văn bản dùng `FILTER(isLiteral(?ten))` để chỉ nhận đích là Literal:

```sparql
SELECT ?quan_he_1 ?trung_gian ?quan_he_2 ?ten WHERE {
    qlmh:sv_an ?quan_he_1 ?trung_gian .
    ?trung_gian ?quan_he_2 ?ten .
    FILTER(isLiteral(?ten))
}
```

Kết quả: `sv_an --[dang_ky_hoc]--> mon_ltdt --[ten_mon]--> "Lý thuyết đồ thị"`. Đích ở đây là một giá trị văn bản (Literal), không phải đỉnh có định danh.

Chương trình còn chạy ba truy vấn bổ sung:

| Mã | Mục đích | Kết quả thực tế |
| :--- | :--- | :--- |
| B3 | Bỏ cố định đích, dò mọi đường đi đúng 2 cạnh từ `sv_an` | 4 đường, qua `mon_ltdt` tới `phong_b101`, `hk1_2026`, `"Lý thuyết đồ thị"`, `khoa_cntt` |
| B4 | Đường đi 3 cạnh `sv_an` → môn → khoa ← môn khác cùng khoa (cạnh thứ ba đi ngược chiều, viết bằng cách đảo vị trí chủ ngữ và tân ngữ) | `mon_csd_lieu` và `mon_python` |
| B5 | Property Path `+` từ `sv_an` | 5 đỉnh đến được: `mon_ltdt`, `khoa_cntt`, `hk1_2026`, `phong_b101`, `"Lý thuyết đồ thị"` |

**Giới hạn cần nhớ.** Property Path như `(...)+` chỉ cho biết đỉnh nào **đến được**, không trả về đường đi qua những đỉnh nào (B5 chỉ liệt kê đích, không có đỉnh trung gian). Muốn thấy đỉnh trung gian thì phải viết rõ từng mẫu bộ ba như B1 đến B4, nên số cạnh phải biết trước khi viết truy vấn. Vì vậy `ASK` và Property Path dùng để **kiểm tra tồn tại**, còn `SELECT` với các mẫu bộ ba liên tiếp dùng để **lấy các đỉnh của đường đi**. Bài toán tìm đường đi ngắn nhất độ dài tùy ý được TV5 giải bằng `networkx` ở Phần 5.

![Hình 4.2. Kết quả chạy các truy vấn SELECT](docs/tv4/ket_qua_select.png)

*Hình 4.2:* Kết quả các truy vấn `SELECT` từ B1 đến B5 khi chạy chương trình.

### 4.4. Minh họa trực quan các bước dò tìm đường đi

Hai hình dưới đây vẽ lại đúng đồ thị 15 đỉnh, 15 cạnh của TV1 (dùng chung hàm dựng đồ thị và bố cục phân tầng của dự án). Đường đi được lấy trực tiếp từ kết quả `SELECT` trên `Store`. Đỉnh bắt đầu có viền xanh lá, đỉnh trung gian viền cam, đỉnh đích viền tím; cạnh đang truy vấn màu đỏ đánh số theo thứ tự duyệt; phần còn lại của đồ thị được làm mờ.

![Hình 4.3. Đường đi sv_an → mon_ltdt → khoa_cntt](docs/tv4/hinh_4_1_duong_di_sv_an_den_khoa.png)

*Hình 4.3:* Dò tìm đường đi `sv_an → mon_ltdt → khoa_cntt` (tương ứng truy vấn B1 và câu `ASK` A2). Bước (1): mẫu bộ ba thứ nhất tìm cạnh đi ra từ `sv_an`, được `?trung_gian = mon_ltdt` qua `dang_ky_hoc`. Bước (2): từ `mon_ltdt`, mẫu bộ ba thứ hai tìm cạnh đi tới `?dich`, `FILTER` giữ lại `khoa_cntt` qua `thuoc_khoa`. Hai mẫu dùng chung biến `?trung_gian` nên nối thành một chuỗi.

![Hình 4.4. Đường đi sv_an → mon_ltdt → "Lý thuyết đồ thị"](docs/tv4/hinh_4_2_duong_di_sv_an_den_ten_mon.png)

*Hình 4.4:* Dò tìm đường đi `sv_an → mon_ltdt → "Lý thuyết đồ thị"` (tương ứng truy vấn B2 và câu `ASK` A3). Cạnh thứ hai là `ten_mon`, dẫn tới ô nét đứt là `Literal`. Ô này là giá trị văn bản gắn với môn học, không phải thực thể có định danh; hàm `isLiteral` giúp phân biệt nó với các đích thực thể như `khoa_cntt`, `hk1_2026`, `phong_b101`.

### 4.5. Nhận xét và kiểm chứng thực nghiệm

* Chương trình trả lời chính xác cả ba loại câu hỏi: có quan hệ trực tiếp không, có đường đi nhiều cạnh không (kể cả tới `Literal`), và đường đi đó đi qua những đỉnh trung gian nào. Cả ba trường hợp `False` đều cho kết quả đúng với tính chất đồ thị có hướng.
* Cách ghép mẫu bộ ba qua biến trung gian và cách dùng Property Path dấu `/` cho cùng kết luận trên đường đi có độ dài cố định.
* Trong bài toán quản lý môn học, truy vấn nhiều bước giúp suy ra tri thức liên kết gián tiếp: sinh viên thuộc khoa nào thông qua môn học đăng ký, học tại phòng nào và những môn học khác thuộc cùng khoa quản lý.
* Hạn chế tự nhiên của SPARQL: câu lệnh `SELECT` cần chỉ định trước số bước cạnh muốn bóc tách đỉnh trung gian, còn toán tử Property Path `+` kiểm tra liên thông độ dài bất kỳ nhưng không trả về danh sách đỉnh trung gian. Bài toán tìm đường đi ngắn nhất tổng quát được giải quyết bổ sung bằng thuật toán đồ thị ở Phần 5.
* Kiểm thử tự động bằng `python docs/tv4/kiem_tra_tv4.py` đạt trọn vẹn tất cả 6 nhóm trường hợp kiểm tra và đảm bảo `Store` không bị biến đổi sau truy vấn (chi tiết tại [GHI_CHU_BAN_GIAO_TV4.md](GHI_CHU_BAN_GIAO_TV4.md)).

---

## Phần 5: Quy trình làm việc nhóm qua Git và 3 phần mở rộng

Phụ trách: Thành viên 5.

### 5.1. Quy trình làm việc nhóm qua Git

TV5 dựng khung dự án ban đầu gồm `main.py` chia sẵn hàm từ TV2 đến TV5, `DATA_TV1.md`, `BAO_CAO_CHUNG.md`, `TOM_TAT_ON_BAI.md`, `requirements.txt` và `.gitignore`, rồi hướng dẫn cả nhóm làm việc theo luồng sau (chi tiết ở [README.md](README.md)):

1. Mỗi thành viên có một nhánh riêng `tv1` đến `tv5`, tạo từ bản `main` mới nhất bằng `git switch -c`. Không viết code trực tiếp trên `main`.
2. Mỗi người chỉ sửa đúng hàm và mục tài liệu được giao, không đổi tên hàm trong `main.py` để luồng gọi `main()` không bị gãy.
3. Sau khi chạy thử `python main.py`, thành viên `git add` đúng các tệp của mình, `git commit`, đồng bộ `origin/main` rồi `git push` nhánh lên GitHub.
4. Thành viên tạo Pull Request vào `main`; nhóm trưởng xem thẻ **Files changed**, xử lý xung đột nếu có rồi gộp.
5. Các giai đoạn gộp lần lượt: TV1 (dữ liệu), TV2 (nạp dữ liệu), TV3 và TV4 (truy vấn), TV5 (mở rộng và tổng hợp).

TV5 thực hiện đúng quy trình này cho nhánh `tv5`. Dữ liệu và code của TV2 đã có sẵn trong `main` nên phần mở rộng chạy được trên bộ 15 bộ ba mà TV2 nạp.

### 5.2. Phần mở rộng 1: Trực quan hóa đồ thị, suy diễn `SPARQL CONSTRUCT` và tuần tự hóa chuẩn W3C

Hàm `tv5_mo_rong_1_ve_do_thi(store, thu_muc_xuat=".")` cùng các hàm bổ trợ `tv5_suy_dien_construct(store)` và `tv5_xuat_dinh_dang_rdf(store, dinh_dang)` khai thác trực tiếp tầng mô hình hóa RDF của Oxigraph:

1. **Dựng đồ thị phân tầng từ `Store`:** Duyệt toàn bộ bộ bốn `Quad` trong `Store` sang đồ thị có hướng `nx.DiGraph` qua hàm `dung_do_thi` (tự động nhận diện `DefaultGraph`, các `NamedGraph` và lọc bỏ các nút trung gian nội bộ khi dùng `RDF-star`). Phân loại từng đỉnh vào 7 nhóm màu theo tiền tố định danh hoặc kiểu `Literal`, sau đó bố trí phân tầng 3 cột tối ưu giảm cạnh cắt nhau bằng `bo_tri_phan_tang`.
2. **Suy diễn tri thức ẩn bằng `SPARQL CONSTRUCT`:** Thay vì chỉ đọc bảng biến như `SELECT`, Oxigraph hỗ trợ câu lệnh `CONSTRUCT` sinh trực tiếp một đồ thị RDF mới gồm các cạnh ngầm định chưa từng nhập tay. Trên bộ 15 bộ ba gốc, `tv5_suy_dien_construct` tự động phát hiện **7 cạnh tri thức ẩn** thuộc 3 quan hệ mới (`sv_an ==[hoc_cung_lop]==> sv_binh`, giảng viên `day_sinh_vien`, sinh viên `hoc_tai_khoa`) mà không làm biến đổi 15 bộ ba gốc trong `Store`.
3. **Tuần tự hóa đa định dạng chuẩn W3C:** Thông qua bộ xuất viết bằng Rust (`store.dump` và `pyoxigraph.serialize`), hàm `tv5_xuat_dinh_dang_rdf` xuất kho dữ liệu sống ra đủ **5 chuẩn W3C** gồm `Turtle (.ttl)`, `TriG (.trig)` (giữ nguyên các `Named Graphs`), `N-Triples (.nt)`, `N-Quads (.nq)` và `JSON-LD (.jsonld)`.
4. **Xuất đồ thị tĩnh và tương tác:** Vẽ ảnh `do_thi_mon_hoc.png` bằng `matplotlib` và xuất trang tương tác `do_thi_mon_hoc.html` bằng `pyvis`.

Bảng màu dùng chung cho ảnh PNG, trang HTML và giao diện web (màu nền nhạt, viền đậm cùng tông):

| Nhóm đỉnh | Nhận diện | Số đỉnh (kho gốc) |
| :--- | :--- | :---: |
| Sinh viên | tiền tố `sv_` | 3 |
| Giảng viên | tiền tố `gv_` | 2 |
| Môn học | tiền tố `mon_` | 3 |
| Khoa | tiền tố `khoa_` | 1 |
| Học kỳ | tiền tố `hk` | 1 |
| Phòng học | tiền tố `phong_` | 2 |
| Giá trị Literal | kiểu `Literal`, viền nét đứt | 3 |

Kết quả trên kho gốc: **15 đỉnh và 15 cạnh gốc** (12 thực thể và 3 `Literal`), khi bật lớp suy diễn `CONSTRUCT` mở rộng lên **22 cạnh**.

![Hình 5.1. Đồ thị quản lý môn học được vẽ từ dữ liệu trong Oxigraph](docs/tv5/do_thi_mon_hoc.png)

*Hình 5.1:* Đồ thị có hướng do hàm `tv5_mo_rong_1_ve_do_thi` xuất ra. Tên quan hệ ghi trên từng cạnh, chú giải màu ở dưới ảnh.

### 5.3. Phần mở rộng 2: Thực nghiệm tốc độ nhân Rust, chỉ mục `POSG` và lưu trữ bền vững `RocksDB`

Khác với các thư viện đồ thị thuần Python (như `rdflib`), thế mạnh cốt lõi của **Oxigraph** nằm ở **nhân xử lý viết bằng Rust**, hệ thống **chỉ mục hoán vị bộ bốn (`SPOG`, `POSG`, `OSPG`, `GSPO`)** và động cơ lưu trữ khóa-giá trị **RocksDB** trên ổ đĩa. Hàm `tv5_mo_rong_2_do_toc_do(so_bo_ba=5000, kiem_tra_rocksdb=True)` tạo kho giả lập độc lập và kiểm chứng đồng thời 6 chỉ số bằng `time.perf_counter`:

* **Ba cơ chế nạp dữ liệu:** So sánh `store.add` (thêm lẻ từng bộ ba), `store.extend` (nạp lô trong một giao dịch) và `store.bulk_extend` (cơ chế nạp khối tốc độ cao đặc trưng của nhân Rust khi đổ hàng chục ngàn tới hàng trăm ngàn bộ ba).
* **Bộ máy SPARQL so với quét thẳng cây chỉ mục `POSG`:** Đối chiếu thời gian chạy câu lệnh `store.query("SELECT ?sv WHERE { ?sv qlmh:dang_ky_hoc qlmh:mon_gia_lap_1 }")` với thao tác gọi trực tiếp `store.quads_for_pattern(None, p, o)` — phương thức bỏ qua bước phân tích cú pháp chuỗi SPARQL để nhảy thẳng vào cây chỉ mục `POSG` (Predicate – Object – Subject – Graph).
* **Kiểm chứng lưu trữ bền vững `RocksDB` trên ổ đĩa:** Mở `Store(thu_muc_dia)`, nạp 5.000 bộ ba, gọi `flush()` đẩy xuống các tệp `.sst` của RocksDB, đóng hoàn toàn đối tượng `Store`, sau đó mở lại ở chế độ chỉ đọc `Store.read_only(thu_muc_dia)` để xác nhận dữ liệu bảo toàn 100% sau khi tắt tiến trình.

Số liệu đo thực tế trên máy kiểm thử của nhóm (đối chiếu tại [docs/tv5/kiem_tra_tv5.txt](docs/tv5/kiem_tra_tv5.txt)):

| Chỉ số thực nghiệm với 5.000 bộ ba | Kết quả |
| :--- | :--- |
| Nạp từng bộ ba (`store.add`) | 6.27 ms |
| Nạp lô theo giao dịch (`store.extend`) | 5.89 ms |
| Nạp khối nhân Rust (`store.bulk_extend`) | 6.26 ms |
| Truy vấn `SPARQL SELECT` trung bình 10 lần | 0.08 ms (100 kết quả) |
| Quét trực tiếp chỉ mục `POSG` (`quads_for_pattern`) TB 10 lần | 0.034 ms (nhanh gấp ~2,3 lần SPARQL) |
| Lưu đĩa `RocksDB` (`Store(path)` + `flush()`) | 66.16 ms (sinh 5 tệp `.sst`, 710.4 KB) |
| Mở lại từ đĩa `Store.read_only(path)` & kiểm toàn vẹn | 16.23 ms (bảo toàn 5.000 / 5.000 bộ ba — 100%) |

Cách đọc kết quả: ở quy mô lớn (20.000 – 100.000+ bộ ba trên ổ đĩa), `bulk_extend` giảm đáng kể chi phí khóa giao dịch so với `add`, trong khi chỉ mục `POSG` cho thời gian tra cứu ở mức vài chục micro-giây.

### 5.4. Phần mở rộng 3: Đường đi ngắn nhất `BFS` so với `Dijkstra` trên trọng số `RDF-star`, `Named Graphs` và sắp xếp `Tô-pô`

Trong RDF truyền thống, mỗi cạnh `Subject – Predicate – Object` không có sẵn ô chứa trọng số số học. Oxigraph hỗ trợ chuẩn mới **RDF 1.2 / RDF-star** cho phép gắn siêu dữ liệu trực tiếp lên một cạnh theo cú pháp `<<?mon_truoc qlmh:tien_quyet ?mon_sau>> qlmh:trong_so ?do_kho`, đồng thời hỗ trợ **Named Graphs** (thành phần thứ 4 của `Quad`) để phân tách dữ liệu theo từng học kỳ (`GRAPH qlmh:hk1_2026`, `GRAPH qlmh:hk2_2026`) và **SPARQL Update** (`INSERT DATA` / `DELETE`) để cập nhật đồ thị sống.

TV5 xây dựng hàm `tv5_nap_du_lieu_mo_rong(store)` kế thừa nguyên vẹn 15 bộ ba chuẩn của TV1–TV4 và bổ sung đồ thị con môn học tiên quyết (`tien_quyet`) có trọng số `RDF-star` cùng 2 `Named Graphs` học kỳ, từ đó mở rộng hàm `tv5_mo_rong_3_duong_di_ngan_nhat(..., thuat_toan="bfs"|"dijkstra")` và hàm `tv5_thu_tu_hoc_topo(store)`:

* **So sánh `BFS` (`nx.shortest_path`) và `Dijkstra` (`nx.dijkstra_path`):**
  * `BFS` chỉ đếm số bước cạnh nên chọn nhánh đi tắt 2 bước `mon_nhap_mon_lt => mon_ctdl_nang_cao => mon_do_an_tot_nghiep`, nhưng tổng trọng số độ khó lên tới **10.0** (`5.0 + 5.0`).
  * `Dijkstra` đọc trọng số `RDF-star` từ Oxigraph nên chọn lộ trình 3 bước `mon_nhap_mon_lt => mon_python => mon_ltdt => mon_do_an_tot_nghiep` có tổng trọng số tối ưu chỉ **7.0** (`2.0 + 3.0 + 2.0`).
* **Sắp xếp Tô-pô (`Topological Sort`) và phát hiện chu trình:** Hàm `tv5_thu_tu_hoc_topo` rút trích đồ thị có hướng không chu trình (DAG) của quan hệ `tien_quyet`, dùng `nx.topological_generations` chia tự động thành **4 chặng học hợp lệ** (Chặng 1: `mon_nhap_mon_lt` → Chặng 2: `mon_ctdl_nang_cao`, `mon_python` → Chặng 3: `mon_csd_lieu`, `mon_ltdt` → Chặng 4: `mon_do_an_tot_nghiep`), đồng thời dùng `nx.find_cycle` cảnh báo ngay nếu dữ liệu cập nhật qua `SPARQL Update` tạo ra vòng lặp tiên quyết bất hợp lệ.

| Trường hợp kiểm nghiệm | Kết quả |
| :--- | :--- |
| Kho gốc: `sv_an` → `Lý thuyết đồ thị` (có hướng, `BFS`) | `sv_an => mon_ltdt => Lý thuyết đồ thị` (2 bước) |
| Kho gốc: `sv_an` → `gv_minh` (có hướng / vô hướng) | Có hướng: không có đường; Vô hướng: 2 bước qua `mon_ltdt` (ngược chiều `giang_day`) |
| Kho mở rộng: `mon_nhap_mon_lt` → `mon_do_an_tot_nghiep` (`BFS`) | 2 bước qua `mon_ctdl_nang_cao`, tổng trọng số `RDF-star` = **10.0** |
| Kho mở rộng: `mon_nhap_mon_lt` → `mon_do_an_tot_nghiep` (`Dijkstra`) | 3 bước qua `mon_python => mon_ltdt`, tổng trọng số `RDF-star` tối ưu = **7.0** |
| Sắp xếp Tô-pô trên đồ thị tiên quyết (`tv5_thu_tu_hoc_topo`) | Hợp lệ DAG, chia chính xác 4 chặng học tuần tự; tự động bắt chu trình khi chèn cạnh ngược |

### 5.5. Giao diện web tương tác

Để cả nhóm thao tác và trình bày trực quan khi vấn đáp, TV3 thiết kế giao diện web tương tác nền sáng và kết nối với máy chủ cục bộ `python giao_dien_web.py`, tích hợp trực tiếp kho `Store` của TV1–TV4 cùng toàn bộ 3 gói mở rộng chuyên sâu Oxigraph của TV5 trong `main.py`. Máy chủ chỉ dùng thư viện chuẩn của Python, còn phần hiển thị là HTML, CSS và JavaScript thuần (hỗ trợ cả cấu trúc thư mục `giao_dien/` trên Git lẫn gói nén phẳng không tạo thư mục khi nộp bài).

Các chức năng:

| Khu vực | Chức năng |
| :--- | :--- |
| Thanh điều khiển Store | Chuyển đổi tức thì giữa **15 bộ ba gốc** và kho **Mở rộng** (`Named Graphs` + `RDF-star`); bật/tắt lớp cạnh suy diễn **`CONSTRUCT` (+7 cạnh)** ngay trên đồ thị |
| Đồ thị | Kéo thả đỉnh, phóng to thu nhỏ, bố trí **Phân tầng** & **Lực đẩy**, tìm đỉnh không dấu (`/`), lọc nhóm màu, phân biệt trực quan cạnh gốc, cạnh `RDF-star` và cạnh nét đứt `CONSTRUCT` |
| Khám phá | Chi tiết đỉnh được chọn (nhóm, IRI, bậc vào/ra, nhãn `CONSTRUCT`, trọng số `w` và `Named Graph` của từng cạnh); xuất ảnh PNG và trang HTML |
| Đường đi | Đối sánh trực tiếp **`BFS · Ít cạnh`** và **`Dijkstra · RDF-star`**, nút thử nhanh lộ trình tiên quyết, hạt dẫn đường chuyển động và bảng **Lộ trình học Tô-pô (DAG)** |
| Hiệu năng | Đo thực nghiệm `add`, `extend`, **`bulk_extend`**, **`SPARQL TB`**, **`Chỉ mục POSG` (`quads_for_pattern`)** và kiểm chứng lưu đĩa **`RocksDB`** (`.sst`, `read_only`, bảo toàn 100%) |
| SPARQL | Chạy `SELECT`, `ASK`, `CONSTRUCT`, truy vấn trọng số **`RDF-star <<?s ?p ?o>>`** và truy vấn học kỳ **`Named Graph (GRAPH ?hk)`** |
| Bộ ba | Cập nhật đồ thị sống bằng **`SPARQL Update`** (`INSERT DATA` / `DELETE`), lọc bộ ba không dấu và xuất trực tiếp **5 chuẩn W3C** (`Turtle`, `TriG`, `N-Triples`, `N-Quads`, `JSON-LD`) |

![Hình 5.2. Giao diện tổng quan](docs/tv5/giao_dien_tong_quan.png)

*Hình 5.2:* Đồ thị bố trí phân tầng trên nền sáng, thanh chuyển đổi dữ liệu Store, bật suy diễn `CONSTRUCT`, chú giải nhóm màu và dải thống kê.

![Hình 5.3. Tìm đường đi ngắn nhất trên giao diện](docs/tv5/giao_dien_duong_di.png)

*Hình 5.3:* Đối sánh đường đi ngắn nhất (`BFS` / `Dijkstra RDF-star`) được tô sáng trên đồ thị kèm lộ trình từng bước.

![Hình 5.4. Chạy truy vấn SPARQL trên giao diện](docs/tv5/giao_dien_sparql.png)

*Hình 5.4:* Chạy truy vấn `SPARQL` trực tiếp trên `Store` trong trình duyệt.

Hướng dẫn cài đặt, cách dùng chi tiết và xử lý sự cố nằm trong [README_GIAO_DIEN.md](README_GIAO_DIEN.md).

### 5.6. Kiểm tra kết quả

Chạy từ thư mục gốc dự án:

```bash
python docs/tv5/kiem_tra_tv5.py
```

Script kiểm tra tự động các nội dung sau và in `KẾT QUẢ: Tất cả kiểm tra TV5 đều đạt.` khi đạt toàn bộ:

| Nội dung kiểm tra | Kết quả mong đợi |
| :--- | :--- |
| Đồ thị gốc & `SPARQL CONSTRUCT` | 15 đỉnh, 15 cạnh gốc; suy diễn `CONSTRUCT` phát hiện đúng 7 cạnh ẩn (tổng 22 cạnh) mà không biến đổi `Store` |
| Xuất 5 chuẩn W3C & ảnh đồ thị | Tuần tự hóa thành công `Turtle`, `TriG`, `N-Triples`, `N-Quads`, `JSON-LD` và xuất `docs/tv5/do_thi_mon_hoc.png` |
| `BFS` vs `Dijkstra (RDF-star)` & `Tô-pô` | Đúng trên kho gốc; trên kho mở rộng `BFS` chọn 2 bước (`w=10.0`), `Dijkstra` chọn 3 bước (`w=7.0`), Tô-pô chia 4 chặng và bắt được chu trình |
| Đo tốc độ Rust, `POSG` & `RocksDB` | 5.000 bộ ba đo đủ `add`, `extend`, `bulk_extend`, `SPARQL`, `quads_for_pattern` và mở lại `RocksDB` `read_only` bảo toàn 100% |
| Máy chủ & các API mở rộng | `/api/do-thi`, `/api/duong-di`, `/api/do-toc-do`, `/api/sparql`, `/api/xuat-rdf`, `/api/che-do-du-lieu`, `/api/cap-nhat-bo-ba` đều đạt; chặn tệp ngoài danh sách (`404`) |

### 5.7. Lưu ý kỹ thuật phần mở rộng và giao diện

* Ba hàm `tv5_mo_rong_*` giữ nguyên tên hàm và giá trị tham số mặc định để luồng chạy tuần tự trong `python main.py` hoạt động liền mạch, đồng thời trả về dữ liệu có cấu trúc cho giao diện web tái sử dụng.
* Bố trí phân tầng nhận diện nhóm đỉnh theo tiền tố định danh (`sv_`, `gv_`, `mon_`, `khoa_`, `hk`, `phong_`); các đỉnh có tiền tố mới tự động xếp vào nhóm `"Khác"` hoặc mở rộng dễ dàng trong bảng `NHOM_DINH` của `main.py`.
* Chi tiết hướng dẫn vận hành giao diện và kiểm thử lưu tại [README_GIAO_DIEN.md](README_GIAO_DIEN.md) và [GHI_CHU_BAN_GIAO_TV5.md](GHI_CHU_BAN_GIAO_TV5.md).

---

## Kết luận chung

Thông qua đồ án tìm hiểu hệ quản trị cơ sở dữ liệu đồ thị **Oxigraph** cùng thư viện **`pyoxigraph`** trên ngôn ngữ Python, nhóm đã giải quyết trọn vẹn từ cơ sở lý thuyết đến thực nghiệm ứng dụng trên bài toán Quản lý môn học tại trường đại học:

1. **Về mô hình hóa lý thuyết đồ thị:** Làm rõ cách Oxigraph biểu diễn đồ thị có hướng có nhãn thông qua mô hình dữ liệu chuẩn **RDF**, trong đó mỗi bộ ba Chủ ngữ – Vị ngữ – Tân ngữ tạo thành một cạnh có hướng nối giữa các thực thể `NamedNode` hoặc từ thực thể tới giá trị thuộc tính `Literal`.
2. **Về lưu trữ và truy vấn SPARQL:** Hiện thực quy trình nạp lô 15 bộ ba dữ liệu mẫu vào kho `Store`, khai thác linh hoạt ngôn ngữ **SPARQL** từ truy vấn cơ bản (`SELECT`, `WHERE`, `OPTIONAL`, `FILTER`) tìm đỉnh kế cận và lọc điều kiện đến truy vấn nâng cao (`ASK`, ghép chuỗi nhiều mẫu bộ ba và Property Path `/`, `+`) kiểm tra tính liên thông có hướng.
3. **Về khai thác chuyên sâu kiến trúc Oxigraph và thuật toán đồ thị:** Phát huy trọn vẹn các thế mạnh đặc trưng của Oxigraph gồm suy diễn đồ thị **`SPARQL CONSTRUCT`**, cập nhật sống **`SPARQL Update`**, quản lý đa đồ thị **`Named Graphs`**, gắn trọng số cạnh bằng **`RDF 1.2 / RDF-star`** để đối sánh **`BFS`** với **`Dijkstra`** kèm sắp xếp **`Tô-pô`**, tuần tự hóa **5 chuẩn W3C**, cũng như kiểm chứng thực nghiệm tốc độ nhân **Rust** (`bulk_extend`), cây chỉ mục hoán vị **`POSG`** (`quads_for_pattern`) và động cơ lưu trữ bền vững **`RocksDB`** trên ổ đĩa.

---

## Tài liệu tham khảo

1. W3C (2014), *RDF 1.1 Concepts and Abstract Syntax*, https://www.w3.org/TR/rdf11-concepts/
2. W3C (2013), *SPARQL 1.1 Query Language*, https://www.w3.org/TR/sparql11-query/
3. Oxigraph Project, *Oxigraph & PyOxigraph Official Documentation*, https://oxigraph.org/pyoxigraph/stable/index.html
4. NetworkX Developers, *NetworkX — Network Analysis in Python*, https://networkx.org/documentation/stable/
5. West Health Institute, *PyVis — Interactive Network Visualizations*, https://pyvis.readthedocs.io/en/latest/
