
# Bảng dữ liệu mẫu đồ thị Quản lý môn học của TV1

Tài liệu này trình bày danh sách các đỉnh và bảng các bộ ba dữ liệu RDF cho chủ đề Quản lý môn học tại trường đại học. Dữ liệu được xây dựng nhằm minh họa cách biểu diễn các thực thể và mối quan hệ trong mô hình đồ thị RDF, đồng thời làm dữ liệu đầu vào cho Thành viên 2 nạp vào Store của Oxigraph.

## 1. Quy ước đặt tên đỉnh và cạnh

Để thống nhất dữ liệu giữa các thành viên, sử dụng các quy ước sau:

- Tên định danh của thực thể và quan hệ viết liền không dấu, các từ ngăn cách bằng dấu gạch dưới. Ví dụ: `sv_an`, `mon_ltdt`, `gv_minh`, `khoa_cntt`, `dang_ky_hoc`, `giang_day`.
- Các giá trị văn bản được đặt trong cặp dấu ngoặc kép để phân biệt với định danh của thực thể và được biểu diễn dưới dạng Literal trong RDF.
- Mỗi đỉnh có một mã định danh duy nhất.
- Các cạnh có hướng, đi từ Chủ ngữ (Subject) đến Tân ngữ (Object); Vị ngữ (Predicate) thể hiện tên mối quan hệ.

## 2. Danh sách các đỉnh trong đồ thị mẫu

Mô hình gồm 12 đỉnh chính, được chia thành các nhóm thực thể sau:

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

Các nhóm thực thể gồm: sinh viên, môn học, giảng viên, khoa, học kỳ và phòng học.

## 3. Bảng các bộ ba dữ liệu mẫu

Mỗi bộ ba gồm ba thành phần: Chủ ngữ (Subject), Vị ngữ (Predicate) và Tân ngữ (Object). Tân ngữ có thể là một thực thể khác hoặc một giá trị Literal.

| STT | Chủ ngữ là đỉnh bắt đầu (Subject) | Vị ngữ là cạnh quan hệ (Predicate) | Tân ngữ là đỉnh kết thúc hoặc giá trị (Object) |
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

### Giải thích các mối quan hệ

- `dang_ky_hoc`: Sinh viên đăng ký học một môn học.
- `ten_mon`: Xác định tên của môn học thông qua một giá trị Literal.
- `giang_day`: Giảng viên giảng dạy môn học.
- `thuoc_khoa`: Môn học thuộc một khoa.
- `mo_trong_hoc_ky`: Môn học được mở trong một học kỳ.
- `hoc_tai_phong`: Môn học được tổ chức tại một phòng học.

Tổng cộng có 15 bộ ba dữ liệu RDF (được xuất kèm dưới dạng tệp chuẩn W3C RDF Turtle tại `du_lieu_mon_hoc.ttl`). Các bộ ba có quan hệ với nhau tạo thành một đồ thị có hướng, thể hiện sự liên kết giữa các đối tượng trong hệ thống quản lý môn học.

## 4. Sơ đồ đồ thị có hướng minh họa

Sơ đồ dưới đây mô tả các đỉnh và cạnh trong mô hình quản lý môn học. Các ô Literal biểu diễn giá trị văn bản, không được tính vào 12 đỉnh thực thể chính.

```mermaid
flowchart LR
    subgraph SV["SINH VIÊN"]
        sv_an["sv_an<br/>Nguyễn Văn An"]
        sv_binh["sv_binh<br/>Trần Thị Bình"]
        sv_chi["sv_chi<br/>Lê Minh Chi"]
    end

    subgraph MH["MÔN HỌC"]
        mon_ltdt["mon_ltdt<br/>Lý thuyết đồ thị"]
        mon_csd["mon_csd_lieu<br/>Cơ sở dữ liệu"]
        mon_python["mon_python<br/>Lập trình Python"]
    end

    subgraph GV["GIẢNG VIÊN"]
        gv_minh["gv_minh<br/>Trần Minh"]
        gv_lan["gv_lan<br/>Nguyễn Thị Lan"]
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

## 5. Ghi chú bàn giao cho Thành viên 2

- Tổng số đỉnh thực thể: 12.
- Tổng số bộ ba dữ liệu RDF: 15.
- Mô hình gồm 6 loại quan hệ chính.
- Dữ liệu có cả bộ ba liên kết giữa các thực thể và bộ ba có giá trị Literal.
- Các tên định danh được viết thống nhất, không dấu và sử dụng dấu gạch dưới.
- Khi cài đặt, Thành viên 2 cần chuyển các định danh thực thể và quan hệ thành IRI trong một namespace thống nhất, đồng thời chuyển các giá trị nằm trong dấu ngoặc kép thành Literal.
- Sơ đồ đồ thị và bảng bộ ba sử dụng cùng một hệ thống định danh để thuận tiện cho việc nạp và truy vấn dữ liệu bằng Oxigraph.
