"use strict";

/* Giao diện TV5 - Oxigraph.
   Toàn bộ dữ liệu lấy từ máy chủ giao_dien_tv5.py qua các API JSON, không dùng thư viện ngoài. */

// ---------- Tiện ích chung ----------
const $ = (bo_chon, goc = document) => goc.querySelector(bo_chon);
const $$ = (bo_chon, goc = document) => [...goc.querySelectorAll(bo_chon)];
const NS_SVG = "http://www.w3.org/2000/svg";

/** Tạo phần tử DOM an toàn (không dùng innerHTML) từ tên thẻ, thuộc tính và các phần tử con. */
function h(ten_the, thuoc_tinh = {}, ...con) {
  const ptu = document.createElement(ten_the);
  for (const [khoa, gia_tri] of Object.entries(thuoc_tinh)) {
    if (khoa === "lop") ptu.className = gia_tri;
    else if (khoa === "kieu") ptu.style.cssText = gia_tri;
    else if (khoa.startsWith("on")) ptu.addEventListener(khoa.slice(2), gia_tri);
    else ptu.setAttribute(khoa, gia_tri);
  }
  for (const c of con.flat()) {
    if (c === null || c === undefined || c === false) continue;
    ptu.append(c.nodeType ? c : document.createTextNode(String(c)));
  }
  return ptu;
}

function taoSvg(ten_the, thuoc_tinh = {}) {
  const ptu = document.createElementNS(NS_SVG, ten_the);
  for (const [khoa, gia_tri] of Object.entries(thuoc_tinh)) ptu.setAttribute(khoa, gia_tri);
  return ptu;
}

const chuanHoa = (chuoi) =>
  chuoi.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/đ/g, "d");
const gioiHan = (v, nho, lon) => Math.min(lon, Math.max(nho, v));
const lamTron = (v) => Number(v).toFixed(2);

async function goiApi(duong_dan, tuy_chon) {
  const phan_hoi = await fetch(duong_dan, tuy_chon);
  let du_lieu = {};
  try { du_lieu = await phan_hoi.json(); } catch (_) { /* nội dung không phải JSON */ }
  if (!phan_hoi.ok) throw new Error(du_lieu.loi || `Lỗi máy chủ (${phan_hoi.status})`);
  return du_lieu;
}

// ---------- Trạng thái chung ----------
const KICH_THUOC_THE_GIOI = { rong: 1000, cao: 640 };
const trang_thai = {
  du_lieu: null,
  nut: new Map(),         // id -> {id, nhom, x, y, w, h, g, canh: []}
  canh: [],               // {nguon, dich, quan_he, a, b, nhom_g, duong, nhan}
  mau_nhom: {},
  an_nhom: new Set(),
  chon: null,
  re_chuot: null,
  tim: new Set(),
  duong_di: { hoat_dong: false, dinh: new Set(), canh: new Set() },
  khung: { k: 1, tx: 0, ty: 0 },
  da_chinh_tay: false,
  kieu_bo_tri: "phan-tang",
  hoat_hoa: null,
  lich_su_do: [],
};

const svg = $("#svg");
const goc_svg = $("#goc");
const lop_canh = $("#lop-canh");
const lop_dinh = $("#lop-dinh");

// ---------- Khởi tạo ----------
async function khoiTao() {
  try {
    trang_thai.du_lieu = await goiApi("/api/do-thi");
  } catch (loi) {
    datTrangThai("loi", "Mất kết nối máy chủ");
    $("#chi-tiet-dinh").replaceChildren(h("div", { lop: "thong-bao-loi" }, loi.message));
    return;
  }
  const { du_lieu } = trang_thai;
  datTrangThai("ok", `Đã kết nối · Store có ${du_lieu.thong_ke.so_bo_ba} bộ ba`);
  for (const nhom of du_lieu.nhom) trang_thai.mau_nhom[nhom.ma] = nhom;

  veDoThi();
  veChuGiai();
  veThongKe();
  napDanhSachDinh();
  napBangBoBa();
  napTruyVanMau();
  chuyenBoTri("phan-tang", false);
}

function datTrangThai(loai, noi_dung) {
  $("#trang-thai").className = `trang-thai ${loai}`;
  $("#chu-trang-thai").textContent = noi_dung;
}

// ---------- Vẽ đồ thị ----------
function veDoThi() {
  lop_canh.replaceChildren();
  lop_dinh.replaceChildren();
  trang_thai.nut.clear();
  trang_thai.canh = [];

  for (const dinh of trang_thai.du_lieu.dinh) {
    const nhom = trang_thai.mau_nhom[dinh.nhom];
    const g = taoSvg("g", {
      class: `nut-do-thi${dinh.la_literal ? " literal" : ""}`,
      "data-id": dinh.id,
      style: `--mau:${nhom.mau};--vien-node:${nhom.vien}`,
    });
    const hinh = taoSvg("rect", { rx: 9, ry: 9 });
    const chu = taoSvg("text", { x: 0, y: 0, "text-anchor": "middle", "dominant-baseline": "central" });
    chu.textContent = dinh.id;
    const tieu_de = taoSvg("title");
    tieu_de.textContent = `${nhom.ten}: ${dinh.id}`;
    g.append(hinh, chu, tieu_de);
    lop_dinh.append(g);

    const kich_thuoc = chu.getBBox();
    const w = Math.ceil(kich_thuoc.width) + 28;
    const cao = 32;
    hinh.setAttribute("x", -w / 2);
    hinh.setAttribute("y", -cao / 2);
    hinh.setAttribute("width", w);
    hinh.setAttribute("height", cao);
    trang_thai.nut.set(dinh.id, { id: dinh.id, nhom: dinh.nhom, la_literal: dinh.la_literal,
      x: 0, y: 0, w, h: cao, g, canh: [], goc_x: dinh.x, goc_y: dinh.y });
  }

  for (const c of trang_thai.du_lieu.canh) {
    const a = trang_thai.nut.get(c.nguon);
    const b = trang_thai.nut.get(c.dich);
    const nhom_g = taoSvg("g", { class: "canh-do-thi" });
    const duong = taoSvg("path", { "marker-end": "url(#mui-ten)" });
    const nhan = taoSvg("text");
    nhan.textContent = c.quan_he;
    nhom_g.append(duong, nhan);
    lop_canh.append(nhom_g);
    const canh = { ...c, a, b, nhom_g, duong, nhan, khoa: `${c.nguon}|${c.dich}` };
    trang_thai.canh.push(canh);
    a.canh.push(canh);
    b.canh.push(canh);
  }
}

function diemGiaoVienNut(nut_a, nut_b, khoang_cach) {
  const dx = nut_b.x - nut_a.x;
  const dy = nut_b.y - nut_a.y;
  if (dx === 0 && dy === 0) return { x: nut_a.x, y: nut_a.y };
  const t = Math.min(
    dx === 0 ? Infinity : (nut_a.w / 2 + khoang_cach) / Math.abs(dx),
    dy === 0 ? Infinity : (nut_a.h / 2 + khoang_cach) / Math.abs(dy),
  );
  return { x: nut_a.x + dx * t, y: nut_a.y + dy * t };
}

function capNhatCanh(canh) {
  if (canh.a === canh.b) return;
  const p1 = diemGiaoVienNut(canh.a, canh.b, 1);
  const p2 = diemGiaoVienNut(canh.b, canh.a, 2);
  canh.duong.setAttribute("d", `M${p1.x.toFixed(1)},${p1.y.toFixed(1)} L${p2.x.toFixed(1)},${p2.y.toFixed(1)}`);
  canh.nhan.setAttribute("x", ((p1.x + p2.x) / 2).toFixed(1));
  canh.nhan.setAttribute("y", ((p1.y + p2.y) / 2 + 4).toFixed(1));
}

function capNhatNut(nut) {
  nut.g.setAttribute("transform", `translate(${nut.x.toFixed(1)},${nut.y.toFixed(1)})`);
}

function capNhatTatCaViTri() {
  for (const nut of trang_thai.nut.values()) capNhatNut(nut);
  for (const canh of trang_thai.canh) capNhatCanh(canh);
}

function apDungKhung() {
  const { k, tx, ty } = trang_thai.khung;
  goc_svg.setAttribute("transform", `translate(${tx.toFixed(1)},${ty.toFixed(1)}) scale(${k.toFixed(4)})`);
}

// ---------- Hiển thị: làm mờ, tô sáng ----------
function tinhCanhKe(id) {
  const nut = trang_thai.nut.get(id);
  const dinh_sang = new Set([id]);
  const canh_sang = new Set();
  for (const c of nut.canh) {
    canh_sang.add(c.khoa);
    dinh_sang.add(c.nguon);
    dinh_sang.add(c.dich);
  }
  return { dinh_sang, canh_sang };
}

function capNhatHienThi() {
  const { duong_di, an_nhom, tim } = trang_thai;
  const tam_diem = trang_thai.re_chuot || trang_thai.chon;
  let dinh_sang = null;
  let canh_sang = null;
  if (duong_di.hoat_dong) {
    dinh_sang = duong_di.dinh;
    canh_sang = duong_di.canh;
  } else if (tam_diem) {
    ({ dinh_sang, canh_sang } = tinhCanhKe(tam_diem));
  }
  const dang_tim = tim.size > 0 || ($("#o-tim-dinh").value.trim() !== "");

  for (const nut of trang_thai.nut.values()) {
    const ds = nut.g.classList;
    ds.toggle("an", an_nhom.has(nut.nhom));
    ds.toggle("mo", !!dinh_sang && !dinh_sang.has(nut.id));
    ds.toggle("mo-nhe", !dinh_sang && dang_tim && !tim.has(nut.id));
    ds.toggle("dang-chon", trang_thai.chon === nut.id);
    ds.toggle("tim-thay", dang_tim && tim.has(nut.id));
    ds.toggle("tren-duong-di", duong_di.hoat_dong && duong_di.dinh.has(nut.id));
  }
  for (const canh of trang_thai.canh) {
    const ds = canh.nhom_g.classList;
    const bi_an = an_nhom.has(canh.a.nhom) || an_nhom.has(canh.b.nhom);
    const tren_duong = duong_di.hoat_dong && duong_di.canh.has(canh.khoa);
    const noi_bat = !duong_di.hoat_dong && !!tam_diem && canh_sang && canh_sang.has(canh.khoa);
    ds.toggle("an", bi_an);
    ds.toggle("mo", !!canh_sang && !canh_sang.has(canh.khoa));
    ds.toggle("mo-nhe", !canh_sang && dang_tim);
    ds.toggle("tren-duong-di", tren_duong);
    ds.toggle("noi-bat", noi_bat);
    canh.duong.setAttribute("marker-end",
      tren_duong ? "url(#mui-ten-nhan)" : noi_bat ? "url(#mui-ten-chinh)" : "url(#mui-ten)");
  }
}

// ---------- Khung nhìn: vừa khung, phóng to, kéo ----------
function tinhKhungVuaVan(cac_vi_tri) {
  const rong = svg.clientWidth || 800;
  const cao = svg.clientHeight || 500;
  let nho_x = Infinity, nho_y = Infinity, lon_x = -Infinity, lon_y = -Infinity;
  for (const nut of trang_thai.nut.values()) {
    const v = cac_vi_tri.get(nut.id);
    nho_x = Math.min(nho_x, v.x - nut.w / 2);
    lon_x = Math.max(lon_x, v.x + nut.w / 2);
    nho_y = Math.min(nho_y, v.y - nut.h / 2);
    lon_y = Math.max(lon_y, v.y + nut.h / 2);
  }
  const le_tren = 34, le_duoi = 86, le_ngang = 44;
  const rong_do_thi = Math.max(1, lon_x - nho_x);
  const cao_do_thi = Math.max(1, lon_y - nho_y);
  const k = gioiHan(Math.min((rong - 2 * le_ngang) / rong_do_thi, (cao - le_tren - le_duoi) / cao_do_thi), 0.25, 1.4);
  return {
    k,
    tx: (rong - rong_do_thi * k) / 2 - nho_x * k,
    ty: le_tren + (cao - le_tren - le_duoi - cao_do_thi * k) / 2 - nho_y * k,
  };
}

function viTriHienTai() {
  return new Map([...trang_thai.nut.values()].map((n) => [n.id, { x: n.x, y: n.y }]));
}

function vuaKhung() {
  if (!trang_thai.nut.size) return;
  trang_thai.khung = tinhKhungVuaVan(viTriHienTai());
  trang_thai.da_chinh_tay = false;
  apDungKhung();
}

function phongTo(he_so, tam_x, tam_y) {
  const khung = trang_thai.khung;
  const k_moi = gioiHan(khung.k * he_so, 0.25, 3);
  const ti_le = k_moi / khung.k;
  khung.tx = tam_x - (tam_x - khung.tx) * ti_le;
  khung.ty = tam_y - (tam_y - khung.ty) * ti_le;
  khung.k = k_moi;
  trang_thai.da_chinh_tay = true;
  apDungKhung();
}

svg.addEventListener("wheel", (su_kien) => {
  su_kien.preventDefault();
  const r = svg.getBoundingClientRect();
  phongTo(Math.exp(-su_kien.deltaY * 0.0015), su_kien.clientX - r.left, su_kien.clientY - r.top);
}, { passive: false });

$("#nut-phong-to").addEventListener("click", () => phongTo(1.25, svg.clientWidth / 2, svg.clientHeight / 2));
$("#nut-thu-nho").addEventListener("click", () => phongTo(0.8, svg.clientWidth / 2, svg.clientHeight / 2));
$("#nut-vua-khung").addEventListener("click", vuaKhung);
new ResizeObserver(() => { if (!trang_thai.da_chinh_tay) vuaKhung(); }).observe($("#vung-ve"));

// ---------- Kéo thả đỉnh, kéo nền, bấm chọn ----------
let thao_tac = null;

svg.addEventListener("pointerdown", (su_kien) => {
  if (su_kien.button !== 0) return;
  const g = su_kien.target.closest(".nut-do-thi");
  const nut = g ? trang_thai.nut.get(g.dataset.id) : null;
  thao_tac = {
    nut, x0: su_kien.clientX, y0: su_kien.clientY, da_di_chuyen: false,
    tx0: trang_thai.khung.tx, ty0: trang_thai.khung.ty,
    nut_x0: nut ? nut.x : 0, nut_y0: nut ? nut.y : 0,
  };
  svg.setPointerCapture(su_kien.pointerId);
});

svg.addEventListener("pointermove", (su_kien) => {
  if (!thao_tac) return;
  const dx = su_kien.clientX - thao_tac.x0;
  const dy = su_kien.clientY - thao_tac.y0;
  if (!thao_tac.da_di_chuyen && Math.hypot(dx, dy) < 4) return;
  if (!thao_tac.da_di_chuyen) {
    thao_tac.da_di_chuyen = true;
    svg.classList.add("dang-keo");
    if (!thao_tac.nut) huyHoatHoa();
  }
  if (thao_tac.nut) {
    const k = trang_thai.khung.k;
    thao_tac.nut.x = thao_tac.nut_x0 + dx / k;
    thao_tac.nut.y = thao_tac.nut_y0 + dy / k;
    thao_tac.nut.ghim = true;
    capNhatNut(thao_tac.nut);
    thao_tac.nut.canh.forEach(capNhatCanh);
  } else {
    trang_thai.khung.tx = thao_tac.tx0 + dx;
    trang_thai.khung.ty = thao_tac.ty0 + dy;
    trang_thai.da_chinh_tay = true;
    apDungKhung();
  }
});

function ketThucThaoTac(su_kien) {
  if (!thao_tac) return;
  const { nut, da_di_chuyen } = thao_tac;
  if (nut) nut.ghim = false;
  if (!da_di_chuyen) chonDinh(nut ? nut.id : null);
  svg.classList.remove("dang-keo");
  try { svg.releasePointerCapture(su_kien.pointerId); } catch (_) { /* đã thả */ }
  thao_tac = null;
}
svg.addEventListener("pointerup", ketThucThaoTac);
svg.addEventListener("pointercancel", ketThucThaoTac);

svg.addEventListener("pointerover", (su_kien) => {
  const g = su_kien.target.closest(".nut-do-thi");
  const id = g ? g.dataset.id : null;
  if (id !== trang_thai.re_chuot) { trang_thai.re_chuot = id; capNhatHienThi(); }
});
svg.addEventListener("pointerleave", () => {
  if (trang_thai.re_chuot) { trang_thai.re_chuot = null; capNhatHienThi(); }
});

// ---------- Bố trí: phân tầng và lực đẩy ----------
function huyHoatHoa() {
  if (trang_thai.hoat_hoa) cancelAnimationFrame(trang_thai.hoat_hoa);
  trang_thai.hoat_hoa = null;
}

function viTriPhanTang() {
  const { rong, cao } = KICH_THUOC_THE_GIOI;
  return new Map([...trang_thai.nut.values()].map((n) => [n.id, {
    x: 110 + n.goc_x * (rong - 220),
    y: 50 + n.goc_y * (cao - 100),
  }]));
}

/** Chuyển mượt các đỉnh và khung nhìn tới vị trí đích. */
function diChuyenToi(cac_vi_tri_dich, sau_khi_xong) {
  huyHoatHoa();
  const bat_dau = viTriHienTai();
  const khung_dau = { ...trang_thai.khung };
  const khung_dich = tinhKhungVuaVan(cac_vi_tri_dich);
  const t0 = performance.now();
  const THOI_GIAN = 480;
  const buoc = (bay_gio) => {
    const t = Math.min(1, (bay_gio - t0) / THOI_GIAN);
    const e = 1 - Math.pow(1 - t, 3);
    for (const nut of trang_thai.nut.values()) {
      const a = bat_dau.get(nut.id), b = cac_vi_tri_dich.get(nut.id);
      nut.x = a.x + (b.x - a.x) * e;
      nut.y = a.y + (b.y - a.y) * e;
    }
    trang_thai.khung = {
      k: khung_dau.k + (khung_dich.k - khung_dau.k) * e,
      tx: khung_dau.tx + (khung_dich.tx - khung_dau.tx) * e,
      ty: khung_dau.ty + (khung_dich.ty - khung_dau.ty) * e,
    };
    capNhatTatCaViTri();
    apDungKhung();
    if (t < 1) trang_thai.hoat_hoa = requestAnimationFrame(buoc);
    else { trang_thai.hoat_hoa = null; trang_thai.da_chinh_tay = false; if (sau_khi_xong) sau_khi_xong(); }
  };
  trang_thai.hoat_hoa = requestAnimationFrame(buoc);
}

function chayLucDay() {
  huyHoatHoa();
  const cac_nut = [...trang_thai.nut.values()];
  const { rong, cao } = KICH_THUOC_THE_GIOI;
  // Bắt đầu từ vị trí phân tầng có xáo nhẹ để thuật toán không bị kẹt ở thế đối xứng
  cac_nut.forEach((n, i) => {
    n.vx = 0; n.vy = 0;
    n.x += Math.sin(i * 12.9898) * 40;
    n.y += Math.cos(i * 78.233) * 40;
  });
  let nhiet = 1;
  const DO_DAI_CANH = 165;
  const buoc = () => {
    for (let lan = 0; lan < 2; lan++) {
      for (let i = 0; i < cac_nut.length; i++) {
        for (let j = i + 1; j < cac_nut.length; j++) {
          const a = cac_nut[i], b = cac_nut[j];
          let dx = b.x - a.x, dy = b.y - a.y;
          const d2 = Math.max(dx * dx + dy * dy, 25);
          const d = Math.sqrt(d2);
          const luc = 52000 / d2;
          dx /= d; dy /= d;
          a.vx -= dx * luc; a.vy -= dy * luc;
          b.vx += dx * luc; b.vy += dy * luc;
        }
      }
      for (const c of trang_thai.canh) {
        const dx = c.b.x - c.a.x, dy = c.b.y - c.a.y;
        const d = Math.max(Math.hypot(dx, dy), 1);
        const luc = (d - DO_DAI_CANH) * 0.035;
        c.a.vx += (dx / d) * luc; c.a.vy += (dy / d) * luc;
        c.b.vx -= (dx / d) * luc; c.b.vy -= (dy / d) * luc;
      }
      for (const n of cac_nut) {
        n.vx += (rong / 2 - n.x) * 0.022;
        n.vy += (cao / 2 - n.y) * 0.03;
        if (!n.ghim) {
          n.x += gioiHan(n.vx, -30, 30) * nhiet;
          n.y += gioiHan(n.vy, -30, 30) * nhiet;
        }
        n.vx *= 0.55; n.vy *= 0.55;
      }
      nhiet *= 0.985;
    }
    capNhatTatCaViTri();
    if (nhiet > 0.05) trang_thai.hoat_hoa = requestAnimationFrame(buoc);
    else {
      trang_thai.hoat_hoa = null;
      diChuyenToi(viTriHienTai(), null);
    }
  };
  trang_thai.hoat_hoa = requestAnimationFrame(buoc);
}

function chuyenBoTri(kieu, hoat_hoa = true) {
  trang_thai.kieu_bo_tri = kieu;
  $("#bo-tri-phan-tang").classList.toggle("dang-chon", kieu === "phan-tang");
  $("#bo-tri-luc-day").classList.toggle("dang-chon", kieu === "luc-day");
  if (kieu === "phan-tang") {
    const dich = viTriPhanTang();
    if (hoat_hoa) diChuyenToi(dich, null);
    else {
      for (const nut of trang_thai.nut.values()) Object.assign(nut, dich.get(nut.id));
      capNhatTatCaViTri();
      vuaKhung();
    }
  } else {
    chayLucDay();
  }
  capNhatHienThi();
}
$("#bo-tri-phan-tang").addEventListener("click", () => chuyenBoTri("phan-tang"));
$("#bo-tri-luc-day").addEventListener("click", () => chuyenBoTri("luc-day"));

// ---------- Chú giải, thống kê ----------
function veChuGiai() {
  const vung = $("#chu-giai");
  vung.replaceChildren(...trang_thai.du_lieu.nhom.map((nhom) =>
    h("button", {
      type: "button", title: "Bấm để ẩn hoặc hiện nhóm này",
      onclick: (su_kien) => {
        const ds = trang_thai.an_nhom;
        ds.has(nhom.ma) ? ds.delete(nhom.ma) : ds.add(nhom.ma);
        su_kien.currentTarget.classList.toggle("tat", ds.has(nhom.ma));
        capNhatHienThi();
      },
    }, h("i", { kieu: `background:${nhom.mau};border-color:${nhom.vien}` }), `${nhom.ten} (${nhom.so_luong})`)));
}

function veThongKe() {
  const tk = trang_thai.du_lieu.thong_ke;
  const o = (so, nhan) => h("div", { lop: "o-thong-ke" }, h("b", {}, so), h("span", {}, nhan));
  $("#thong-ke").replaceChildren(
    o(tk.so_bo_ba, "Bộ ba"),
    o(tk.so_dinh, "Đỉnh"),
    o(tk.so_canh, "Cạnh"),
    o(`${tk.so_thuc_the} / ${tk.so_literal}`, "Thực thể / Literal"),
    o(tk.so_loai_quan_he, "Loại quan hệ"),
  );
}

// ---------- Tab ----------
function chuyenTab(ten) {
  $$(".tab button").forEach((n) => n.classList.toggle("dang-chon", n.dataset.tab === ten));
  $$(".tab-pane").forEach((p) => p.classList.toggle("dang-chon", p.id === `tab-${ten}`));
}
$$(".tab button").forEach((n) => n.addEventListener("click", () => chuyenTab(n.dataset.tab)));

// ---------- Chọn đỉnh và chi tiết ----------
function huyHieuNhom(ma_nhom) {
  const nhom = trang_thai.mau_nhom[ma_nhom];
  return h("span", { lop: "huy-hieu", kieu: `--mau:${nhom.mau};--vien-node:${nhom.vien}` }, nhom.ten);
}

function chonDinh(id, chuyen_sang_tab = true) {
  trang_thai.chon = id;
  capNhatHienThi();
  const khung = $("#chi-tiet-dinh");
  if (!id) {
    khung.replaceChildren(h("div", { lop: "trong lon" }, "Chưa chọn đỉnh nào."));
    return;
  }
  if (chuyen_sang_tab) chuyenTab("kham-pha");
  const nut = trang_thai.nut.get(id);
  const lien_ket = (ten) => h("a", { onclick: () => chonDinh(ten, false) }, ten);
  const ra = nut.canh.filter((c) => c.nguon === id);
  const vao = nut.canh.filter((c) => c.dich === id);
  const du_lieu_dinh = trang_thai.du_lieu.dinh.find((d) => d.id === id);

  const danh_sach = (cac_canh, huong_ra) => cac_canh.length
    ? h("ul", { lop: "danh-sach-canh" }, cac_canh.map((c) => h("li", {},
        huong_ra
          ? [h("span", { lop: "quan-he" }, `—[${c.quan_he}]→`), lien_ket(c.dich)]
          : [lien_ket(c.nguon), h("span", { lop: "quan-he" }, `—[${c.quan_he}]→`)])))
    : h("div", { lop: "trong" }, "Không có.");

  khung.replaceChildren(
    h("div", { lop: "the-con", kieu: "margin-top:0" },
      h("div", { kieu: "display:flex;align-items:center;gap:8px;flex-wrap:wrap" },
        h("span", { lop: "ma", kieu: "font-size:15px;font-weight:650" }, id), huyHieuNhom(nut.nhom)),
      h("p", { lop: "ghi-chu-nho" },
        nut.la_literal ? "Giá trị Literal (chuỗi ký tự)" : "Thực thể: " + trang_thai.du_lieu.tien_to + id,
        h("br"), `Bậc ra: ${du_lieu_dinh.bac_ra} · Bậc vào: ${du_lieu_dinh.bac_vao}`)),
    h("div", { lop: "the-con" }, h("h3", {}, `Cạnh đi ra (${ra.length})`), danh_sach(ra, true)),
    h("div", { lop: "the-con" }, h("h3", {}, `Cạnh đi vào (${vao.length})`), danh_sach(vao, false)),
    h("div", { lop: "ghi-chu-nho" },
      h("a", { kieu: "color:var(--chinh);cursor:pointer;font-weight:600", onclick: () => datDinhDuongDi("chon-tu", id) },
        "Đặt làm đỉnh bắt đầu đường đi"), " · ",
      h("a", { kieu: "color:var(--chinh);cursor:pointer;font-weight:600", onclick: () => datDinhDuongDi("chon-den", id) },
        "Đặt làm đỉnh kết thúc")),
  );
}

// ---------- Tìm đỉnh ----------
$("#o-tim-dinh").addEventListener("input", (su_kien) => {
  const tu_khoa = chuanHoa(su_kien.target.value.trim());
  trang_thai.tim = new Set(tu_khoa
    ? [...trang_thai.nut.keys()].filter((id) => chuanHoa(id).includes(tu_khoa))
    : []);
  capNhatHienThi();
});
$("#o-tim-dinh").addEventListener("keydown", (su_kien) => {
  if (su_kien.key === "Enter" && trang_thai.tim.size) chonDinh([...trang_thai.tim][0]);
});

// ---------- Đường đi ngắn nhất ----------
function napDanhSachDinh() {
  for (const id_chon of ["chon-tu", "chon-den"]) {
    const o_chon = $(`#${id_chon}`);
    o_chon.replaceChildren(...trang_thai.du_lieu.nhom.map((nhom) =>
      h("optgroup", { label: nhom.ten },
        trang_thai.du_lieu.dinh.filter((d) => d.nhom === nhom.ma).map((d) => h("option", { value: d.id }, d.id)))));
  }
  const ds = trang_thai.nut;
  $("#chon-tu").value = ds.has("sv_an") ? "sv_an" : [...ds.keys()][0];
  $("#chon-den").value = ds.has("Lý thuyết đồ thị") ? "Lý thuyết đồ thị" : [...ds.keys()].pop();
}

function datDinhDuongDi(id_chon, id_dinh) {
  $(`#${id_chon}`).value = id_dinh;
  chuyenTab("duong-di");
}

async function timDuongDi() {
  const tu = $("#chon-tu").value;
  const den = $("#chon-den").value;
  const vo_huong = $("#vo-huong").checked;
  const khung = $("#ket-qua-duong-di");
  if (tu === den) {
    xoaDuongDi(false);
    khung.replaceChildren(h("div", { lop: "tom-tat khong", kieu: "margin-top:14px" }, "Đỉnh bắt đầu và đỉnh kết thúc đang trùng nhau."));
    return;
  }
  try {
    const kq = await goiApi(`/api/duong-di?tu=${encodeURIComponent(tu)}&den=${encodeURIComponent(den)}&vo_huong=${vo_huong ? 1 : 0}`);
    if (!kq.tim_thay) {
      xoaDuongDi(false);
      khung.replaceChildren(
        h("div", { lop: "tom-tat khong", kieu: "margin-top:14px" }, kq.thong_bao),
        !vo_huong && h("p", { lop: "ghi-chu-nho" }, "Thử đánh dấu \"Bỏ qua chiều của cạnh\" để tìm đường đi khi được phép đi ngược chiều cạnh."));
      return;
    }
    const khoa_canh = new Set(kq.cac_buoc.map((b) => (b.xuoi_chieu ? `${b.tu}|${b.den}` : `${b.den}|${b.tu}`)));
    trang_thai.duong_di = { hoat_dong: true, dinh: new Set(kq.duong_di), canh: khoa_canh };
    capNhatHienThi();
    khung.replaceChildren(
      h("div", { lop: "tom-tat", kieu: "margin-top:14px" }, `Tìm thấy đường đi gồm ${kq.cac_buoc.length} bước`),
      h("ol", { lop: "cac-buoc" }, kq.cac_buoc.map((b) => h("li", {},
        h("span", { lop: "ma" }, b.tu), " ",
        h("span", { lop: "mui-ten" }, b.xuoi_chieu ? `—[${b.quan_he}]→` : `←[${b.quan_he}]—`), " ",
        h("span", { lop: "ma" }, b.den),
        !b.xuoi_chieu && h("div", { lop: "ghi-chu-nho", kieu: "margin-top:2px" }, "Đi ngược chiều cạnh")))),
      h("p", { lop: "ghi-chu-nho" }, "Thứ tự đỉnh: " + kq.duong_di.join(" → ")),
      h("p", { lop: "ghi-chu-nho" }, "Đường đi đang được tô sáng trên đồ thị. Bấm \"Xóa tô sáng\" để trở lại đồ thị đầy đủ."));
  } catch (loi) {
    khung.replaceChildren(h("div", { lop: "thong-bao-loi" }, loi.message));
  }
}

function xoaDuongDi(xoa_ket_qua = true) {
  trang_thai.duong_di = { hoat_dong: false, dinh: new Set(), canh: new Set() };
  if (xoa_ket_qua) $("#ket-qua-duong-di").replaceChildren();
  capNhatHienThi();
}
$("#nut-tim-duong").addEventListener("click", timDuongDi);
$("#nut-xoa-duong").addEventListener("click", () => xoaDuongDi(true));

// ---------- Đo hiệu năng ----------
function datTrangThaiNutDangChay(nut, dang_chay, chu_goc) {
  nut.disabled = dang_chay;
  nut.replaceChildren(...(dang_chay ? [h("span", { lop: "dang-tai" }), "Đang chạy..."] : [chu_goc]));
}

$$("#chip-so-bo-ba button").forEach((n) =>
  n.addEventListener("click", () => { $("#so-bo-ba").value = n.dataset.so; }));

async function chayDoTocDo() {
  const nut = $("#nut-do");
  const khung = $("#ket-qua-do");
  const so_bo_ba = parseInt($("#so-bo-ba").value, 10);
  datTrangThaiNutDangChay(nut, true);
  try {
    const kq = await goiApi(`/api/do-toc-do?so_bo_ba=${encodeURIComponent(so_bo_ba)}`);
    trang_thai.lich_su_do.unshift(kq);
    trang_thai.lich_su_do = trang_thai.lich_su_do.slice(0, 8);
    veKetQuaDo(khung, kq);
  } catch (loi) {
    khung.replaceChildren(h("div", { lop: "thong-bao-loi" }, loi.message));
  } finally {
    datTrangThaiNutDangChay(nut, false, "Chạy đo tốc độ");
  }
}

function veKetQuaDo(khung, kq) {
  const toc_do_nap = kq.so_bo_ba / (kq.thoi_gian_nap_ms / 1000);
  const lon_nhat = Math.max(kq.thoi_gian_nap_ms, kq.thoi_gian_nap_lo_ms, kq.thoi_gian_truy_van_ms, 0.001);
  const thanh = (nhan, gia_tri, lop) => h("div", { lop: "dong" },
    h("span", {}, nhan),
    h("div", { lop: "nen-thanh" }, h("div", { lop: `thanh ${lop}`, kieu: `width:${Math.max(2, (gia_tri / lon_nhat) * 100)}%` })),
    h("em", {}, `${lamTron(gia_tri)} ms`));
  const the_so = (nhan, gia_tri, phu) => h("div", { lop: "the-so" }, h("span", {}, nhan), h("b", {}, gia_tri), phu && h("small", {}, phu));

  khung.replaceChildren(
    h("div", { lop: "cac-the-so" },
      the_so("Nạp bằng add", `${lamTron(kq.thoi_gian_nap_ms)} ms`, `${Math.round(toc_do_nap).toLocaleString("en-US")} bộ ba/giây`),
      the_so("Nạp bằng extend", `${lamTron(kq.thoi_gian_nap_lo_ms)} ms`, "một lô"),
      the_so("Truy vấn lần đầu", `${lamTron(kq.thoi_gian_truy_van_ms)} ms`, `${kq.so_ket_qua} kết quả`),
      the_so(`Truy vấn trung bình`, `${lamTron(kq.thoi_gian_truy_van_tb_ms)} ms`, `${kq.so_lan_lap} lần`)),
    h("div", { lop: "the-con thanh-so-sanh" }, h("h3", {}, `So sánh với ${kq.so_bo_ba.toLocaleString("en-US")} bộ ba`),
      thanh("Nạp bằng add", kq.thoi_gian_nap_ms, ""),
      thanh("Nạp bằng extend", kq.thoi_gian_nap_lo_ms, "phu"),
      thanh("Truy vấn SPARQL", kq.thoi_gian_truy_van_ms, "truy-van")),
    h("div", { lop: "the-con" }, h("h3", {}, "Lịch sử các lần đo"),
      h("div", { lop: "cuon-ngang" }, h("table", {},
        h("thead", {}, h("tr", {}, ["Số bộ ba", "add", "extend", "Truy vấn TB"].map((t) => h("th", {}, t)))),
        h("tbody", {}, trang_thai.lich_su_do.map((m) => h("tr", {},
          h("td", { lop: "so" }, m.so_bo_ba.toLocaleString("en-US")),
          h("td", { lop: "so" }, lamTron(m.thoi_gian_nap_ms)),
          h("td", { lop: "so" }, lamTron(m.thoi_gian_nap_lo_ms)),
          h("td", { lop: "so" }, lamTron(m.thoi_gian_truy_van_tb_ms)))))))),
    h("p", { lop: "ghi-chu-nho" }, "Đơn vị của bảng lịch sử là mili giây. Thời gian phụ thuộc cấu hình máy, nên chạy vài lần và lấy giá trị ổn định khi đưa vào báo cáo."));
}
$("#nut-do").addEventListener("click", chayDoTocDo);

// ---------- SPARQL ----------
function mauTruyVan() {
  const tien_to = `PREFIX qlmh: <${trang_thai.du_lieu.tien_to}>\n`;
  return [
    ["Các môn mà sv_an đăng ký (SELECT)", tien_to + "SELECT ?ten_mon WHERE {\n  qlmh:sv_an qlmh:dang_ky_hoc ?mon .\n  ?mon qlmh:ten_mon ?ten_mon .\n}"],
    ["Đỉnh kế cận đi ra từ mon_ltdt (SELECT)", tien_to + "SELECT ?quan_he ?dinh_ke WHERE {\n  qlmh:mon_ltdt ?quan_he ?dinh_ke .\n}\nORDER BY ?quan_he"],
    ["Môn thuộc khoa_cntt kèm phòng học nếu có (OPTIONAL)", tien_to + "SELECT ?mon ?ten_mon ?gv ?phong WHERE {\n  ?mon qlmh:thuoc_khoa qlmh:khoa_cntt .\n  ?mon qlmh:ten_mon ?ten_mon .\n  ?gv qlmh:giang_day ?mon .\n  OPTIONAL { ?mon qlmh:hoc_tai_phong ?phong . }\n}\nORDER BY ?mon"],
    ["Lọc môn có chữ Python hoặc dữ liệu (FILTER)", tien_to + "SELECT ?mon ?ten_mon ?gv WHERE {\n  ?gv qlmh:giang_day ?mon .\n  ?mon qlmh:ten_mon ?ten_mon .\n  FILTER(CONTAINS(LCASE(STR(?ten_mon)), \"python\") || CONTAINS(LCASE(STR(?ten_mon)), \"dữ liệu\"))\n}\nORDER BY ?mon"],
    ["Bạn học chung môn với sv_an (FILTER)", tien_to + "SELECT ?ban_cung_lop ?mon ?ten_mon WHERE {\n  qlmh:sv_an qlmh:dang_ky_hoc ?mon .\n  ?ban_cung_lop qlmh:dang_ky_hoc ?mon .\n  ?mon qlmh:ten_mon ?ten_mon .\n  FILTER(?ban_cung_lop != qlmh:sv_an)\n}"],
    ["Giảng viên và tên môn dạy (SELECT)", tien_to + "SELECT ?gv ?ten_mon WHERE {\n  ?gv qlmh:giang_day ?mon .\n  ?mon qlmh:ten_mon ?ten_mon .\n}"],
    ["sv_an có đăng ký mon_ltdt không (ASK)", tien_to + "ASK {\n  qlmh:sv_an qlmh:dang_ky_hoc qlmh:mon_ltdt .\n}"],
    ["Đường đi 2 cạnh sv_an tới khoa_cntt (ASK)", tien_to + "ASK {\n  qlmh:sv_an qlmh:dang_ky_hoc ?mon .\n  ?mon qlmh:thuoc_khoa qlmh:khoa_cntt .\n}"],
    ["Đường đi 3 cạnh môn cùng khoa với môn sv_an học (SELECT)", tien_to + "SELECT ?mon ?khoa ?mon_cung_khoa WHERE {\n  qlmh:sv_an qlmh:dang_ky_hoc ?mon .\n  ?mon qlmh:thuoc_khoa ?khoa .\n  ?mon_cung_khoa qlmh:thuoc_khoa ?khoa .\n  FILTER(?mon_cung_khoa != ?mon)\n}"],
    ["Số môn theo khoa (GROUP BY)", tien_to + "SELECT ?khoa (COUNT(?mon) AS ?so_mon) WHERE {\n  ?mon qlmh:thuoc_khoa ?khoa .\n}\nGROUP BY ?khoa"],
    ["50 bộ ba đầu tiên (SELECT)", "SELECT ?s ?p ?o WHERE {\n  ?s ?p ?o .\n}\nLIMIT 50"],
  ];
}

function napTruyVanMau() {
  const cac_mau = mauTruyVan();
  const o_chon = $("#mau-truy-van");
  o_chon.replaceChildren(...cac_mau.map(([ten], i) => h("option", { value: i }, ten)));
  const dat = () => { $("#van-ban-truy-van").value = cac_mau[o_chon.value][1]; };
  o_chon.addEventListener("change", dat);
  dat();
}

function veOPhanTu(p) {
  if (p.loai === "iri") return h("td", { lop: "loai-iri", title: p.day_du || "" }, p.gia_tri);
  if (p.loai === "literal") return h("td", { lop: "loai-literal" }, p.gia_tri);
  return h("td", {}, p.gia_tri);
}

async function chaySparql() {
  const nut = $("#nut-chay-sparql");
  const khung = $("#ket-qua-sparql");
  datTrangThaiNutDangChay(nut, true);
  try {
    const kq = await goiApi("/api/sparql", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ truy_van: $("#van-ban-truy-van").value }),
    });
    if (kq.kieu === "ask") {
      khung.replaceChildren(h("div", { lop: "the-con" }, h("h3", {}, "Kết quả ASK"),
        h("span", { lop: `ask-kq ${kq.gia_tri ? "dung" : "sai"}` }, kq.gia_tri ? "TRUE" : "FALSE"),
        h("p", { lop: "ghi-chu-nho" }, `Thời gian chạy: ${lamTron(kq.thoi_gian_ms)} ms`)));
    } else {
      khung.replaceChildren(h("div", { lop: "the-con" },
        h("h3", {}, `${kq.cac_dong.length} dòng kết quả · ${lamTron(kq.thoi_gian_ms)} ms`),
        kq.cac_dong.length
          ? h("div", { lop: "cuon-ngang" }, h("table", {},
              h("thead", {}, h("tr", {}, kq.cac_bien.map((b) => h("th", { lop: "giu-nguyen" }, "?" + b)))),
              h("tbody", {}, kq.cac_dong.map((dong) => h("tr", {}, dong.map(veOPhanTu))))))
          : h("div", { lop: "trong" }, "Truy vấn không trả về dòng nào."),
        kq.bi_cat && h("p", { lop: "ghi-chu-nho" }, "Kết quả quá dài nên chỉ hiển thị 500 dòng đầu.")));
    }
  } catch (loi) {
    khung.replaceChildren(h("div", { lop: "thong-bao-loi" }, loi.message));
  } finally {
    datTrangThaiNutDangChay(nut, false, "Chạy truy vấn (Ctrl + Enter)");
  }
}
$("#nut-chay-sparql").addEventListener("click", chaySparql);
$("#van-ban-truy-van").addEventListener("keydown", (su_kien) => {
  if ((su_kien.ctrlKey || su_kien.metaKey) && su_kien.key === "Enter") chaySparql();
});

// ---------- Bảng bộ ba ----------
function napBangBoBa() {
  const loc = () => {
    const tu_khoa = chuanHoa($("#loc-bo-ba").value.trim());
    const cac_bo_ba = trang_thai.du_lieu.bo_ba.filter((b) =>
      !tu_khoa || chuanHoa(`${b.chu_ngu} ${b.vi_ngu} ${b.tan_ngu}`).includes(tu_khoa));
    const o_lien_ket = (ten, la_literal) => la_literal
      ? h("td", { lop: "loai-literal" }, ten)
      : h("td", { lop: "loai-iri", kieu: "cursor:pointer", onclick: () => chonDinh(ten) }, ten);
    $("#bang-bo-ba").replaceChildren(...cac_bo_ba.map((b, i) => h("tr", {},
      h("td", { lop: "so" }, i + 1),
      o_lien_ket(b.chu_ngu, false),
      h("td", { lop: "ma" }, b.vi_ngu),
      o_lien_ket(b.tan_ngu, b.tan_ngu_la_literal))));
    $("#dem-bo-ba").textContent = `Hiển thị ${cac_bo_ba.length} trên ${trang_thai.du_lieu.bo_ba.length} bộ ba. Bấm vào tên thực thể để xem trên đồ thị.`;
  };
  $("#loc-bo-ba").addEventListener("input", loc);
  loc();
}

// ---------- Xuất đồ thị ----------
$("#nut-xuat").addEventListener("click", async () => {
  const nut = $("#nut-xuat");
  const khung = $("#ket-qua-xuat");
  datTrangThaiNutDangChay(nut, true);
  try {
    const kq = await goiApi("/api/xuat-do-thi", { method: "POST", headers: { "Content-Type": "application/json" }, body: "{}" });
    const tem = `?t=${Date.now()}`;
    khung.replaceChildren(
      h("div", { kieu: "display:flex;gap:8px;margin-top:10px;flex-wrap:wrap" },
        h("a", { lop: "nut phu nho", href: kq.anh + tem, target: "_blank", rel: "noopener" }, "Xem ảnh PNG"),
        h("a", { lop: "nut phu nho", href: kq.anh + tem, download: "do_thi_mon_hoc.png" }, "Tải PNG"),
        h("a", { lop: "nut phu nho", href: kq.html + tem, target: "_blank", rel: "noopener" }, "Mở HTML tương tác")),
      h("p", { lop: "ghi-chu-nho" }, "File được lưu trong thư mục xuat_do_thi/ của dự án."));
  } catch (loi) {
    khung.replaceChildren(h("div", { lop: "thong-bao-loi" }, loi.message));
  } finally {
    datTrangThaiNutDangChay(nut, false, "Tạo ảnh PNG và HTML tương tác");
  }
});

khoiTao();
