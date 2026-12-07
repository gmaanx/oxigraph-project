"use strict";

/* Giao diện Oxigraph — Nền sáng Botanical Alabaster & Hệ chuyển động lỏng.
   Kết nối trọn bộ 15 bộ ba gốc (TV1–TV4) và 3 gói mở rộng chuyên sâu Oxigraph của TV5:
   SPARQL CONSTRUCT, SPARQL Update, Named Graphs, RDF-star + Dijkstra + Tô-pô,
   bulk_extend + quads_for_pattern (POSG) + RocksDB và 5 chuẩn xuất W3C. */

const $ = (bo_chon, goc = document) => goc.querySelector(bo_chon);
const $$ = (bo_chon, goc = document) => [...goc.querySelectorAll(bo_chon)];
const NS_SVG = "http://www.w3.org/2000/svg";

const giamChuyenDong = () =>
  window.matchMedia("(prefers-reduced-motion: reduce)").matches;

/** Tạo phần tử DOM an toàn không dùng innerHTML. */
function h(ten_the, thuoc_tinh = {}, ...con) {
  const ptu = document.createElement(ten_the);
  for (const [khoa, gia_tri] of Object.entries(thuoc_tinh)) {
    if (gia_tri === null || gia_tri === undefined || gia_tri === false) continue;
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

function taoIconXoa() {
  const icon = taoSvg("svg", {
    width: "12",
    height: "12",
    viewBox: "0 0 24 24",
    fill: "none",
    stroke: "currentColor",
    "stroke-width": "2.1",
    "stroke-linecap": "round",
    "aria-hidden": "true",
  });
  icon.append(taoSvg("path", { d: "M6 6l12 12M18 6L6 18" }));
  return icon;
}

const chuanHoa = (chuoi) =>
  chuoi.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/đ/g, "d");
const gioiHan = (v, nho, lon) => Math.min(lon, Math.max(nho, v));
const noiSuy = (a, b, t) => a + (b - a) * t;
const lamTron = (v) => Number(v).toFixed(2);
const lamTronGon = (v) => {
  const so = Number(v);
  return Number.isInteger(so) ? String(so) : so.toFixed(1);
};

// Đường cong tốc độ kiểu MetaKnapsack LiquidSegmented (cạnh dẫn chạy trước cạnh đuôi)
const congDan = (t) => 1 - Math.pow(1 - t, 3.2);
const congDuoi = (t) => (t < 0.5 ? 2.2 * t * t : 1 - Math.pow(-2 * t + 2, 2.4) / 2);

async function goiApi(duong_dan, tuy_chon) {
  const phan_hoi = await fetch(duong_dan, tuy_chon);
  let du_lieu = {};
  try { du_lieu = await phan_hoi.json(); } catch (_) { /* không phải JSON */ }
  if (!phan_hoi.ok) throw new Error(du_lieu.loi || `Lỗi máy chủ (${phan_hoi.status})`);
  return du_lieu;
}

// ---------- Hiệu ứng chữ cuộn từng cụm âm tiếng Việt (Firefly SplitHoverText) ----------
const boTachAm = typeof Intl !== "undefined" && "Segmenter" in Intl
  ? new Intl.Segmenter("vi", { granularity: "grapheme" })
  : null;

function tachCumKyTu(chuoi) {
  if (boTachAm) return Array.from(boTachAm.segment(chuoi), (m) => m.segment);
  return Array.from(chuoi);
}

function taoChuDong(chuoi) {
  const cac_cum = tachCumKyTu(chuoi);
  return [
    h("span", { lop: "visually-hidden" }, chuoi),
    h("span", { lop: "chu-dong", "aria-hidden": "true" },
      cac_cum.map((ky_tu, i) => {
        const hien = ky_tu === " " ? "\u00A0" : ky_tu;
        return h("span", { lop: "o-ky-tu" },
          h("span", { lop: "ray-ky-tu", kieu: `--i:${Math.min(i, 18)}` },
            h("span", { lop: "ky-tu" }, hien),
            h("span", { lop: "ky-tu" }, hien)));
      })),
  ];
}

/** Nâng cấp nút .nut với lớp sóng dâng 2 đỉnh + chữ cuộn từng âm tiếng Việt. */
function nangCapNutDong(nut) {
  if (!nut || nut.dataset.daNangCap === "1") return nut;
  nut.dataset.daNangCap = "1";

  if (!nut.querySelector(".nut-song")) {
    nut.prepend(h("span", { lop: "nut-song", "aria-hidden": "true" }));
  }
  const the_nhan = [...nut.children].find(
    (c) => c.tagName === "SPAN" && !c.classList.contains("nut-song") && !c.classList.contains("dang-tai"),
  );
  if (the_nhan) {
    const chu = nut.dataset.nhan || the_nhan.textContent.trim();
    nut.dataset.nhan = chu;
    the_nhan.replaceWith(...taoChuDong(chu));
  } else if (nut.childNodes.length === 2 && nut.lastChild.nodeType === Node.TEXT_NODE) {
    const chu = nut.lastChild.textContent.trim();
    nut.dataset.nhan = chu;
    nut.lastChild.remove();
    nut.append(...taoChuDong(chu));
  }
  return nut;
}

function taoNutDong(ten_the, thuoc_tinh, nhan, bieu_tuong = null) {
  const nut = h(ten_the, thuoc_tinh, bieu_tuong, h("span", {}, nhan));
  return nangCapNutDong(nut);
}

// ---------- Hiệu ứng Viên Thuốc Trượt Lỏng (MetaKnapsack LiquidSegmented) ----------
const boDemTruot = new WeakMap();

function chayVienTruot(khung, vien, nut_dich, tuc_thi = false) {
  if (!khung || !vien || !nut_dich || nut_dich.offsetWidth === 0) return;
  const cu = boDemTruot.get(vien);
  if (cu?.id) cancelAnimationFrame(cu.id);

  const tong_rong = Math.max(khung.scrollWidth, khung.clientWidth, 1);
  vien.style.setProperty("--rong-tab", `${tong_rong}px`);

  const trai_dich = nut_dich.offsetLeft;
  const phai_dich = tong_rong - (nut_dich.offsetLeft + nut_dich.offsetWidth);

  if (tuc_thi || giamChuyenDong() || !cu) {
    vien.style.setProperty("--l", `${trai_dich.toFixed(1)}px`);
    vien.style.setProperty("--r", `${phai_dich.toFixed(1)}px`);
    boDemTruot.set(vien, { l: trai_dich, r: phai_dich, id: 0 });
    return;
  }

  const l0 = cu.l;
  const r0 = cu.r;
  const sang_phai = trai_dich >= l0;
  const t0 = performance.now();
  const THOI_LUONG = 340;

  const buoc = (bay_gio) => {
    const p = gioiHan((bay_gio - t0) / THOI_LUONG, 0, 1);
    const dan = congDan(p);
    const duoi = congDuoi(p);
    const l = noiSuy(l0, trai_dich, sang_phai ? duoi : dan);
    const r = noiSuy(r0, phai_dich, sang_phai ? dan : duoi);
    vien.style.setProperty("--l", `${l.toFixed(1)}px`);
    vien.style.setProperty("--r", `${r.toFixed(1)}px`);
    if (p < 1) {
      const id = requestAnimationFrame(buoc);
      boDemTruot.set(vien, { l, r, id });
    } else {
      boDemTruot.set(vien, { l: trai_dich, r: phai_dich, id: 0 });
    }
  };
  const id = requestAnimationFrame(buoc);
  boDemTruot.set(vien, { l: l0, r: r0, id });
}

// ---------- Hiệu ứng Đếm Số Mượt (SmoothTween) ----------
function demSoMuot(ptu, dich, dinh_dang = (v) => String(Math.round(v)), thoi_luong = 580) {
  if (!ptu) return;
  if (giamChuyenDong()) {
    ptu.textContent = dinh_dang(dich);
    return;
  }
  const t0 = performance.now();
  const buoc = (bay_gio) => {
    const p = gioiHan((bay_gio - t0) / thoi_luong, 0, 1);
    const e = 1 - Math.pow(1 - p, 3.4);
    ptu.textContent = dinh_dang(dich * e);
    if (p < 1) requestAnimationFrame(buoc);
    else ptu.textContent = dinh_dang(dich);
  };
  requestAnimationFrame(buoc);
}

// ---------- Hiệu ứng Bình Nước Dâng Hữu Cơ (MetaKnapsack AlgoVesselCard) ----------
function taoBinhNuocSong(the_so, muc_dich, mau_rgb) {
  const muc = gioiHan(muc_dich, 0.12, 0.86);
  const svg_binh = taoSvg("svg", {
    class: "binh-nuoc",
    viewBox: "0 0 200 100",
    preserveAspectRatio: "none",
    "aria-hidden": "true",
  });
  const than_nuoc = taoSvg("path", { fill: `rgba(${mau_rgb}, 0.16)` });
  const dinh_song = taoSvg("path", {
    fill: "none",
    stroke: `rgba(${mau_rgb}, 0.42)`,
    "stroke-width": "1.3",
  });
  svg_binh.append(than_nuoc, dinh_song);
  the_so.prepend(svg_binh);

  const pha1 = Math.random() * Math.PI * 2;
  const pha2 = Math.random() * Math.PI * 2;

  const veMatNuoc = (p, thoi_gian, nang_luong) => {
    const y_nen = 102 - p * 100;
    const bien_do = 5.2 * nang_luong;
    const diem = [];
    const SO_DOAN = 16;
    for (let i = 0; i <= SO_DOAN; i++) {
      const x = (200 * i) / SO_DOAN;
      const song =
        0.62 * Math.sin((x / 95) * Math.PI * 2 + thoi_gian * 3.1 + pha1) +
        0.38 * Math.sin((x / 58) * Math.PI * 2 - thoi_gian * 4.4 + pha2);
      diem.push([x, y_nen + bien_do * song]);
    }
    let d_mat = `M${diem[0][0].toFixed(1)},${diem[0][1].toFixed(1)}`;
    for (let i = 0; i < diem.length - 1; i++) {
      const mx = 0.5 * (diem[i][0] + diem[i + 1][0]);
      const my = 0.5 * (diem[i][1] + diem[i + 1][1]);
      d_mat += ` Q${diem[i][0].toFixed(1)},${diem[i][1].toFixed(1)} ${mx.toFixed(1)},${my.toFixed(1)}`;
    }
    const cuoi = diem[diem.length - 1];
    d_mat += ` L${cuoi[0].toFixed(1)},${cuoi[1].toFixed(1)}`;
    dinh_song.setAttribute("d", d_mat);
    than_nuoc.setAttribute("d", `${d_mat} L202,106 L-2,106 Z`);
  };

  if (giamChuyenDong()) {
    veMatNuoc(muc, 0, 0);
    return;
  }

  const t0 = performance.now();
  const THOI_GIAN = 920;
  const nhip = (bay_gio) => {
    if (!the_so.isConnected) return;
    const da_qua = Math.max(0, bay_gio - t0);
    const elapsed = da_qua / 1000;
    const t = gioiHan(da_qua / THOI_GIAN, 0, 1);
    const cao = muc * (1 - Math.pow(1 - t, 2.8));
    const nang_luong = Math.sin(Math.PI * Math.pow(t, 0.7)) * (1 - Math.pow(t, 3.2));
    veMatNuoc(cao, elapsed, Math.max(0, nang_luong));
    if (t < 1) requestAnimationFrame(nhip);
    else veMatNuoc(muc, elapsed, 0);
  };
  requestAnimationFrame(nhip);
}

// ---------- Trạng thái ứng dụng ----------
const KICH_THUOC_THE_GIOI = { rong: 1000, cao: 640 };
const THU_TU_TAB = ["kham-pha", "duong-di", "hieu-nang", "sparql", "bo-ba"];

const trang_thai = {
  du_lieu: null,
  che_do_du_lieu: "goc",
  kem_suy_dien: false,
  thuat_toan_duong_di: "bfs",
  xuat_rdf_hien_tai: null,
  nut: new Map(),
  canh: [],
  mau_nhom: {},
  an_nhom: new Set(),
  chon: null,
  re_chuot: null,
  tim: new Set(),
  duong_di: { hoat_dong: false, dinh: new Set(), canh: new Set(), cac_buoc: [] },
  khung: { k: 1, tx: 0, ty: 0 },
  da_chinh_tay: false,
  kieu_bo_tri: "phan-tang",
  tab_hien_tai: "kham-pha",
  hoat_hoa: null,
  hoat_hoa_hat: null,
  goc_dao: 0,
  lich_su_do: [],
};

const svg = $("#svg");
const goc_svg = $("#goc");
const lop_canh = $("#lop-canh");
const lop_hat = $("#lop-hat");
const lop_dinh = $("#lop-dinh");

// ---------- Khởi tạo & Đồng bộ dữ liệu Store ----------
async function khoiTao() {
  $$(".nut").forEach(nangCapNutDong);

  let du_lieu_dau = null;
  try {
    du_lieu_dau = await goiApi("/api/do-thi");
  } catch (loi) {
    $("#chi-tiet-dinh").replaceChildren(h("div", { lop: "thong-bao-loi" }, loi.message));
    return;
  }

  napTruyVanMau(du_lieu_dau.tien_to);
  dongBoDuLieuMoi(du_lieu_dau, false, true);

  requestAnimationFrame(() => {
    chayVienTruot($("#nhom-du-lieu"), $("#vien-truot-du-lieu"), $("#che-do-goc"), true);
    chayVienTruot($("#nhom-bo-tri"), $("#vien-truot-bo-tri"), $("#bo-tri-phan-tang"), true);
    chayVienTruot($("#thanh-tab"), $("#vien-truot-tab"), $("#nut-tab-kham-pha"), true);
  });
}

function capNhatThanhTrangThai() {
  const tk = trang_thai.du_lieu.thong_ke;
  const nut_sd = $("#bat-suy-dien");
  const dem_sd = $("#dem-suy-dien");
  if (dem_sd) dem_sd.textContent = `+${tk.so_canh_suy_dien}`;
  if (nut_sd) {
    nut_sd.classList.toggle("dang-bat", trang_thai.kem_suy_dien);
    nut_sd.setAttribute("aria-pressed", String(trang_thai.kem_suy_dien));
  }

  const nut_goc = $("#che-do-goc");
  const nut_mr = $("#che-do-mo-rong");
  if (nut_goc && nut_mr) {
    const la_mr = trang_thai.che_do_du_lieu === "mo_rong";
    nut_goc.classList.toggle("dang-chon", !la_mr);
    nut_mr.classList.toggle("dang-chon", la_mr);
    chayVienTruot($("#nhom-du-lieu"), $("#vien-truot-du-lieu"), la_mr ? nut_mr : nut_goc);
  }
}

function dongBoDuLieuMoi(du_lieu, giu_lua_chon = true, lan_dau = false) {
  const tu_cu = $("#chon-tu")?.value;
  const den_cu = $("#chon-den")?.value;
  const dinh_cu = trang_thai.chon;

  trang_thai.du_lieu = du_lieu;
  trang_thai.che_do_du_lieu = du_lieu.che_do_du_lieu || "goc";
  trang_thai.kem_suy_dien = Boolean(du_lieu.kem_suy_dien);
  trang_thai.mau_nhom = {};
  for (const nhom of du_lieu.nhom) trang_thai.mau_nhom[nhom.ma] = nhom;

  capNhatThanhTrangThai();
  xoaDuongDi(true);
  veDoThi();
  veChuGiai();
  veThongKe();
  napDanhSachDinh(giu_lua_chon ? tu_cu : null, giu_lua_chon ? den_cu : null);
  veBangBoBa();
  veTopo();

  const dinh_chon = giu_lua_chon && dinh_cu && trang_thai.nut.has(dinh_cu) ? dinh_cu : null;
  chonDinh(dinh_chon, false);
  chuyenBoTri(lan_dau ? "phan-tang" : trang_thai.kieu_bo_tri, false);
  chayHieuUngVaoDoThi();

  if (trang_thai.xuat_rdf_hien_tai) {
    xuatChuanRdf(trang_thai.xuat_rdf_hien_tai.dinh_dang);
  }
}

async function chuyenCheDoDuLieu(che_do) {
  try {
    const du_lieu = await goiApi("/api/che-do-du-lieu", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ che_do, suy_dien: trang_thai.kem_suy_dien }),
    });
    dongBoDuLieuMoi(du_lieu, false);
  } catch (loi) {
    $("#chi-tiet-dinh").replaceChildren(h("div", { lop: "thong-bao-loi" }, loi.message));
  }
}

$("#che-do-goc")?.addEventListener("click", () => {
  if (trang_thai.che_do_du_lieu !== "goc") chuyenCheDoDuLieu("goc");
});
$("#che-do-mo-rong")?.addEventListener("click", () => {
  if (trang_thai.che_do_du_lieu !== "mo_rong") chuyenCheDoDuLieu("mo_rong");
});

$("#bat-suy-dien")?.addEventListener("click", async () => {
  const muc_moi = !trang_thai.kem_suy_dien;
  try {
    const du_lieu = await goiApi(`/api/do-thi?suy_dien=${muc_moi ? 1 : 0}`);
    dongBoDuLieuMoi(du_lieu, true);
  } catch (loi) {
    $("#chi-tiet-dinh").replaceChildren(h("div", { lop: "thong-bao-loi" }, loi.message));
  }
});

// ---------- Vẽ đồ thị & hiệu ứng xuất hiện ----------
function veDoThi() {
  lop_canh.replaceChildren();
  lop_hat.replaceChildren();
  lop_dinh.replaceChildren();
  trang_thai.nut.clear();
  trang_thai.canh = [];

  for (const dinh of trang_thai.du_lieu.dinh) {
    const nhom = trang_thai.mau_nhom[dinh.nhom] || { mau: "#eef0f3", vien: "#98a2b3", ten: dinh.nhom };
    const tre_ms = Math.round(dinh.x * 190 + dinh.y * 55);
    const g = taoSvg("g", {
      class: `nut-do-thi${dinh.la_literal ? " literal" : ""}`,
      "data-id": dinh.id,
      style: `--mau:${nhom.mau};--vien-node:${nhom.vien};--tre-nut:${tre_ms}ms`,
    });
    const than = taoSvg("g", { class: "than-nut" });
    const hinh = taoSvg("rect", { rx: 10, ry: 10 });
    const chu = taoSvg("text", { x: 0, y: 0, "text-anchor": "middle", "dominant-baseline": "central" });
    chu.textContent = dinh.id;
    than.append(hinh, chu);
    g.append(than);
    lop_dinh.append(g);

    const kich_thuoc = chu.getBBox();
    const w = Math.ceil(kich_thuoc.width) + 30;
    const cao = 34;
    hinh.setAttribute("x", -w / 2);
    hinh.setAttribute("y", -cao / 2);
    hinh.setAttribute("width", w);
    hinh.setAttribute("height", cao);
    trang_thai.nut.set(dinh.id, {
      id: dinh.id, nhom: dinh.nhom, la_literal: dinh.la_literal,
      x: 0, y: 0, w, h: cao, g, canh: [], goc_x: dinh.x, goc_y: dinh.y,
    });
  }

  for (const c of trang_thai.du_lieu.canh) {
    const a = trang_thai.nut.get(c.nguon);
    const b = trang_thai.nut.get(c.dich);
    if (!a || !b) continue;
    const lop_canh_phu = `${c.suy_dien ? " suy-dien" : ""}${c.co_trong_so_star ? " co-star" : ""}`;
    const nhom_g = taoSvg("g", { class: `canh-do-thi${lop_canh_phu}` });
    const duong = taoSvg("path", {
      "marker-end": c.suy_dien ? "url(#mui-ten-suy-dien)" : "url(#mui-ten)",
    });
    const nhan = taoSvg("text");
    nhan.textContent = c.nhan || c.quan_he;
    nhom_g.append(duong, nhan);
    lop_canh.append(nhom_g);
    const canh = { ...c, a, b, nhom_g, duong, nhan, khoa: `${c.nguon}|${c.dich}` };
    trang_thai.canh.push(canh);
    a.canh.push(canh);
    b.canh.push(canh);
  }
}

function chayHieuUngVaoDoThi() {
  if (giamChuyenDong()) return;
  for (const nut of trang_thai.nut.values()) {
    nut.g.classList.add("vao-canh");
    setTimeout(() => nut.g.classList.remove("vao-canh"), 750);
  }
  for (const canh of trang_thai.canh) {
    if (canh.suy_dien) continue;
    const do_dai = Math.max(20, canh.duong.getTotalLength());
    canh.duong.style.strokeDasharray = `${do_dai}`;
    canh.duong.style.strokeDashoffset = `${do_dai}`;
    canh.nhan.style.opacity = "0";
    const hoat = canh.duong.animate(
      [{ strokeDashoffset: do_dai }, { strokeDashoffset: 0 }],
      { duration: 480, delay: 90, easing: "cubic-bezier(0.22, 1, 0.36, 1)", fill: "forwards" },
    );
    hoat.onfinish = () => {
      canh.duong.style.strokeDasharray = "";
      canh.duong.style.strokeDashoffset = "";
      hoat.cancel();
    };
    setTimeout(() => { canh.nhan.style.opacity = ""; }, 240);
  }
}

function phatXungDinh(nut) {
  if (!nut || giamChuyenDong()) return;
  const g_xung = taoSvg("g", { transform: `translate(${nut.x.toFixed(1)},${nut.y.toFixed(1)})` });
  const vong = taoSvg("rect", {
    class: "vong-xung",
    x: -nut.w / 2,
    y: -nut.h / 2,
    width: nut.w,
    height: nut.h,
    rx: 10,
    ry: 10,
  });
  g_xung.append(vong);
  lop_hat.append(g_xung);
  const xoa = () => g_xung.remove();
  if (vong.getAnimations && vong.getAnimations().length === 0) setTimeout(xoa, 580);
  else vong.addEventListener("animationend", xoa, { once: true });
}

function huyHatDuongDi() {
  if (trang_thai.hoat_hoa_hat) cancelAnimationFrame(trang_thai.hoat_hoa_hat);
  trang_thai.hoat_hoa_hat = null;
  $$(".hat-duong-di", lop_hat).forEach((p) => p.remove());
}

/** Chạy hạt dẫn đường lướt dọc theo danh sách các bước đường đi ngắn nhất (bám chuẩn đường cong SVG). */
function chayHatDuongDi(cac_buoc) {
  huyHatDuongDi();
  if (!cac_buoc?.length || giamChuyenDong()) return;

  const cac_doan = cac_buoc
    .map((b) => {
      const a = trang_thai.nut.get(b.tu);
      const d = trang_thai.nut.get(b.den);
      if (!a || !d) return null;
      const khoa = b.xuoi_chieu !== false ? `${b.tu}|${b.den}` : `${b.den}|${b.tu}`;
      const canh_tim = trang_thai.canh.find((c) => c.khoa === khoa);
      if (canh_tim?.duong) {
        return {
          duong: canh_tim.duong,
          tong: Math.max(1, canh_tim.duong.getTotalLength()),
          nguoc: b.xuoi_chieu === false,
        };
      }
      return {
        p1: diemGiaoVienNut(a, d, 2),
        p2: diemGiaoVienNut(d, a, 2),
      };
    })
    .filter(Boolean);
  if (!cac_doan.length) return;

  const hat = taoSvg("circle", { class: "hat-duong-di", r: "5.2" });
  lop_hat.append(hat);

  const THOI_MOI_DOAN = 430;
  const NGHI_GIUA = 70;
  const tong_mot_luot = cac_doan.length * THOI_MOI_DOAN + (cac_doan.length - 1) * NGHI_GIUA;
  const SO_LUOT = 2;
  const t0 = performance.now();

  const nhip = (bay_gio) => {
    if (!trang_thai.duong_di.hoat_dong) {
      huyHatDuongDi();
      return;
    }
    const da_qua = Math.max(0, bay_gio - t0);
    const luot = Math.floor(da_qua / (tong_mot_luot + 220));
    if (luot >= SO_LUOT) {
      hat.remove();
      trang_thai.hoat_hoa_hat = null;
      return;
    }
    const trong_luot = Math.min(tong_mot_luot, da_qua - luot * (tong_mot_luot + 220));
    const buoc_k = Math.min(
      cac_doan.length - 1,
      Math.floor(trong_luot / (THOI_MOI_DOAN + NGHI_GIUA)),
    );
    const cuc_bo = trong_luot - buoc_k * (THOI_MOI_DOAN + NGHI_GIUA);
    const t = gioiHan(cuc_bo / THOI_MOI_DOAN, 0, 1);
    const e = t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
    const doan = cac_doan[buoc_k];
    if (doan.duong) {
      const ti_le = doan.nguoc ? 1 - e : e;
      const diem = doan.duong.getPointAtLength(ti_le * doan.tong);
      hat.setAttribute("cx", diem.x.toFixed(1));
      hat.setAttribute("cy", diem.y.toFixed(1));
    } else {
      hat.setAttribute("cx", noiSuy(doan.p1.x, doan.p2.x, e).toFixed(1));
      hat.setAttribute("cy", noiSuy(doan.p1.y, doan.p2.y, e).toFixed(1));
    }
    trang_thai.hoat_hoa_hat = requestAnimationFrame(nhip);
  };
  trang_thai.hoat_hoa_hat = requestAnimationFrame(nhip);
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
  const dx_tam = canh.b.x - canh.a.x;
  const dy_tam = canh.b.y - canh.a.y;
  // Khi hai đỉnh nằm cùng một cột dọc và nhảy qua đỉnh trung gian ở giữa, uốn cung Bezier để không đè lên hộp đỉnh giữa
  if (Math.abs(dx_tam) < 32 && Math.abs(dy_tam) > 135) {
    const huong_cong = dy_tam > 0 ? -1 : 1;
    const do_cong = huong_cong * Math.min(138, 0.36 * Math.abs(dy_tam));
    const diem_neo = { x: (canh.a.x + canh.b.x) / 2 + do_cong, y: (canh.a.y + canh.b.y) / 2 };
    const p1 = diemGiaoVienNut(canh.a, diem_neo, 1.5);
    const p2 = diemGiaoVienNut(canh.b, diem_neo, 2.5);
    canh.duong.setAttribute(
      "d",
      `M${p1.x.toFixed(1)},${p1.y.toFixed(1)} Q${diem_neo.x.toFixed(1)},${diem_neo.y.toFixed(1)} ${p2.x.toFixed(1)},${p2.y.toFixed(1)}`,
    );
    const mx = 0.25 * p1.x + 0.5 * diem_neo.x + 0.25 * p2.x;
    const my = 0.25 * p1.y + 0.5 * diem_neo.y + 0.25 * p2.y;
    canh.nhan.setAttribute("x", mx.toFixed(1));
    canh.nhan.setAttribute("y", (my + 3.5).toFixed(1));
    return;
  }
  const p1 = diemGiaoVienNut(canh.a, canh.b, 1.5);
  const p2 = diemGiaoVienNut(canh.b, canh.a, 2.5);
  canh.duong.setAttribute("d", `M${p1.x.toFixed(1)},${p1.y.toFixed(1)} L${p2.x.toFixed(1)},${p2.y.toFixed(1)}`);
  canh.nhan.setAttribute("x", ((p1.x + p2.x) / 2).toFixed(1));
  canh.nhan.setAttribute("y", ((p1.y + p2.y) / 2 + 3.5).toFixed(1));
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
  const chi_so = $("#ti-le-zoom");
  if (chi_so) chi_so.textContent = `${Math.round(k * 100)}%`;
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
  } else if (tam_diem && trang_thai.nut.has(tam_diem)) {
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
    const mui_ten_mac_dinh = canh.suy_dien ? "url(#mui-ten-suy-dien)" : "url(#mui-ten)";
    canh.duong.setAttribute(
      "marker-end",
      tren_duong ? "url(#mui-ten-nhan)" : noi_bat ? "url(#mui-ten-chinh)" : mui_ten_mac_dinh,
    );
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
  const le_tren = 34, le_duoi = 74, le_ngang = 40;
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
$("#nut-vua-khung").addEventListener("click", () => {
  if (giamChuyenDong()) vuaKhung();
  else diChuyenToi(viTriHienTai(), null);
});

new ResizeObserver(() => {
  if (!trang_thai.da_chinh_tay) vuaKhung();
  const nut_dl = trang_thai.che_do_du_lieu === "mo_rong" ? $("#che-do-mo-rong") : $("#che-do-goc");
  chayVienTruot($("#nhom-du-lieu"), $("#vien-truot-du-lieu"), nut_dl, true);
  const nut_bo_tri = trang_thai.kieu_bo_tri === "phan-tang" ? $("#bo-tri-phan-tang") : $("#bo-tri-luc-day");
  chayVienTruot($("#nhom-bo-tri"), $("#vien-truot-bo-tri"), nut_bo_tri, true);
  const nut_tab = $(`.tab [data-tab="${trang_thai.tab_hien_tai}"]`);
  chayVienTruot($("#thanh-tab"), $("#vien-truot-tab"), nut_tab, true);
  if (trang_thai.tab_hien_tai === "duong-di") {
    const nut_tt = trang_thai.thuat_toan_duong_di === "dijkstra" ? $("#tt-dijkstra") : $("#tt-bfs");
    chayVienTruot($("#nhom-thuat-toan"), $("#vien-truot-thuat-toan"), nut_tt, true);
  }
}).observe(document.body);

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
  try { svg.setPointerCapture(su_kien.pointerId); } catch (_) { /* con trỏ tổng hợp */ }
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

// ---------- Bố trí: Phân tầng & Lực đẩy ----------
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

function diChuyenToi(cac_vi_tri_dich, sau_khi_xong) {
  huyHoatHoa();
  const bat_dau = viTriHienTai();
  const khung_dau = { ...trang_thai.khung };
  const khung_dich = tinhKhungVuaVan(cac_vi_tri_dich);
  if (giamChuyenDong()) {
    for (const nut of trang_thai.nut.values()) Object.assign(nut, cac_vi_tri_dich.get(nut.id));
    trang_thai.khung = khung_dich;
    trang_thai.da_chinh_tay = false;
    capNhatTatCaViTri();
    apDungKhung();
    if (sau_khi_xong) sau_khi_xong();
    return;
  }
  const t0 = performance.now();
  const THOI_GIAN = 460;
  const buoc = (bay_gio) => {
    const t = gioiHan((bay_gio - t0) / THOI_GIAN, 0, 1);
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
  const nut_pt = $("#bo-tri-phan-tang");
  const nut_ld = $("#bo-tri-luc-day");
  nut_pt.classList.toggle("dang-chon", kieu === "phan-tang");
  nut_ld.classList.toggle("dang-chon", kieu === "luc-day");
  chayVienTruot($("#nhom-bo-tri"), $("#vien-truot-bo-tri"), kieu === "phan-tang" ? nut_pt : nut_ld, !hoat_hoa);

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

// ---------- Chú giải & Thống kê đếm mượt ----------
function veChuGiai() {
  const vung = $("#chu-giai");
  vung.replaceChildren(...trang_thai.du_lieu.nhom.map((nhom) => {
    const dang_tat = trang_thai.an_nhom.has(nhom.ma);
    return h("button", {
      type: "button",
      lop: dang_tat ? "tat" : "",
      "aria-pressed": String(!dang_tat),
      onclick: (su_kien) => {
        const ds = trang_thai.an_nhom;
        ds.has(nhom.ma) ? ds.delete(nhom.ma) : ds.add(nhom.ma);
        const tat_moi = ds.has(nhom.ma);
        su_kien.currentTarget.classList.toggle("tat", tat_moi);
        su_kien.currentTarget.setAttribute("aria-pressed", String(!tat_moi));
        capNhatHienThi();
      },
    }, h("i", { kieu: `background:${nhom.mau};border-color:${nhom.vien}`, "aria-hidden": "true" }), `${nhom.ten} (${nhom.so_luong})`);
  }));
}

function veThongKe() {
  const tk = trang_thai.du_lieu.thong_ke;
  const taoO = (gia_tri, nhan, tuy_chinh = null) => {
    const the_b = h("b", {}, "0");
    if (tuy_chinh) tuy_chinh(the_b);
    else demSoMuot(the_b, gia_tri);
    return h("div", { lop: "o-thong-ke" }, the_b, h("span", {}, nhan));
  };
  $("#thong-ke").replaceChildren(
    taoO(tk.so_bo_ba, "Bộ ba RDF"),
    taoO(tk.so_dinh, "Đỉnh"),
    taoO(tk.so_canh, trang_thai.kem_suy_dien ? "Cạnh (kèm CONSTRUCT)" : "Cạnh có hướng"),
    taoO(0, "Thực thể / Literal", (b) => {
      demSoMuot(b, 1, (ti_le) => `${Math.round(tk.so_thuc_the * ti_le)} / ${Math.round(tk.so_literal * ti_le)}`);
    }),
    taoO(tk.so_loai_quan_he, "Quan hệ"),
  );
}

// ---------- Thanh Tab trượt lỏng + chuyển cảnh theo chiều ----------
function chuyenTab(ten, dat_focus = false) {
  const cu = THU_TU_TAB.indexOf(trang_thai.tab_hien_tai);
  const moi = THU_TU_TAB.indexOf(ten);
  const huong = moi >= cu ? 1 : -1;
  const da_doi = ten !== trang_thai.tab_hien_tai;
  trang_thai.tab_hien_tai = ten;

  const cac_nut = $$('.tab [role="tab"]');
  let nut_dich = null;
  for (const nut of cac_nut) {
    const chon = nut.dataset.tab === ten;
    nut.classList.toggle("dang-chon", chon);
    nut.setAttribute("aria-selected", String(chon));
    nut.tabIndex = chon ? 0 : -1;
    if (chon) {
      nut_dich = nut;
      if (dat_focus) nut.focus();
      nut.scrollIntoView({ block: "nearest", inline: "nearest" });
    }
  }
  chayVienTruot($("#thanh-tab"), $("#vien-truot-tab"), nut_dich, !da_doi);

  for (const pane of $$(".tab-pane")) {
    const chon = pane.id === `tab-${ten}`;
    pane.classList.toggle("dang-chon", chon);
    pane.hidden = !chon;
    if (chon && da_doi && !giamChuyenDong()) {
      const khung_pane = $(".khung-pane", pane);
      if (khung_pane) {
        khung_pane.style.setProperty("--huong-tab", String(huong));
        khung_pane.classList.remove("chuyen-huong");
        void khung_pane.offsetWidth;
        khung_pane.classList.add("chuyen-huong");
      }
    }
  }

  if (ten === "duong-di") {
    requestAnimationFrame(() => {
      const nut_tt = trang_thai.thuat_toan_duong_di === "dijkstra" ? $("#tt-dijkstra") : $("#tt-bfs");
      chayVienTruot($("#nhom-thuat-toan"), $("#vien-truot-thuat-toan"), nut_tt, true);
    });
  }
}

$$('.tab [role="tab"]').forEach((nut, vi_tri, ds) => {
  nut.addEventListener("click", () => chuyenTab(nut.dataset.tab));
  nut.addEventListener("keydown", (su_kien) => {
    let dich = -1;
    if (su_kien.key === "ArrowRight") dich = (vi_tri + 1) % ds.length;
    else if (su_kien.key === "ArrowLeft") dich = (vi_tri - 1 + ds.length) % ds.length;
    else if (su_kien.key === "Home") dich = 0;
    else if (su_kien.key === "End") dich = ds.length - 1;
    if (dich >= 0) {
      su_kien.preventDefault();
      chuyenTab(ds[dich].dataset.tab, true);
    }
  });
});

// ---------- Chọn đỉnh & Chi tiết ----------
function huyHieuNhom(ma_nhom) {
  const nhom = trang_thai.mau_nhom[ma_nhom] || { mau: "#eef0f3", vien: "#98a2b3", ten: ma_nhom };
  return h("span", {
    lop: "huy-hieu",
    kieu: `--mau:${nhom.mau};--vien-node:${nhom.vien}`,
  }, nhom.ten);
}

function nhanPhuCanh(c) {
  const ds = [];
  if (c.suy_dien) ds.push(h("span", { lop: "the-phu-bo-ba suy-dien" }, "CONSTRUCT"));
  if (c.co_trong_so_star) ds.push(h("span", { lop: "the-phu-bo-ba" }, `w=${lamTronGon(c.trong_so)}`));
  if (c.do_thi_con && c.do_thi_con !== "mac_dinh" && c.do_thi_con !== "suy_dien") {
    ds.push(h("span", { lop: "the-phu-bo-ba" }, c.do_thi_con));
  }
  return ds;
}

function chonDinh(id, chuyen_sang_tab = true) {
  trang_thai.chon = id;
  capNhatHienThi();
  const khung = $("#chi-tiet-dinh");

  if (!id || !trang_thai.nut.has(id)) {
    const mau_uu_tien = trang_thai.che_do_du_lieu === "mo_rong"
      ? ["mon_nhap_mon_lt", "mon_do_an_tot_nghiep", "sv_an", "khoa_cntt"]
      : ["sv_an", "mon_ltdt", "gv_minh", "khoa_cntt"];
    const goi_y = mau_uu_tien.filter((m) => trang_thai.nut.has(m));
    khung.replaceChildren(
      h("div", { lop: "trong lon" },
        "Chọn một đỉnh trên đồ thị",
        goi_y.length > 0 && h("div", { lop: "goi-y-chon-nhanh" },
          goi_y.map((ma) => taoNutDong("button", {
            type: "button",
            lop: "nut phu nho",
            onclick: () => chonDinh(ma, false),
          }, ma)))));
    return;
  }

  const nut = trang_thai.nut.get(id);
  phatXungDinh(nut);
  if (chuyen_sang_tab) chuyenTab("kham-pha");

  const lien_ket = (ten) => h("button", { type: "button", lop: "nut-lien-ket", onclick: () => chonDinh(ten, false) }, ten);
  const ra = nut.canh.filter((c) => c.nguon === id);
  const vao = nut.canh.filter((c) => c.dich === id);
  const du_lieu_dinh = trang_thai.du_lieu.dinh.find((d) => d.id === id);

  const danh_sach = (cac_canh, huong_ra) => cac_canh.length
    ? h("ul", { lop: "danh-sach-canh", role: "list" }, cac_canh.map((c) => h("li", {},
        huong_ra
          ? [h("span", { lop: "quan-he" }, `${c.quan_he} →`), lien_ket(c.dich), ...nhanPhuCanh(c)]
          : [lien_ket(c.nguon), h("span", { lop: "quan-he" }, `→ ${c.quan_he}`), ...nhanPhuCanh(c)])))
    : h("div", { lop: "trong" }, "Không có");

  khung.replaceChildren(
    h("div", {},
      h("div", { kieu: "display:flex;align-items:center;gap:8px;flex-wrap:wrap" },
        h("span", { lop: "ma", kieu: "font-size:15px;font-weight:700" }, id),
        huyHieuNhom(nut.nhom)),
      !nut.la_literal && h("p", { lop: "ghi-chu-nho", kieu: "word-break:break-all" },
        `${trang_thai.du_lieu.tien_to}${id}`),
      h("div", { lop: "cum-bac-dinh" },
        h("div", { lop: "o-bac" }, h("span", {}, "Bậc ra"), h("b", {}, du_lieu_dinh.bac_ra)),
        h("div", { lop: "o-bac" }, h("span", {}, "Bậc vào"), h("b", {}, du_lieu_dinh.bac_vao)))),
    h("div", { lop: "the-con" }, h("h3", {}, `Cạnh đi ra (${ra.length})`), danh_sach(ra, true)),
    h("div", { lop: "the-con" }, h("h3", {}, `Cạnh đi vào (${vao.length})`), danh_sach(vao, false)),
    h("div", { lop: "hang", kieu: "margin-top:14px" },
      taoNutDong("button", { type: "button", lop: "nut phu nho", onclick: () => datDinhDuongDi("chon-tu", id) }, "Đặt đỉnh đầu"),
      taoNutDong("button", { type: "button", lop: "nut phu nho", onclick: () => datDinhDuongDi("chon-den", id) }, "Đặt đỉnh cuối")),
  );
}

// ---------- Tìm đỉnh & Phím tắt / ----------
function capNhatHuyHieuTim(co_tu_khoa) {
  const dem = $("#dem-tim-dinh");
  if (!dem) return;
  if (!co_tu_khoa) {
    dem.hidden = true;
    return;
  }
  dem.hidden = false;
  dem.textContent = `${trang_thai.tim.size}`;
}

$("#o-tim-dinh").addEventListener("input", (su_kien) => {
  const tu_khoa = chuanHoa(su_kien.target.value.trim());
  trang_thai.tim = new Set(tu_khoa
    ? [...trang_thai.nut.keys()].filter((id) => chuanHoa(id).includes(tu_khoa))
    : []);
  capNhatHuyHieuTim(Boolean(tu_khoa));
  capNhatHienThi();
});
$("#o-tim-dinh").addEventListener("keydown", (su_kien) => {
  if (su_kien.isComposing) return;
  if (su_kien.key === "Enter" && trang_thai.tim.size) chonDinh([...trang_thai.tim][0]);
  if (su_kien.key === "Escape") {
    su_kien.target.value = "";
    trang_thai.tim.clear();
    capNhatHuyHieuTim(false);
    capNhatHienThi();
    su_kien.target.blur();
  }
});
document.addEventListener("keydown", (su_kien) => {
  if (su_kien.key === "/" && !["INPUT", "TEXTAREA", "SELECT"].includes(document.activeElement?.tagName)) {
    su_kien.preventDefault();
    $("#o-tim-dinh").focus();
  }
});

// ---------- Đường đi ngắn nhất (BFS vs Dijkstra RDF-star) & Lộ trình Tô-pô ----------
function napDanhSachDinh(tu_uu_tien = null, den_uu_tien = null) {
  for (const id_chon of ["chon-tu", "chon-den"]) {
    const o_chon = $(`#${id_chon}`);
    o_chon.replaceChildren(...trang_thai.du_lieu.nhom.map((nhom) =>
      h("optgroup", { label: nhom.ten },
        trang_thai.du_lieu.dinh.filter((d) => d.nhom === nhom.ma).map((d) => h("option", { value: d.id }, d.id)))));
  }
  const ds = trang_thai.nut;
  const mac_dinh_tu = trang_thai.che_do_du_lieu === "mo_rong" && ds.has("mon_nhap_mon_lt")
    ? "mon_nhap_mon_lt"
    : ds.has("sv_an") ? "sv_an" : [...ds.keys()][0];
  const mac_dinh_den = trang_thai.che_do_du_lieu === "mo_rong" && ds.has("mon_do_an_tot_nghiep")
    ? "mon_do_an_tot_nghiep"
    : ds.has("Lý thuyết đồ thị") ? "Lý thuyết đồ thị" : [...ds.keys()].pop();

  $("#chon-tu").value = tu_uu_tien && ds.has(tu_uu_tien) ? tu_uu_tien : mac_dinh_tu;
  $("#chon-den").value = den_uu_tien && ds.has(den_uu_tien) ? den_uu_tien : mac_dinh_den;
}

function datDinhDuongDi(id_chon, id_dinh) {
  $(`#${id_chon}`).value = id_dinh;
  chuyenTab("duong-di");
}

function chonThuatToanDuongDi(tt) {
  trang_thai.thuat_toan_duong_di = tt;
  const nut_bfs = $("#tt-bfs");
  const nut_dij = $("#tt-dijkstra");
  nut_bfs.classList.toggle("dang-chon", tt === "bfs");
  nut_dij.classList.toggle("dang-chon", tt === "dijkstra");
  chayVienTruot($("#nhom-thuat-toan"), $("#vien-truot-thuat-toan"), tt === "dijkstra" ? nut_dij : nut_bfs);
  if ($("#ket-qua-duong-di").childNodes.length) timDuongDi();
}

$("#tt-bfs")?.addEventListener("click", () => chonThuatToanDuongDi("bfs"));
$("#tt-dijkstra")?.addEventListener("click", () => chonThuatToanDuongDi("dijkstra"));

$("#nut-mau-star")?.addEventListener("click", async () => {
  if (!trang_thai.nut.has("mon_nhap_mon_lt") || !trang_thai.nut.has("mon_do_an_tot_nghiep")) {
    await chuyenCheDoDuLieu("mo_rong");
  }
  $("#chon-tu").value = "mon_nhap_mon_lt";
  $("#chon-den").value = "mon_do_an_tot_nghiep";
  $("#vo-huong").checked = false;
  await timDuongDi();
});

const nut_dao_dinh = $("#nut-dao-dinh");
if (nut_dao_dinh) {
  nut_dao_dinh.addEventListener("click", () => {
    trang_thai.goc_dao += 180;
    const icon = $("svg", nut_dao_dinh);
    if (icon && !giamChuyenDong()) icon.style.transform = `rotate(${trang_thai.goc_dao}deg)`;
    const tam = $("#chon-tu").value;
    $("#chon-tu").value = $("#chon-den").value;
    $("#chon-den").value = tam;
    if ($("#ket-qua-duong-di").childNodes.length) timDuongDi();
  });
}

async function timDuongDi() {
  const tu = $("#chon-tu").value;
  const den = $("#chon-den").value;
  const vo_huong = $("#vo-huong").checked;
  const tt = trang_thai.thuat_toan_duong_di;
  const khung = $("#ket-qua-duong-di");
  if (tu === den) {
    xoaDuongDi(false);
    khung.replaceChildren(h("div", { lop: "tom-tat khong" }, "Hai đỉnh đang trùng nhau."));
    return;
  }
  try {
    const url = `/api/duong-di?tu=${encodeURIComponent(tu)}&den=${encodeURIComponent(den)}&vo_huong=${vo_huong ? 1 : 0}&thuat_toan=${encodeURIComponent(tt)}`;
    const kq = await goiApi(url);
    if (!kq.tim_thay) {
      xoaDuongDi(false);
      khung.replaceChildren(
        h("div", { lop: "tom-tat khong" },
          h("span", {}, kq.thong_bao),
          !vo_huong && taoNutDong("button", {
            type: "button",
            lop: "nut phu nho",
            onclick: () => {
              $("#vo-huong").checked = true;
              timDuongDi();
            },
          }, "Thử vô hướng")));
      return;
    }
    const khoa_canh = new Set(kq.cac_buoc.map((b) => (b.xuoi_chieu ? `${b.tu}|${b.den}` : `${b.den}|${b.tu}`)));
    trang_thai.duong_di = {
      hoat_dong: true,
      dinh: new Set(kq.duong_di),
      canh: khoa_canh,
      cac_buoc: kq.cac_buoc,
    };
    capNhatHienThi();
    chayHatDuongDi(kq.cac_buoc);

    const ten_tt = kq.thuat_toan === "dijkstra" ? "Dijkstra" : "BFS";
    const hien_w = kq.co_trong_so_star || kq.thuat_toan === "dijkstra";
    const chuoi_tom_tat = hien_w
      ? `${ten_tt} · ${kq.cac_buoc.length} bước · Trọng số ${lamTronGon(kq.tong_trong_so)}`
      : `${ten_tt} · ${kq.cac_buoc.length} bước · ${kq.duong_di.join(" → ")}`;

    khung.replaceChildren(
      h("div", { lop: "tom-tat" }, h("span", {}, chuoi_tom_tat)),
      h("ol", { lop: "cac-buoc" }, kq.cac_buoc.map((b, idx) => {
        const nhan_qh = hien_w ? `${b.quan_he} · w=${lamTronGon(b.trong_so)}` : b.quan_he;
        return h("li", {
          kieu: `--buoc-i:${idx}`,
          onclick: () => chayHatDuongDi([b]),
        },
          h("span", { lop: "ma" }, b.tu), " ",
          h("span", { lop: "mui-ten" }, b.xuoi_chieu ? `—[${nhan_qh}]→` : `←[${nhan_qh}]—`), " ",
          h("span", { lop: "ma" }, b.den));
      })));
  } catch (loi) {
    khung.replaceChildren(h("div", { lop: "thong-bao-loi" }, loi.message));
  }
}

function veTopo() {
  const vung = $("#khung-topo");
  if (!vung) return;
  const topo = trang_thai.du_lieu?.topo;
  if (!topo || !topo.co_tien_quyet) {
    vung.replaceChildren();
    return;
  }
  if (!topo.hop_le_dag) {
    vung.replaceChildren(
      h("div", { lop: "the-con" },
        h("h3", {}, "Kiểm tra chu trình tiên quyết"),
        h("div", { lop: "tom-tat khong" }, `Phát hiện chu trình: ${topo.chu_trinh.join(" → ")}`)),
    );
    return;
  }
  vung.replaceChildren(
    h("div", { lop: "the-con" },
      h("h3", {}, `Lộ trình học Tô-pô (${topo.so_mon} môn tiên quyết)`),
      h("div", { lop: "danh-sach-topo" },
        topo.cac_chang.map((ds_mon, idx) =>
          h("div", { lop: "chang-topo" },
            h("span", { lop: "nhan-chang" }, `Chặng ${idx + 1}`),
            ds_mon.map((mon) =>
              h("button", {
                type: "button",
                lop: "nut-lien-ket ma",
                onclick: () => chonDinh(mon, false),
              }, mon)))))),
  );
}

function xoaDuongDi(xoa_ket_qua = true) {
  huyHatDuongDi();
  trang_thai.duong_di = { hoat_dong: false, dinh: new Set(), canh: new Set(), cac_buoc: [] };
  if (xoa_ket_qua) $("#ket-qua-duong-di").replaceChildren();
  capNhatHienThi();
}
$("#nut-tim-duong").addEventListener("click", timDuongDi);
$("#nut-xoa-duong").addEventListener("click", () => xoaDuongDi(true));

// ---------- Đo hiệu năng (bulk_extend + POSG Index + RocksDB) ----------
function datTrangThaiNutDangChay(nut, dang_chay) {
  if (!nut._noi_dung_goc) {
    nut._noi_dung_goc = [...nut.childNodes].map((n) => n.cloneNode(true));
  }
  nut.disabled = dang_chay;
  if (dang_chay) {
    nut.replaceChildren(
      h("span", { lop: "nut-song", "aria-hidden": "true" }),
      h("span", { lop: "dang-tai", "aria-hidden": "true" }),
      h("span", {}, "Đang xử lý..."),
    );
  } else if (nut._noi_dung_goc) {
    nut.replaceChildren(...nut._noi_dung_goc.map((n) => n.cloneNode(true)));
  }
}

$$("#chip-so-bo-ba button").forEach((n) =>
  n.addEventListener("click", () => {
    $("#so-bo-ba").value = n.dataset.so;
    $$("#chip-so-bo-ba button").forEach((b) => b.classList.toggle("dang-chon", b === n));
  }));

async function chayDoTocDo() {
  const nut = $("#nut-do");
  const khung = $("#ket-qua-do");
  const so_bo_ba = Number($("#so-bo-ba").value);
  datTrangThaiNutDangChay(nut, true);
  try {
    const kq = await goiApi(`/api/do-toc-do?so_bo_ba=${encodeURIComponent(so_bo_ba)}`);
    trang_thai.lich_su_do.unshift(kq);
    if (trang_thai.lich_su_do.length > 6) trang_thai.lich_su_do.pop();
    veKetQuaDo(khung, kq);
  } catch (loi) {
    khung.replaceChildren(h("div", { lop: "thong-bao-loi" }, loi.message));
  } finally {
    datTrangThaiNutDangChay(nut, false);
  }
}

function veKetQuaDo(khung, kq) {
  const tg_bulk = kq.thoi_gian_bulk_extend_ms ?? kq.thoi_gian_nap_lo_ms;
  const tg_posg = kq.thoi_gian_pattern_tb_ms ?? kq.thoi_gian_truy_van_tb_ms;
  const toc_do_extend = kq.so_bo_ba / Math.max(kq.thoi_gian_nap_lo_ms / 1000, 0.00001);
  const toc_do_bulk = kq.so_bo_ba / Math.max(tg_bulk / 1000, 0.00001);
  const lon_nhat = Math.max(
    kq.thoi_gian_nap_ms,
    kq.thoi_gian_nap_lo_ms,
    tg_bulk,
    kq.thoi_gian_truy_van_tb_ms,
    tg_posg,
    0.001,
  );

  const taoTheBinh = (nhan, gia_tri_ms, phu, muc_nuoc, mau_rgb) => {
    const the_b = h("b", {}, "0.00 ms");
    const the = h("div", { lop: "the-so" }, h("span", {}, nhan), the_b, phu && h("small", {}, phu));
    taoBinhNuocSong(the, muc_nuoc, mau_rgb);
    demSoMuot(the_b, gia_tri_ms, (v) => `${lamTron(v)} ms`);
    return the;
  };

  const thanh = (nhan, gia_tri, lop, tre_ms) => h("div", { lop: "dong" },
    h("span", {}, nhan),
    h("div", { lop: "nen-thanh" },
      h("div", {
        lop: `thanh ${lop}`,
        kieu: `width:${Math.max(3.5, (gia_tri / lon_nhat) * 100)}%;--tre-thanh:${tre_ms}ms`,
      })),
    h("em", {}, `${lamTron(gia_tri)} ms`));

  const nap_max = Math.max(kq.thoi_gian_nap_lo_ms, tg_bulk, 0.01);
  const rdb = kq.rocksdb;

  khung.replaceChildren(
    h("div", { lop: "cac-the-so" },
      taoTheBinh(
        "Nạp extend",
        kq.thoi_gian_nap_lo_ms,
        `${Math.round(toc_do_extend).toLocaleString("en-US")} bộ ba/s`,
        0.26 + 0.5 * (kq.thoi_gian_nap_lo_ms / nap_max),
        "31, 138, 101",
      ),
      taoTheBinh(
        "bulk_extend",
        tg_bulk,
        `${Math.round(toc_do_bulk).toLocaleString("en-US")} bộ ba/s`,
        0.26 + 0.5 * (tg_bulk / nap_max),
        "114, 196, 27",
      ),
      taoTheBinh(
        "SPARQL TB",
        kq.thoi_gian_truy_van_tb_ms,
        `${kq.so_ket_qua} kết quả`,
        0.34,
        "198, 131, 30",
      ),
      taoTheBinh(
        "Chỉ mục POSG",
        tg_posg,
        "quads_for_pattern",
        0.22,
        "34, 166, 133",
      )),
    rdb?.ho_tro && h("div", { lop: "the-con" },
      h("h3", {}, "Lưu trữ bền vững RocksDB trên đĩa"),
      h("div", { lop: "rocksdb-tom-tat" },
        h("span", {}, "Ghi & flush: ", h("b", {}, `${lamTron(rdb.ghi_dia_ms)} ms`)),
        h("span", {}, "Mở read_only: ", h("b", {}, `${lamTron(rdb.mo_lai_ms)} ms`)),
        h("span", {}, `${rdb.so_tep_sst} tệp .sst (${rdb.dung_luong_kb} KB)`),
        h("b", {}, rdb.bao_toan_100 ? "Bảo toàn 100%" : "Lệch dữ liệu"))),
    h("div", { lop: "the-con thanh-so-sanh" },
      h("h3", {}, `${kq.so_bo_ba.toLocaleString("en-US")} bộ ba`),
      thanh("Nạp add", kq.thoi_gian_nap_ms, "", 0),
      thanh("Nạp extend", kq.thoi_gian_nap_lo_ms, "phu", 55),
      thanh("bulk_extend", tg_bulk, "bulk", 110),
      thanh("SPARQL TB", kq.thoi_gian_truy_van_tb_ms, "truy-van", 165),
      thanh("Chỉ mục POSG", tg_posg, "chi-muc", 220)),
    h("div", { lop: "the-con" }, h("h3", {}, "Lịch sử đo"),
      h("div", { lop: "cuon-ngang" }, h("table", {},
        h("thead", {}, h("tr", {}, [
          ["Bộ ba", "so"],
          ["extend", "so giu-nguyen"],
          ["bulk", "so giu-nguyen"],
          ["SPARQL", "so"],
          ["POSG", "so"],
        ].map(([t, lop]) => h("th", { scope: "col", lop }, t)))),
        h("tbody", {}, trang_thai.lich_su_do.map((m) => h("tr", {},
          h("td", { lop: "so" }, m.so_bo_ba.toLocaleString("en-US")),
          h("td", { lop: "so" }, lamTron(m.thoi_gian_nap_lo_ms)),
          h("td", { lop: "so" }, lamTron(m.thoi_gian_bulk_extend_ms ?? m.thoi_gian_nap_lo_ms)),
          h("td", { lop: "so" }, lamTron(m.thoi_gian_truy_van_tb_ms)),
          h("td", { lop: "so" }, lamTron(m.thoi_gian_pattern_tb_ms ?? m.thoi_gian_truy_van_tb_ms)))))))),
  );
}
$("#nut-do").addEventListener("click", chayDoTocDo);

// ---------- SPARQL (SELECT, ASK, CONSTRUCT, RDF-star, Named Graph) ----------
function mauTruyVan(base_uri) {
  const tien_to = `PREFIX qlmh: <${base_uri}>\n`;
  return [
    ["Các môn sv_an đăng ký (SELECT)", tien_to + "SELECT ?ten_mon WHERE {\n  qlmh:sv_an qlmh:dang_ky_hoc ?mon .\n  ?mon qlmh:ten_mon ?ten_mon .\n}"],
    ["Suy diễn quan hệ ẩn từ đồ thị (CONSTRUCT)", tien_to + "CONSTRUCT {\n  ?sv1 qlmh:hoc_cung_lop ?sv2 .\n  ?gv qlmh:day_sinh_vien ?sv .\n  ?sv qlmh:hoc_tai_khoa ?khoa .\n}\nWHERE {\n  {\n    ?sv1 qlmh:dang_ky_hoc ?m .\n    ?sv2 qlmh:dang_ky_hoc ?m .\n    FILTER(STR(?sv1) < STR(?sv2))\n  } UNION {\n    ?gv qlmh:giang_day ?m .\n    ?sv qlmh:dang_ky_hoc ?m .\n  } UNION {\n    ?sv qlmh:dang_ky_hoc ?m .\n    ?m qlmh:thuoc_khoa ?khoa .\n  }\n}"],
    ["Trọng số cạnh tiên quyết (RDF-star <<s p o>>)", tien_to + "SELECT ?mon_truoc ?mon_sau ?trong_so WHERE {\n  <<?mon_truoc qlmh:tien_quyet ?mon_sau>> qlmh:trong_so ?trong_so .\n}\nORDER BY ?trong_so"],
    ["Dữ liệu tách theo học kỳ (Named Graph GRAPH)", tien_to + "SELECT ?hoc_ky ?chu_ngu ?vi_ngu ?tan_ngu WHERE {\n  GRAPH ?hoc_ky {\n    ?chu_ngu ?vi_ngu ?tan_ngu .\n  }\n}\nORDER BY ?hoc_ky ?chu_ngu"],
    ["Đỉnh kề đi ra từ mon_ltdt (SELECT)", tien_to + "SELECT ?quan_he ?dinh_ke WHERE {\n  qlmh:mon_ltdt ?quan_he ?dinh_ke .\n}\nORDER BY ?quan_he"],
    ["Môn thuộc khoa_cntt kèm phòng học (OPTIONAL)", tien_to + "SELECT ?mon ?ten_mon ?gv ?phong WHERE {\n  ?mon qlmh:thuoc_khoa qlmh:khoa_cntt .\n  ?mon qlmh:ten_mon ?ten_mon .\n  ?gv qlmh:giang_day ?mon .\n  OPTIONAL { ?mon qlmh:hoc_tai_phong ?phong . }\n}\nORDER BY ?mon"],
    ["Lọc môn Python hoặc dữ liệu (FILTER)", tien_to + "SELECT ?mon ?ten_mon ?gv WHERE {\n  ?gv qlmh:giang_day ?mon .\n  ?mon qlmh:ten_mon ?ten_mon .\n  FILTER(CONTAINS(LCASE(STR(?ten_mon)), \"python\") || CONTAINS(LCASE(STR(?ten_mon)), \"dữ liệu\"))\n}\nORDER BY ?mon"],
    ["Bạn học chung môn với sv_an (FILTER)", tien_to + "SELECT ?ban_cung_lop ?mon ?ten_mon WHERE {\n  qlmh:sv_an qlmh:dang_ky_hoc ?mon .\n  ?ban_cung_lop qlmh:dang_ky_hoc ?mon .\n  ?mon qlmh:ten_mon ?ten_mon .\n  FILTER(?ban_cung_lop != qlmh:sv_an)\n}"],
    ["sv_an có đăng ký mon_ltdt không (ASK)", tien_to + "ASK {\n  qlmh:sv_an qlmh:dang_ky_hoc qlmh:mon_ltdt .\n}"],
    ["Đường đi 2 cạnh sv_an tới khoa_cntt (ASK)", tien_to + "ASK {\n  qlmh:sv_an qlmh:dang_ky_hoc ?mon .\n  ?mon qlmh:thuoc_khoa qlmh:khoa_cntt .\n}"],
    ["Số môn theo khoa (GROUP BY)", tien_to + "SELECT ?khoa (COUNT(?mon) AS ?so_mon) WHERE {\n  ?mon qlmh:thuoc_khoa ?khoa .\n}\nGROUP BY ?khoa"],
    ["50 bộ ba đầu tiên (SELECT)", "SELECT ?s ?p ?o WHERE {\n  ?s ?p ?o .\n}\nLIMIT 50"],
  ];
}

function napTruyVanMau(base_uri) {
  const cac_mau = mauTruyVan(base_uri);
  const o_chon = $("#mau-truy-van");
  o_chon.replaceChildren(...cac_mau.map(([ten], i) => h("option", { value: i }, ten)));
  const dat = () => { $("#van-ban-truy-van").value = cac_mau[o_chon.value][1]; };
  o_chon.addEventListener("change", dat);
  dat();
}

const nut_chep = $("#nut-chep-sparql");
if (nut_chep) {
  nut_chep.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText($("#van-ban-truy-van").value);
      nut_chep.textContent = "Đã chép";
      setTimeout(() => { nut_chep.textContent = "Sao chép"; }, 1300);
    } catch (_) { /* trình duyệt chặn clipboard */ }
  });
}

function veOPhanTu(p) {
  if (p.loai === "iri") {
    if (trang_thai.nut.has(p.gia_tri)) {
      return h("td", {},
        h("button", {
          type: "button",
          lop: "nut-lien-ket",
          onclick: () => chonDinh(p.gia_tri, false),
        }, p.gia_tri));
    }
    return h("td", { lop: "loai-iri" }, p.gia_tri);
  }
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
      khung.replaceChildren(h("div", { lop: "the-con" },
        h("div", { kieu: "display:flex;align-items:center;justify-content:space-between;gap:10px" },
          h("span", { lop: `ask-kq ${kq.gia_tri ? "dung" : "sai"}` }, kq.gia_tri ? "TRUE" : "FALSE"),
          h("span", { lop: "ghi-chu-nho", kieu: "margin:0" }, `${lamTron(kq.thoi_gian_ms)} ms`))));
    } else {
      const nhan_kieu = kq.kieu === "construct" ? "bộ ba CONSTRUCT" : "dòng";
      khung.replaceChildren(h("div", { lop: "the-con" },
        h("h3", {}, `${kq.cac_dong.length} ${nhan_kieu} · ${lamTron(kq.thoi_gian_ms)} ms`),
        kq.cac_dong.length
          ? h("div", { lop: "cuon-ngang" }, h("table", {},
              h("thead", {}, h("tr", {}, kq.cac_bien.map((b) => h("th", { lop: "giu-nguyen", scope: "col" }, "?" + b)))),
              h("tbody", {}, kq.cac_dong.map((dong) => h("tr", {}, dong.map(veOPhanTu))))))
          : h("div", { lop: "trong" }, "Không có dòng kết quả (chuyển sang chế độ Mở rộng cho mẫu RDF-star / Named Graph)."),
        kq.bi_cat && h("p", { lop: "ghi-chu-nho" }, "Chỉ hiển thị 500 dòng đầu.")));
    }
  } catch (loi) {
    khung.replaceChildren(h("div", { lop: "thong-bao-loi" }, loi.message));
  } finally {
    datTrangThaiNutDangChay(nut, false);
  }
}
$("#nut-chay-sparql").addEventListener("click", chaySparql);
$("#van-ban-truy-van").addEventListener("keydown", (su_kien) => {
  if ((su_kien.ctrlKey || su_kien.metaKey) && su_kien.key === "Enter") chaySparql();
});

// ---------- Bảng bộ ba, SPARQL Update sống & Xuất chuẩn W3C ----------
function veBangBoBa() {
  if (!trang_thai.du_lieu) return;
  const tong = trang_thai.du_lieu.bo_ba.length;
  const tu_khoa = chuanHoa($("#loc-bo-ba").value.trim());
  const cac_bo_ba = trang_thai.du_lieu.bo_ba.filter((b) =>
    !tu_khoa || chuanHoa(`${b.chu_ngu} ${b.vi_ngu} ${b.tan_ngu} ${b.do_thi_con || ""}`).includes(tu_khoa));

  const o_lien_ket = (ten, la_literal) => la_literal
    ? h("td", { lop: "loai-literal" }, ten)
    : h("td", {}, h("button", { type: "button", lop: "nut-lien-ket", onclick: () => chonDinh(ten, false) }, ten));

  $("#bang-bo-ba").replaceChildren(...cac_bo_ba.map((b, i) => h("tr", {},
    h("td", { lop: "so" }, i + 1),
    o_lien_ket(b.chu_ngu, false),
    h("td", { lop: "ma" },
      b.vi_ngu,
      b.trong_so !== null && b.trong_so !== undefined && h("span", { lop: "the-phu-bo-ba" }, `w=${lamTronGon(b.trong_so)}`),
      b.do_thi_con && b.do_thi_con !== "mac_dinh" && h("span", { lop: "the-phu-bo-ba" }, b.do_thi_con)),
    o_lien_ket(b.tan_ngu, b.tan_ngu_la_literal),
    h("td", { lop: "so" },
      h("button", {
        type: "button",
        lop: "nut-xoa-bo-ba",
        "aria-label": `Xóa bộ ba ${b.chu_ngu} ${b.vi_ngu} ${b.tan_ngu}`,
        onclick: () => xoaBoBa(b),
      }, taoIconXoa())))));

  $("#dem-bo-ba").textContent = `${cac_bo_ba.length} / ${tong}`;
}

$("#loc-bo-ba").addEventListener("input", veBangBoBa);

function hienPhanHoiCapNhat(chuoi, la_loi = false) {
  const khung = $("#phan-hoi-cap-nhat");
  if (!khung) return;
  if (!chuoi) {
    khung.replaceChildren();
    return;
  }
  khung.replaceChildren(
    h("div", { lop: la_loi ? "thong-bao-loi" : "phan-hoi-nho" }, chuoi),
  );
}

$("#form-cap-nhat-bo-ba")?.addEventListener("submit", async (su_kien) => {
  su_kien.preventDefault();
  const nut = $("#nut-them-bo-ba");
  const chu_ngu = $("#up-chu-ngu").value.trim();
  const vi_ngu = $("#up-vi-ngu").value.trim();
  const tan_ngu = $("#up-tan-ngu").value.trim();
  const trong_so_tho = $("#up-trong-so").value.trim();
  const do_thi_con = $("#up-do-thi-con").value.trim();
  const la_literal = $("#up-la-literal").checked;

  if (!chu_ngu || !vi_ngu || !tan_ngu) {
    hienPhanHoiCapNhat("Cần nhập đủ chủ ngữ, vị ngữ và tân ngữ.", true);
    return;
  }

  datTrangThaiNutDangChay(nut, true);
  try {
    const du_lieu = await goiApi("/api/cap-nhat-bo-ba", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        hanh_dong: "them",
        chu_ngu,
        vi_ngu,
        tan_ngu,
        la_literal,
        trong_so: trong_so_tho ? Number(trong_so_tho) : null,
        do_thi_con: do_thi_con || null,
        suy_dien: trang_thai.kem_suy_dien,
      }),
    });
    dongBoDuLieuMoi(du_lieu, true);
    $("#up-tan-ngu").value = "";
    $("#up-trong-so").value = "";
    hienPhanHoiCapNhat(`Đã thêm (${chu_ngu}, ${vi_ngu}, ${tan_ngu}) qua SPARQL INSERT DATA.`);
  } catch (loi) {
    hienPhanHoiCapNhat(loi.message, true);
  } finally {
    datTrangThaiNutDangChay(nut, false);
  }
});

async function xoaBoBa(b) {
  try {
    const du_lieu = await goiApi("/api/cap-nhat-bo-ba", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        hanh_dong: "xoa",
        chu_ngu: b.chu_ngu,
        vi_ngu: b.vi_ngu,
        tan_ngu: b.tan_ngu,
        la_literal: b.tan_ngu_la_literal,
        do_thi_con: b.do_thi_con === "mac_dinh" ? null : b.do_thi_con,
        suy_dien: trang_thai.kem_suy_dien,
      }),
    });
    dongBoDuLieuMoi(du_lieu, true);
    hienPhanHoiCapNhat(`Đã xóa (${b.chu_ngu}, ${b.vi_ngu}, ${b.tan_ngu}) qua SPARQL DELETE WHERE.`);
  } catch (loi) {
    hienPhanHoiCapNhat(loi.message, true);
  }
}

$("#nut-khoi-phuc-store")?.addEventListener("click", async () => {
  await chuyenCheDoDuLieu(trang_thai.che_do_du_lieu);
  hienPhanHoiCapNhat("Đã khôi phục kho dữ liệu chuẩn.");
});

async function xuatChuanRdf(dinh_dang) {
  $$("#chip-xuat-rdf button").forEach((b) =>
    b.classList.toggle("dang-chon", b.dataset.dd === dinh_dang));
  const khung = $("#ket-qua-xuat-rdf");
  const cum_nut = $("#cum-thao-tac-rdf");
  try {
    const kq = await goiApi(`/api/xuat-rdf?dinh_dang=${encodeURIComponent(dinh_dang)}`);
    trang_thai.xuat_rdf_hien_tai = kq;
    if (cum_nut) cum_nut.hidden = false;
    khung.replaceChildren(h("pre", { lop: "khung-ma-rdf" }, kq.noi_dung));
  } catch (loi) {
    if (cum_nut) cum_nut.hidden = true;
    khung.replaceChildren(h("div", { lop: "thong-bao-loi" }, loi.message));
  }
}

$$("#chip-xuat-rdf button").forEach((nut) =>
  nut.addEventListener("click", () => xuatChuanRdf(nut.dataset.dd)));

$("#nut-chep-rdf")?.addEventListener("click", async () => {
  if (!trang_thai.xuat_rdf_hien_tai) return;
  const nut = $("#nut-chep-rdf");
  try {
    await navigator.clipboard.writeText(trang_thai.xuat_rdf_hien_tai.noi_dung);
    nut.textContent = "Đã chép";
    setTimeout(() => { nut.textContent = "Sao chép"; }, 1300);
  } catch (_) { /* trình duyệt chặn clipboard */ }
});

$("#nut-tai-rdf")?.addEventListener("click", () => {
  const kq = trang_thai.xuat_rdf_hien_tai;
  if (!kq) return;
  const tep = new Blob([kq.noi_dung], { type: `${kq.mime};charset=utf-8` });
  const duong = URL.createObjectURL(tep);
  const the_a = h("a", {
    href: duong,
    download: `du_lieu_mon_hoc.${kq.duoi_file}`,
  });
  document.body.append(the_a);
  the_a.click();
  the_a.remove();
  setTimeout(() => URL.revokeObjectURL(duong), 800);
});

// ---------- Xuất đồ thị PNG & HTML ----------
$("#nut-xuat").addEventListener("click", async () => {
  const nut = $("#nut-xuat");
  const khung = $("#ket-qua-xuat");
  datTrangThaiNutDangChay(nut, true);
  try {
    const kq = await goiApi("/api/xuat-do-thi", { method: "POST", headers: { "Content-Type": "application/json" }, body: "{}" });
    const tem = `?t=${Date.now()}`;
    khung.replaceChildren(
      h("div", { kieu: "display:flex;gap:7px;margin-top:11px;flex-wrap:wrap" },
        taoNutDong("a", { lop: "nut phu nho", href: kq.anh + tem, target: "_blank", rel: "noopener" }, "Xem PNG"),
        taoNutDong("a", { lop: "nut phu nho", href: kq.anh + tem, download: "do_thi_mon_hoc.png" }, "Tải PNG"),
        taoNutDong("a", { lop: "nut phu nho", href: kq.html + tem, target: "_blank", rel: "noopener" }, "Mở HTML")));
  } catch (loi) {
    khung.replaceChildren(h("div", { lop: "thong-bao-loi" }, loi.message));
  } finally {
    datTrangThaiNutDangChay(nut, false);
  }
});

khoiTao();
