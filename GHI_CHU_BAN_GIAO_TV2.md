# Ghi chú bàn giao TV2

Ngày hoàn thành: **01/12/2026**. Nhánh Git: **`tv2`**. Commit mã nạp dữ liệu: **`7803bba`**.

## Nội dung đã hoàn thành

* Cài thư viện trong môi trường `.venv`, xác nhận Python 3.14.5, PyOxigraph 0.5.13 và `pip check` không có thư viện lỗi phụ thuộc.
* Hoàn thiện hàm `tv2_nap_du_lieu(store=None)` trong `main.py`, nạp đủ 15 bộ ba trong bảng của TV1 vào đồ thị mặc định bằng `store.extend(...)`.
* Cập nhật Phần 2 của `BAO_CAO_CHUNG.md`, mục TV2 trong `TOM_TAT_ON_BAI.md`, hai ảnh minh chứng và log tương ứng.
* Kiểm tra nạp mới, nạp lại, bảo toàn dữ liệu đã có, truy vấn mẫu TV3/TV4 và chạy toàn bộ chương trình TV2–TV5.

## Cách chạy lại

Trên macOS, mở Terminal trong thư mục `oxigraph-project`:

```bash
git switch tv2
source .venv/bin/activate
python main.py
```

Nếu máy chưa có môi trường, chạy `python3 -m venv .venv` và `python -m pip install -r requirements.txt` sau khi kích hoạt. `.venv` là môi trường cục bộ, không đưa lên Git.

Chạy riêng kiểm tra có trong bộ minh chứng:

```bash
.venv/bin/python - < docs/tv2/kiem_tra_tv2.py
```

## Kết quả bàn giao

| Kiểm tra | Kết quả |
| :--- | :--- |
| Số bộ ba trong kho mẫu | 15 |
| Thực thể / Literal / loại quan hệ | 12 / 3 / 6 |
| Nạp lại vào kho mẫu | Không trùng, vẫn 15 bộ ba |
| Dữ liệu có trước khi nạp | Được giữ nguyên |
| SELECT tên môn của `sv_an` | `Lý thuyết đồ thị` |
| ASK đăng ký học `mon_ltdt` | `True` |
| Vẽ đồ thị của TV5 | 15 đỉnh và 15 cạnh; xuất PNG và HTML |
| Đường đi mẫu của TV5 | `sv_an => mon_ltdt => Lý thuyết đồ thị` (2 bước) |

## Ghi chú cho TV1

1. Hàm sử dụng đúng định danh và đủ 15 dòng trong bảng TV1; không thay đổi tên `mon_csd_lieu`, `hk1_2026`, `phong_b101`, `phong_b102` hay namespace `http://ueh.edu.vn/qlmh/`.
2. Có 12 đỉnh thực thể; khi tính cả ba Literal tên môn, hình vẽ có 15 đỉnh. Hai cách đếm này mô tả hai loại đối tượng khác nhau.
3. `DATA_TV1.md` là tài liệu tham chiếu; chương trình chưa tự đọc bảng Markdown. Nếu bảng thay đổi, cần cập nhật dữ liệu trong `tv2_nap_du_lieu` tương ứng.
4. Hàm nhận và trả lại chính `Store` đầu vào. Gọi không đối số hoặc truyền `None` sẽ tạo kho trong bộ nhớ. Dữ liệu kho đó hết khi kết thúc phiên chạy.
5. Ảnh cài đặt xác nhận thư viện đã có sẵn từ lần cài trước (`Requirement already satisfied`); ảnh và log ghi lại đầu ra kiểm tra thực tế, không phải ảnh chụp giao diện Terminal.

## Tệp gửi kèm

* [Ảnh xác nhận cài đặt](docs/tv2/cai_dat_pyoxigraph.png) và [log cài đặt](docs/tv2/cai_dat_pyoxigraph.txt).
* [Ảnh nạp dữ liệu](docs/tv2/kiem_tra_nap_du_lieu.png) và [log kiểm tra](docs/tv2/kiem_tra_nap_du_lieu.txt).
* [Báo cáo chung — Phần 2](BAO_CAO_CHUNG.md#phần-2-cài-đặt-môi-trường-và-nạp-dữ-liệu-vào-oxigraph-store).
* [Tóm tắt TV2](TOM_TAT_ON_BAI.md).

## Nội dung nhắn TV1

> TV2 đã hoàn thành cài PyOxigraph và hàm nạp dữ liệu trên nhánh `tv2` (commit mã nguồn `7803bba`). Đã nạp đủ 15 bộ ba theo bảng TV1, gồm 12 thực thể và 3 Literal; nạp lại không trùng và giữ nguyên dữ liệu có sẵn. Chương trình TV2–TV5 chạy hoàn tất, SELECT/ASK đúng và xuất được PNG/HTML. Báo cáo Phần 2 đã bổ sung ghi chú bàn giao; gửi kèm ảnh xác nhận cài đặt và ảnh kiểm tra nạp dữ liệu. Lưu ý bảng Markdown là tham chiếu, nếu TV1 đổi bảng thì cần cập nhật dữ liệu trong hàm tương ứng.
