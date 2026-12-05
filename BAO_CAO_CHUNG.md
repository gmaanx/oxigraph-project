# Báo cáo chung đồ án môn Lý thuyết đồ thị

Đề tài: Tìm hiểu hệ quản trị cơ sở dữ liệu đồ thị Oxigraph qua thư viện `pyoxigraph` trên Python với bài toán Quản lý môn học tại trường đại học.

## Thông tin phân công nhóm 5 thành viên

| Thành viên | Vai trò chính | Nhánh Git | Trạng thái |
| :--- | :--- | :--- | :--- |
| TV1 | Cơ sở lý thuyết RDF, vẽ sơ đồ và lập bảng dữ liệu 10 đến 15 đỉnh | `tv1` | Đã hoàn thành |
| TV2 | Cài đặt `pyoxigraph` và nạp bộ dữ liệu mẫu vào `Store` | `tv2` | Đã hoàn thành |
| TV3 | Lý thuyết SPARQL và viết hàm truy vấn cơ bản `SELECT` với `WHERE` | `tv3` | Đã hoàn thành |
| TV4 | Viết hàm truy vấn nâng cao `ASK` và đường đi nhiều cạnh | `tv4` | Đã hoàn thành |
| TV5 | Khởi tạo khung Git, viết 3 phần mở rộng trực quan, đo tốc độ, đường đi ngắn nhất và giao diện web | `tv5` | Đã hoàn thành |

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

Điều này giúp tạo thành một đồ thị dữ liệu có nhiều mối liên kết thay vì những thông tin riêng lẻ, đồng thời tạo điều kiện cho việc truy vấn dữ liệu ở các phần tiếp theo của đồ án.

#### 1.3.4. Sơ đồ đồ thị có hướng minh họa

Từ danh sách thực thể và 15 bộ ba dữ liệu đã xây dựng, nhóm biểu diễn mô hình quản lý môn học dưới dạng đồ thị có hướng như sau:

```mermaid
flowchart LR
    subgraph SV["SINH VIÊN"]
        sv_an["sv_an - Nguyễn Văn An"]
        sv_binh["sv_binh - Trần Thị Bình"]
        sv_chi["sv_chi - Lê Minh Chi"]
    end

    subgraph MH["MÔN HỌC"]
        mon_ltdt["mon_ltdt - Lý thuyết đồ thị"]
        mon_csd["mon_csd_lieu - Cơ sở dữ liệu"]
        mon_python["mon_python - Lập trình Python"]
    end

    subgraph GV["GIẢNG VIÊN"]
        gv_minh["gv_minh - Trần Minh"]
        gv_lan["gv_lan - Nguyễn Thị Lan"]
    end

    khoa_cntt["Khoa CNTT"]
    hk1_2026["Học kỳ 1 năm 2026"]
    phong_b101["Phòng B1.01"]
    phong_b102["Phòng B1.02"]

    ten_ltdt["Literal: Lý thuyết đồ thị"]
    ten_csd["Literal: Cơ sở dữ liệu"]
    ten_python["Literal: Lập trình Python"]

    sv_an -->|dang_ky_hoc| mon_ltdt
    mon_ltdt -->|ten_mon| ten_ltdt
    gv_minh -->|giang_day| mon_ltdt

    sv_binh -->|dang_ky_hoc| mon_ltdt
    sv_chi -->|dang_ky_hoc| mon_csd

    mon_csd -->|ten_mon| ten_csd
    mon_python -->|ten_mon| ten_python

    gv_lan -->|giang_day| mon_csd
    gv_minh -->|giang_day| mon_python

    mon_ltdt -->|thuoc_khoa| khoa_cntt
    mon_csd -->|thuoc_khoa| khoa_cntt
    mon_python -->|thuoc_khoa| khoa_cntt

    mon_ltdt -->|mo_trong_hoc_ky| hk1_2026

    mon_ltdt -->|hoc_tai_phong| phong_b101
    mon_csd -->|hoc_tai_phong| phong_b102
```

**Hình 1.** Sơ đồ đồ thị RDF minh họa hệ thống quản lý môn học tại trường đại học.

Sơ đồ thể hiện hướng liên kết từ Subject đến Object, trong đó Predicate được ghi trên từng cạnh để mô tả ý nghĩa của mối quan hệ. Ba nút Literal thể hiện giá trị tên môn học, còn các đỉnh thực thể thể hiện những đối tượng được quản lý trong hệ thống.

#### 1.3.5. Nhận xét về mô hình dữ liệu

Mô hình minh họa gồm 12 thực thể có định danh, 3 giá trị Literal và 15 bộ ba dữ liệu RDF. Các bộ ba được tổ chức thành một đồ thị có hướng, thể hiện mối quan hệ giữa sinh viên, môn học, giảng viên, khoa, học kỳ và phòng học.

Thông qua mô hình này, có thể nhận thấy RDF cho phép biểu diễn thông tin một cách linh hoạt bằng các bộ ba, trong đó một thực thể có thể tham gia nhiều mối quan hệ khác nhau. Điều này giúp việc mở rộng dữ liệu và khai thác thông tin trở nên thuận tiện.

Bộ dữ liệu trên là dữ liệu giả lập phục vụ mục đích minh họa trong đồ án, không phải dữ liệu đăng ký học thực tế của trường đại học.

Trong bước triển khai tiếp theo, Thành viên 2 sẽ sử dụng danh sách thực thể và bảng bộ ba này để xây dựng các đối tượng RDF bằng PyOxigraph và nạp dữ liệu vào Store. Đây là cơ sở để Thành viên 3 và Thành viên 4 thực hiện các thao tác truy vấn dữ liệu bằng SPARQL.

### Tài liệu tham khảo cho Phần 1

[1] W3C, RDF 1.1 Concepts and Abstract Syntax. https://www.w3.org/TR/rdf11-concepts/

[2] Oxigraph, PyOxigraph Documentation. https://oxigraph.org/pyoxigraph/stable/index.html

[3] Oxigraph, RDF Store Documentation. https://pyoxigraph.readthedocs.io/en/stable/store.html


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

### 2.4. Ghi chú bàn giao cho TV1 và các thành viên

* Hàm đã dùng đúng 15 dòng dữ liệu trong `DATA_TV1.md` của nhánh `tv1`; định danh và namespace `http://ueh.edu.vn/qlmh/` được giữ thống nhất để ghép truy vấn.
* `DATA_TV1.md` là bảng tham chiếu. Hàm hiện khai báo dữ liệu trong mã Python, nên khi TV1 thay đổi bảng cần cập nhật tương ứng trong `tv2_nap_du_lieu`.
* Chỉ truyền `NamedNode` cho định danh thực thể; ba tên môn học dùng `Literal`. Vì TV5 vẽ cả Literal nên đồ thị trực quan có 15 đỉnh, trong đó 12 là thực thể và 3 là giá trị tên môn.
* `Store()` mặc định lưu trong bộ nhớ và không tạo tệp cơ sở dữ liệu. Khi truyền kho đã có dữ liệu, tổng số bộ ba có thể lớn hơn 15; hàm không xóa dữ liệu cũ.
* Mã nạp dữ liệu TV2 nằm trong commit `7803bba`. Chi tiết bàn giao, lệnh chạy và danh sách ảnh đính kèm nằm ở [GHI_CHU_BAN_GIAO_TV2.md](GHI_CHU_BAN_GIAO_TV2.md).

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

Hàm giữ nguyên hai truy vấn đã có sẵn trong khung (một `ASK` quan hệ trực tiếp và một `SELECT` chuỗi hai cạnh), sau đó bổ sung thêm hai nhóm truy vấn A và B bên dưới. Hàm chỉ đọc dữ liệu từ `Store` của TV2, không ghi thêm bộ ba nào, và trả về `dict` kết quả có cấu trúc để giao diện của TV5 có thể dùng lại. Hai hàm phụ `tv4_chay_ask` và `tv4_chay_select` đặt ngay trước hàm chính, dùng để chạy truy vấn và gom kết quả.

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

![Hình 4.3. Kết quả chạy các truy vấn ASK](docs/tv4/ket_qua_ask.png)

*Hình 4.3:* Kết quả các truy vấn `ASK` khi chạy chương trình. Ảnh được dựng từ đúng đầu ra của chương trình, [log đầy đủ](docs/tv4/kiem_tra_tv4.txt).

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

![Hình 4.4. Kết quả chạy các truy vấn SELECT](docs/tv4/ket_qua_select.png)

*Hình 4.4:* Kết quả các truy vấn `SELECT` B1 đến B5 khi chạy chương trình.

### 4.4. Minh họa trực quan

Hai hình dưới đây vẽ lại đúng đồ thị 15 đỉnh, 15 cạnh của TV1 (dùng lại hàm dựng đồ thị và bố cục của TV5). Đường đi được lấy từ kết quả `SELECT` trên `Store`, không vẽ tay. Đỉnh bắt đầu có viền xanh lá, đỉnh trung gian viền cam, đỉnh đích viền tím; cạnh đang truy vấn màu đỏ, đánh số theo thứ tự đi; phần còn lại của đồ thị được làm mờ.

![Hình 4.1. Đường đi sv_an → mon_ltdt → khoa_cntt](docs/tv4/hinh_4_1_duong_di_sv_an_den_khoa.png)

*Hình 4.1:* Dò tìm đường đi `sv_an → mon_ltdt → khoa_cntt`. Bước (1): mẫu bộ ba thứ nhất tìm cạnh đi ra từ `sv_an`, được `?trung_gian = mon_ltdt` qua `dang_ky_hoc`. Bước (2): từ `mon_ltdt`, mẫu bộ ba thứ hai tìm cạnh đi tới `?dich`, `FILTER` giữ lại `khoa_cntt` qua `thuoc_khoa`. Hai mẫu dùng chung biến `?trung_gian` nên nối thành một chuỗi.

![Hình 4.2. Đường đi sv_an → mon_ltdt → "Lý thuyết đồ thị"](docs/tv4/hinh_4_2_duong_di_sv_an_den_ten_mon.png)

*Hình 4.2:* Dò tìm đường đi `sv_an → mon_ltdt → "Lý thuyết đồ thị"`. Cạnh thứ hai là `ten_mon`, dẫn tới ô nét đứt là Literal. Ô này là giá trị văn bản gắn với môn học, không phải thực thể có định danh; `isLiteral` giúp phân biệt nó với các đích là thực thể như `khoa_cntt`, `hk1_2026`, `phong_b101`.

Hình 4.1 tương ứng truy vấn B1 và câu `ASK` A2; Hình 4.2 tương ứng truy vấn B2 và câu `ASK` A3.

### 4.5. Nhận xét kết quả

* Chương trình trả lời đúng cả ba loại câu hỏi: có quan hệ trực tiếp không, có đường đi nhiều cạnh không (kể cả tới Literal), và đường đi đó qua những đỉnh nào. Cả ba trường hợp `False` đều cho kết quả đúng như phân tích từ dữ liệu.
* Cách ghép mẫu bộ ba và cách dùng Property Path dấu `/` cho cùng kết luận, cho thấy hai cách viết tương đương với đường đi có số cạnh cố định.
* Trong mô hình quản lý môn học, các đường đi cho biết gián tiếp thông tin không có cạnh trực tiếp: sinh viên thuộc khoa nào (qua môn học), sinh viên học ở phòng nào hay học kỳ nào, và những môn khác cùng khoa với môn đã đăng ký.
* Hạn chế: `SELECT` cần biết trước số cạnh, còn Property Path không trả về đỉnh trung gian. Kết quả kiểm thử thực tế nằm tại `docs/tv4/kiem_tra_tv4.txt`, cả 6 nhóm trường hợp đều đạt trên `pyoxigraph` 0.5.13.

Chạy lại: `python main.py` (xem phần TV4), `python docs/tv4/kiem_tra_tv4.py` (kiểm thử), `python docs/tv4/ve_hinh_tv4.py` (vẽ lại hình).

### 4.6. Ghi chú bàn giao

Ngày hoàn thành: **05/12/2026**. Nhánh Git: **`tv4`**. Chi tiết: [GHI_CHU_BAN_GIAO_TV4.md](GHI_CHU_BAN_GIAO_TV4.md).

Đã hoàn thiện hàm tv4_truy_van_nang_cao(store) trong main.py (giữ nguyên hai truy vấn có sẵn, thêm hai hàm phụ tv4_chay_ask, tv4_chay_select), viết Phần 4 này và mục TV4 trong TOM_TAT_ON_BAI.md.
Hàm chỉ đọc Store và trả về dict kết quả để TV5 dùng lại. Môi trường kiểm thử: pyoxigraph 0.5.13.
TV3 lấy bốn ảnh trong docs/tv4/ để làm Slide; TV5 gộp nhánh tv4 vào kho chung.
Chạy lại: python main.py và python docs/tv4/kiem_tra_tv4.py (phải ra "TẤT CẢ ĐẠT").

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

### 5.2. Phần mở rộng 1: Trực quan hóa đồ thị từ Oxigraph

Hàm `tv5_mo_rong_1_ve_do_thi(store, thu_muc_xuat=".")` thực hiện:

1. Duyệt toàn bộ bộ ba trong `Store` và dựng đồ thị có hướng `nx.DiGraph` của thư viện `networkx` qua hàm `dung_do_thi`. Chủ ngữ là đỉnh bắt đầu, tân ngữ là đỉnh kết thúc, vị ngữ là nhãn của cạnh.
2. Phân loại từng đỉnh vào một nhóm bằng `phan_loai_dinh`: tân ngữ là `Literal` thì thuộc nhóm giá trị, còn lại nhận nhóm theo tiền tố của tên định danh.
3. Bố trí đỉnh bằng `bo_tri_phan_tang`: sinh viên và giảng viên ở cột trái, môn học ở cột giữa, các đỉnh còn lại ở cột phải. Thứ tự trong cột được chọn để ít cạnh cắt nhau (quét qua lại theo vị trí trung bình của đỉnh kề, rồi hoán đổi cặp đỉnh liền nhau nếu giảm được số cắt).
4. Vẽ ảnh tĩnh `do_thi_mon_hoc.png` bằng `matplotlib` và xuất trang tương tác `do_thi_mon_hoc.html` bằng `pyvis` để kéo thả xem trên trình duyệt.

Bảng màu dùng chung cho ảnh PNG, trang HTML và giao diện web (màu nền nhạt, viền đậm cùng tông):

| Nhóm đỉnh | Nhận diện | Số đỉnh |
| :--- | :--- | :--- |
| Sinh viên | tiền tố `sv_` | 3 |
| Giảng viên | tiền tố `gv_` | 2 |
| Môn học | tiền tố `mon_` | 3 |
| Khoa | tiền tố `khoa_` | 1 |
| Học kỳ | tiền tố `hk` | 1 |
| Phòng học | tiền tố `phong_` | 2 |
| Giá trị Literal | kiểu `Literal`, viền nét đứt | 3 |

Kết quả: 15 đỉnh và 15 cạnh, khớp với 15 bộ ba của TV1 (12 thực thể và 3 Literal).

![Hình 5.1. Đồ thị quản lý môn học được vẽ từ dữ liệu trong Oxigraph](docs/tv5/do_thi_mon_hoc.png)

*Hình 5.1:* Đồ thị có hướng do hàm `tv5_mo_rong_1_ve_do_thi` xuất ra. Tên quan hệ ghi trên từng cạnh, chú giải màu ở dưới ảnh.

### 5.3. Phần mở rộng 2: Đo tốc độ nạp và truy vấn

Hàm `tv5_mo_rong_2_do_toc_do(so_bo_ba=5000)` tạo một `Store` riêng chứa các bộ ba giả lập dạng `sv_gia_lap_i` `dang_ky_hoc` `mon_gia_lap_(i mod 50)`, nên dữ liệu thật không bị ảnh hưởng. Thời gian đo bằng `time.perf_counter` và tính theo mili giây:

* **Nạp bằng `add`:** thêm từng bộ ba trong vòng lặp.
* **Nạp bằng `extend`:** nạp cả lô trong một giao dịch, cách TV2 dùng cho bộ dữ liệu mẫu.
* **Truy vấn lần đầu:** chạy `SELECT ?sv WHERE { ?sv qlmh:dang_ky_hoc qlmh:mon_gia_lap_1 }`. Với 5000 bộ ba, kết quả phải là 100 dòng.
* **Truy vấn trung bình:** lặp truy vấn trên 10 lần rồi lấy trung bình, để giảm sai lệch của lần chạy đầu.

Số liệu đo trên máy của TV5 (điền từ log `docs/tv5/kiem_tra_tv5.txt` hoặc từ tab **Hiệu năng** của giao diện):

| Chỉ số với 5000 bộ ba | Kết quả |
| :--- | :--- |
| Nạp bằng `add` | 11.84 ms |
| Nạp bằng `extend` | 12.85 ms |
| Truy vấn SPARQL lần đầu | 0.38 ms |
| Truy vấn SPARQL trung bình 10 lần | 0.09 ms |
| Số kết quả truy vấn | 100 |

Cách đọc kết quả: thời gian phụ thuộc cấu hình máy và tải hệ thống lúc chạy nên cần đo vài lần và ghi giá trị ổn định. Có thể thử thêm 1000, 20000 hoặc 100000 bộ ba để quan sát thời gian tăng theo số bộ ba như thế nào.

### 5.4. Phần mở rộng 3: Đường đi ngắn nhất giữa hai đỉnh

Hàm `tv5_mo_rong_3_duong_di_ngan_nhat(store, dinh_dau, dinh_cuoi, vo_huong)` trích đồ thị từ `Store` rồi gọi `nx.shortest_path`. Thuật toán tìm đường đi ít cạnh nhất (duyệt theo chiều rộng vì các cạnh có trọng số như nhau). Hàm in ra thứ tự đỉnh và từng bước kèm tên quan hệ, đồng thời trả về `dict` để giao diện web dùng lại.

* **Chế độ mặc định (có hướng):** chỉ đi theo chiều của cạnh.
* **Chế độ vô hướng (`vo_huong=True`):** bỏ qua chiều của cạnh; mỗi bước được ghi rõ là đi xuôi hay ngược chiều.
* Nếu không có đường đi hoặc tên đỉnh không tồn tại, hàm thông báo rõ ràng thay vì dừng chương trình.

| Trường hợp thử | Kết quả |
| :--- | :--- |
| `sv_an` đến `Lý thuyết đồ thị`, có hướng | `sv_an => mon_ltdt => Lý thuyết đồ thị`, 2 bước |
| `sv_an` đến `gv_minh`, có hướng | Không có đường đi (`gv_minh` chỉ có cạnh đi ra) |
| `sv_an` đến `gv_minh`, vô hướng | `sv_an => mon_ltdt => gv_minh`, 2 bước, bước 2 đi ngược chiều cạnh `giang_day` |
| `sv_an` đến một đỉnh không tồn tại | Thông báo không tìm thấy đỉnh |

### 5.5. Giao diện web

Để cả nhóm thao tác và trình bày trực quan hơn khi vấn đáp, TV5 xây dựng giao diện web chạy cục bộ bằng `python giao_dien_tv5.py`. Máy chủ chỉ dùng thư viện chuẩn của Python, phần hiển thị là HTML, CSS và JavaScript thuần nên không cần cài thêm thư viện và chạy được khi không có mạng. Dữ liệu và thuật toán lấy trực tiếp từ `main.py`, nên giao diện luôn khớp với kết quả khi chạy chương trình chính.

Các chức năng:

| Khu vực | Chức năng |
| :--- | :--- |
| Đồ thị | Kéo thả đỉnh, phóng to thu nhỏ, hai kiểu bố trí (phân tầng và lực đẩy), tìm đỉnh không dấu, ẩn hiện từng nhóm màu, làm nổi bật đỉnh kề khi rê chuột |
| Khám phá | Chi tiết đỉnh được chọn: nhóm, bậc vào và bậc ra, danh sách cạnh; nút xuất lại ảnh PNG và HTML |
| Đường đi | Chọn hai đỉnh, tô sáng đường đi ngắn nhất trên đồ thị, liệt kê từng bước; tùy chọn bỏ qua chiều cạnh |
| Hiệu năng | Chạy phần mở rộng 2 với số bộ ba tùy chọn, so sánh `add` với `extend`, lưu lịch sử các lần đo |
| SPARQL | Chạy `SELECT`, `ASK`, `CONSTRUCT` trực tiếp trên `Store`, có sẵn các truy vấn mẫu và báo lỗi cú pháp |
| Bộ ba | Bảng toàn bộ bộ ba, có ô lọc |

![Hình 5.2. Giao diện tổng quan](docs/tv5/giao_dien_tong_quan.png)

*Hình 5.2:* Đồ thị bố trí phân tầng, chú giải nhóm màu và dải thống kê ở dưới.

![Hình 5.3. Tìm đường đi ngắn nhất trên giao diện](docs/tv5/giao_dien_duong_di.png)

*Hình 5.3:* Đường đi `sv_an => mon_ltdt => Lý thuyết đồ thị` được tô sáng, các đỉnh còn lại mờ đi.

![Hình 5.4. Chạy truy vấn SPARQL trên giao diện](docs/tv5/giao_dien_sparql.png)

*Hình 5.4:* Truy vấn mẫu liệt kê giảng viên và tên môn họ dạy.

Hướng dẫn cài đặt, cách dùng chi tiết và xử lý sự cố nằm trong [README_GIAO_DIEN.md](README_GIAO_DIEN.md).

### 5.6. Kiểm tra kết quả

Chạy từ thư mục gốc dự án:

```bash
python docs/tv5/kiem_tra_tv5.py | tee docs/tv5/kiem_tra_tv5.txt
```

Script kiểm tra tự động các nội dung sau và in `KẾT QUẢ: Tất cả kiểm tra TV5 đều đạt.` khi đạt toàn bộ:

| Nội dung kiểm tra | Kết quả mong đợi |
| :--- | :--- |
| Đồ thị dựng từ Store | 15 đỉnh, 15 cạnh, số đỉnh từng nhóm đúng theo bảng ở mục 5.2 |
| Bố trí phân tầng | Mọi đỉnh có tọa độ trong đoạn từ 0 đến 1 |
| Xuất ảnh | Tạo được `docs/tv5/do_thi_mon_hoc.png` |
| Đường đi ngắn nhất | Đúng cả ba trường hợp ở mục 5.4 |
| Đo tốc độ | Store có 5000 bộ ba, truy vấn trả về 100 kết quả |
| Máy chủ giao diện | Trang chủ, `style.css` và `app.js` tải được; các API trả đúng dữ liệu |
| SPARQL qua giao diện | `SELECT` trả về `Lý thuyết đồ thị`, `ASK` trả về `True`, câu sai và câu rỗng bị từ chối |
| Giới hạn truy cập | Tệp ngoài danh sách cho phép (ví dụ `main.py`) không tải được qua giao diện |

### 5.7. Ghi chú bàn giao

* Ba hàm `tv5_mo_rong_*` giữ nguyên tên và giá trị mặc định cũ, nên `python main.py` vẫn chạy như trước; các hàm giờ thêm giá trị trả về để giao diện dùng lại.
* Bố trí phân tầng dựa trên tiền tố tên định danh. Đỉnh có tiền tố mới sẽ được xếp vào nhóm "Khác" cho tới khi thêm nhóm vào bảng `NHOM_DINH` trong `main.py`.
* Đồ thị `networkx` dùng tên đỉnh làm khóa nên một thực thể trùng chữ với một Literal sẽ gộp làm một đỉnh. Dữ liệu mẫu hiện tại không gặp trường hợp này.
* Các con số thời gian ở mục 5.3 cần điền từ lần chạy thật trên máy của nhóm.
* Chi tiết bàn giao, lệnh chạy lại và danh sách ảnh đính kèm nằm ở [GHI_CHU_BAN_GIAO_TV5.md](GHI_CHU_BAN_GIAO_TV5.md).
