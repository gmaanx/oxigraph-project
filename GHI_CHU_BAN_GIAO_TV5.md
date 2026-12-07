# Ghi chú bàn giao TV5

Ngày hoàn thành: **04/12/2026**. Nhánh Git: **`tv5`**.

## Nội dung đã hoàn thành

* Nâng cấp ba hàm `tv5_mo_rong_*` trong `main.py`, giữ nguyên tên hàm và cách gọi trong `main()` để không gãy luồng của các thành viên khác.
* Thêm các hàm dùng chung `phan_loai_dinh`, `dung_do_thi`, `bo_tri_phan_tang` và bảng nhóm màu `NHOM_DINH` để ảnh PNG, trang HTML và giao diện web cùng một bộ màu và cách bố trí.
* Phối hợp tích hợp máy chủ cục bộ `giao_dien_web.py` với giao diện tương tác của TV3 trong thư mục `giao_dien/` (`index.html`, `style.css`, `app.js`). Không thêm thư viện mới vào `requirements.txt`.
* Viết [README_GIAO_DIEN.md](README_GIAO_DIEN.md) hướng dẫn cài đặt, chạy, sử dụng và xử lý sự cố.
* Cập nhật Phần 5 của `BAO_CAO_CHUNG.md`, mục TV5 trong `TOM_TAT_ON_BAI.md`, sơ đồ thư mục trong `README.md` và `.gitignore`.
* Thêm script kiểm tra `docs/tv5/kiem_tra_tv5.py` và các ảnh minh chứng trong `docs/tv5/`.

## Thay đổi trong ba hàm TV5

| Hàm | Trước | Sau |
| :--- | :--- | :--- |
| `tv5_mo_rong_1_ve_do_thi`, `tv5_suy_dien_construct`, `tv5_xuat_dinh_dang_rdf` | Một màu cho mọi đỉnh, bố trí ngẫu nhiên bằng `spring_layout` | Phân tầng 7 nhóm màu ít cắt cạnh, suy diễn `SPARQL CONSTRUCT` (+7 cạnh ẩn) và tuần tự hóa 5 chuẩn W3C (`Turtle`, `TriG`, `N-Triples`, `N-Quads`, `JSON-LD`) |
| `tv5_mo_rong_2_do_toc_do(so_bo_ba=5000, kiem_tra_rocksdb=True)` | Đo nạp bằng `add` và một lần truy vấn | Đo đủ `add`, `extend`, `bulk_extend` (nhân Rust), `SPARQL` so với quét chỉ mục `POSG` (`quads_for_pattern`) và kiểm chứng lưu đĩa bền vững `RocksDB` (`Store.read_only`) |
| `tv5_mo_rong_3_duong_di_ngan_nhat`, `tv5_nap_du_lieu_mo_rong`, `tv5_thu_tu_hoc_topo`, `tv5_cap_nhat_bo_ba` | Hai đỉnh gán cứng, chỉ chạy BFS không trọng số | Đối sánh `BFS` với `Dijkstra` đọc trọng số `RDF 1.2 / RDF-star`, quản lý 2 `Named Graphs` học kỳ, sắp xếp `Tô-pô` phát hiện chu trình và cập nhật sống `SPARQL Update` |

Giá trị mặc định giữ nguyên hành vi cũ nên `python main.py` vẫn chạy như trước. Cạnh có hai quan hệ khác nhau trên cùng một cặp đỉnh được gộp thành một cạnh có nhãn `quan_he_1 / quan_he_2` thay vì bị ghi đè.

## Cách chạy lại

```bash
git switch tv5
source .venv/bin/activate        # Windows: .\.venv\Scripts\Activate.ps1
python main.py                   # chạy toàn bộ chương trình TV2 đến TV5
python giao_dien_web.py          # mở giao diện web
python docs/tv5/kiem_tra_tv5.py | tee docs/tv5/kiem_tra_tv5.txt
```

## Kết quả bàn giao

| Kiểm tra | Kết quả mong đợi |
| :--- | :--- |
| Đồ thị dựng từ Store | 15 đỉnh và 15 cạnh; 3 sinh viên, 2 giảng viên, 3 môn học, 1 khoa, 1 học kỳ, 2 phòng, 3 Literal |
| Ảnh PNG và HTML | Xuất được `do_thi_mon_hoc.png` và `do_thi_mon_hoc.html` |
| Đường đi mặc định | `sv_an => mon_ltdt => Lý thuyết đồ thị` (2 bước) |
| Đường đi có hướng `sv_an` đến `gv_minh` | Không có đường; chế độ vô hướng cho 2 bước qua `mon_ltdt` |
| Đo 5000 bộ ba | Store có 5000 bộ ba, truy vấn trả về 100 kết quả |
| API giao diện | `/api/do-thi`, `/api/duong-di`, `/api/do-toc-do`, `/api/sparql`, `/api/xuat-do-thi` đều trả đúng; đầu vào sai trả mã 400 |

## Việc cần làm sau khi ghép nhánh

1. **Chạy script kiểm tra trên máy của nhóm** để có log và số đo thật. Các con số thời gian trong Phần 5 báo cáo là chỗ trống cần điền từ log này, vì thời gian phụ thuộc cấu hình máy.
2. **Chụp lại ba ảnh giao diện** `docs/tv5/giao_dien_*.png` trên máy của nhóm nếu thầy cô yêu cầu ảnh chụp thật từ máy mình. Các ảnh hiện có minh họa đúng bố cục và dữ liệu mẫu.
3. Khi TV3 và TV4 hoàn thành, nên cho hàm của họ **trả về dữ liệu (`return`)** ngoài việc in ra màn hình. Hiện tab SPARQL của giao diện đã chạy được truy vấn trực tiếp nên không phụ thuộc, nhưng nếu muốn giao diện hiển thị đúng kết quả hàm của TV3 và TV4 thì cần thay đổi này.

## Ghi chú cho các thành viên khác

1. **TV1:** Giao diện nhận nhóm đỉnh theo tiền tố tên (`sv_`, `gv_`, `mon_`, `khoa_`, `hk`, `phong_`). Đỉnh có tiền tố khác vẫn hiển thị, nhưng nằm ở nhóm "Khác" màu xám. Nếu thêm loại thực thể mới, báo TV5 hoặc thêm một dòng vào `NHOM_DINH` trong `main.py`.
2. **TV2:** Giao diện dùng lại `tv2_nap_du_lieu` nên mỗi lần chạy sẽ nạp lại 15 bộ ba trong bộ nhớ, không tạo dữ liệu trùng.
3. **TV3 và TV4:** Tab **SPARQL** là chỗ thuận tiện để thử nhanh truy vấn trước khi đưa vào hàm của mình. Có thể bỏ khai báo `PREFIX qlmh`.
4. Các đỉnh Literal như `Lý thuyết đồ thị` được vẽ chung với thực thể (nền trắng, viền nét đứt), nên đồ thị có 15 đỉnh dù chỉ có 12 thực thể.
5. Tên đỉnh Literal và thực thể dùng chung một không gian tên trong đồ thị `networkx`. Nếu có một thực thể trùng chữ với một Literal thì hai đỉnh sẽ gộp làm một. Dữ liệu hiện tại không bị trường hợp này.

## Tệp gửi kèm

* [Hướng dẫn giao diện](README_GIAO_DIEN.md).
* [Ảnh đồ thị](docs/tv5/do_thi_mon_hoc.png), [ảnh giao diện tổng quan](docs/tv5/giao_dien_tong_quan.png), [ảnh đường đi ngắn nhất](docs/tv5/giao_dien_duong_di.png) và [ảnh truy vấn SPARQL](docs/tv5/giao_dien_sparql.png).
* [Script kiểm tra](docs/tv5/kiem_tra_tv5.py).
* [Báo cáo chung — Phần 5](BAO_CAO_CHUNG.md#phần-5-quy-trình-làm-việc-nhóm-qua-git-và-3-phần-mở-rộng).
* [Tóm tắt TV5](TOM_TAT_ON_BAI.md).

## Nội dung nhắn nhóm

> TV5 đã hoàn thành trên nhánh `tv5`: nâng cấp ba hàm mở rộng (vẽ đồ thị phân tầng theo màu nhóm, đo tốc độ `add` so với `extend`, đường đi ngắn nhất có chế độ vô hướng) và làm giao diện web chạy bằng `python giao_dien_web.py`, không cần cài thêm thư viện. Giao diện có đồ thị kéo thả, tìm đường đi, đo hiệu năng, chạy SPARQL và bảng bộ ba. Hướng dẫn nằm ở `README_GIAO_DIEN.md`. TV3 và TV4 nên dùng tab SPARQL để thử truy vấn nhanh; nếu có thể, cho hàm của mình `return` kết quả để sau này giao diện hiển thị được. Sau khi ghép nhánh, mọi người chạy `python docs/tv5/kiem_tra_tv5.py` để kiểm tra lại.
