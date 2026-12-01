import contextlib
import io
from pyoxigraph import Literal, NamedNode, Quad
from main import BASE_URI, tv2_nap_du_lieu

store = tv2_nap_du_lieu()
assert len(store) == 15
entities = {node for quad in store for node in (quad.subject, quad.object) if isinstance(node, NamedNode)}
literals = {quad.object for quad in store if isinstance(quad.object, Literal)}
assert len(entities) == 12 and len(literals) == 3
assert len({quad.predicate for quad in store}) == 6
print(f"Thực thể: {len(entities)} | Literal: {len(literals)} | Loại quan hệ: 6")

with contextlib.redirect_stdout(io.StringIO()):
    assert tv2_nap_du_lieu(store) is store
assert len(store) == 15
print("Nạp lại: ĐẠT, vẫn 15 bộ ba và trả về chính Store ban đầu.")

marker = Quad(NamedNode("https://example.com/test"), NamedNode("https://example.com/name"), Literal("Dữ liệu có sẵn"))
store.add(marker)
with contextlib.redirect_stdout(io.StringIO()):
    assert tv2_nap_du_lieu(store) is store
assert marker in store and len(store) == 16
print("Bảo toàn dữ liệu có sẵn: ĐẠT (15 bộ ba mẫu + 1 bộ ba kiểm tra).")

query = 'PREFIX qlmh: <http://ueh.edu.vn/qlmh/> SELECT ?ten WHERE { qlmh:sv_an qlmh:dang_ky_hoc ?mon . ?mon qlmh:ten_mon ?ten . }'
names = [row["ten"].value for row in store.query(query)]
assert names == ["Lý thuyết đồ thị"]
print("SELECT của TV3:", names[0])
result = bool(store.query('PREFIX qlmh: <http://ueh.edu.vn/qlmh/> ASK { qlmh:sv_an qlmh:dang_ky_hoc qlmh:mon_ltdt }'))
assert result
print("ASK của TV4:", result)
print("KẾT QUẢ: Tất cả kiểm tra TV2 đều đạt.")
