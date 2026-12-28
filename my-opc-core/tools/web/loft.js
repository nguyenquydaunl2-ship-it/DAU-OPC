// Phòng làm việc kiểu Loft London cho Văn phòng ảo: tường gạch, khung thép đen, không gian mở, bàn gỗ lớn để họp ở giữa.
// Mọi hình tự dựng bằng mã, không tải mô hình hay ảnh ngoài.
import * as T from "./three.module.min.js";

const PI = Math.PI, T2 = PI / 2, H = 4.5, DEN = 0x1f2326, DA = 0x9a5426;
export const NEN = 0xcfcac3;

const kho = new Map();
const vl = (c, nham = .7, kim = 0) => { const k = `${c}|${nham}|${kim}`; if (!kho.has(k)) kho.set(k, new T.MeshStandardMaterial({ color: c, roughness: nham, metalness: kim })); return kho.get(k); };
/** Vật liệu đã giải phóng cùng cảnh cũ thì phải tạo lại ở lần mở sau. */
export const xoaVatLieu = () => kho.clear();
export function khoi(cha, hinh, c, x, y, z) { const m = new T.Mesh(hinh, typeof c === "number" ? vl(c) : c); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; cha.add(m); return m; }
/** Hộp bo cạnh; cạnh quá nhỏ thì dùng hộp thường cho nhẹ. */
function hinhBo(w, h, d, r) {
  r = Math.min(r, w / 2, h / 2, d / 2); if (r < .012) return new T.BoxGeometry(w, h, d);
  const n = 2, s = 2 * n + 1, g = new T.BoxGeometry(1, 1, 1, s, s, s).toNonIndexed(), p = g.attributes.position, nn = g.attributes.normal, trong = new T.Vector3(w / 2 - r, h / 2 - r, d / 2 - r), am = trong.clone().negate(), v = new T.Vector3(), t = new T.Vector3();
  const dat = (q, b) => { const i = Math.round((q + .5) * s); return i <= n ? -b - r * (1 - i / n) : b + r * ((i - n - 1) / n); };
  for (let i = 0; i < p.count; i++) {
    v.set(dat(p.getX(i), trong.x), dat(p.getY(i), trong.y), dat(p.getZ(i), trong.z)); t.copy(v).clamp(am, trong); v.sub(t);
    if (v.lengthSq() > 1e-9) v.normalize(); else v.set(nn.getX(i), nn.getY(i), nn.getZ(i));
    nn.setXYZ(i, v.x, v.y, v.z); t.addScaledVector(v, r); p.setXYZ(i, t.x, t.y, t.z);
  }
  return g;
}
export const hop = (cha, w, h, d, c, x, y, z, r = .02) => khoi(cha, hinhBo(w, h, d, r), c, x, y, z);
export const tru = (cha, r, h, c, x, y, z, r2 = r) => khoi(cha, new T.CylinderGeometry(r2, r, h, 24), c, x, y, z);
const cau = (cha, r, c, x, y, z) => khoi(cha, new T.SphereGeometry(r, 18, 12), c, x, y, z);
const sang = (c, m) => new T.MeshStandardMaterial({ color: c, emissive: c, emissiveIntensity: m });

function anh(w, h, ve, lap) { const o = document.createElement("canvas"); o.width = w; o.height = h; ve(o.getContext("2d"), w, h); const t = new T.CanvasTexture(o); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; if (lap) { t.wrapS = t.wrapT = T.RepeatWrapping; t.repeat.set(...lap); } return t; }
/** Số giả ngẫu nhiên cố định để cảnh không đổi mỗi lần mở. */
const ngau = hat => () => (hat = (hat * 16807) % 2147483647) / 2147483647;
/** Gỗ ghép bốn thanh; có `lap` thì là sàn, vẽ thêm mạch ngang. */
const go = (mau, lap) => new T.MeshStandardMaterial({ roughness: .5, map: anh(1024, 512, c => {
  const r = ngau(7);
  for (let i = 0; i < 4; i++) {
    const y = i * 128; c.save(); c.beginPath(); c.rect(0, y, 1024, 128); c.clip(); c.fillStyle = mau[i]; c.fillRect(0, y, 1024, 128); const tam = r() * 1024, lech = y + 30 + r() * 68;
    for (let k = 0; k < 34; k++) { const d = (k - 17) * 6; c.strokeStyle = `rgba(${k % 3 ? "92,52,20" : "235,190,130"},${.12 + r() * .24})`; c.lineWidth = .8 + r() * 2.2; c.beginPath(); for (let x = 0; x <= 1024; x += 16) c.lineTo(x, lech + d + Math.sign(d || 1) * 16 * Math.exp(-(((x - tam) / 150) ** 2)) + Math.sin(x * .008 + k * .3) * 3); c.stroke(); }
    c.restore(); c.fillStyle = "rgba(70,38,14,.55)"; c.fillRect(0, y, 1024, lap ? 4 : 2); if (lap) c.fillRect((i * 397 + 90) % 1024, y, 4, 128);
  }
}, lap) });
const gach = () => new T.MeshStandardMaterial({ roughness: .95, map: anh(1024, 1024, (g, w) => {
  const r = ngau(5); g.fillStyle = "#b9aa9b"; g.fillRect(0, 0, w, w);
  for (let i = 0; i < 16; i++) for (let k = -1; k < 8; k++) { const x = k * 128 + (i % 2) * 64, s = r(); g.fillStyle = `hsl(${12 + s * 8} ${38 + s * 12}% ${34 + r() * 14}%)`; g.fillRect(x + 4, i * 64 + 4, 120, 56); g.fillStyle = `rgba(30,10,5,${r() * .18})`; g.fillRect(x + 4 + r() * 60, i * 64 + 8 + r() * 30, 50, 16); }
}, [4.4, 1.3]) });
const tham = () => new T.MeshStandardMaterial({ roughness: 1, map: anh(1024, 700, (g, w, h) => {
  g.fillStyle = "#3a3f44"; g.fillRect(0, 0, w, h);
  for (const [m, ...e] of [["#6a6762", w * .3, h * .55, 330, 250, .4], ["#7d5338", w * .75, h * .3, 260, 190, -.3]]) { g.fillStyle = m; g.beginPath(); g.ellipse(...e, 0, 7); g.fill(); }
}) });
const canhPho = i => anh(512, 1024, (g, w, h) => {
  const n = g.createLinearGradient(0, 0, 0, h), m = ["#d9c7a6", "#cdb690", "#e2d3b6", "#c9ac84"]; n.addColorStop(0, "#7fb4e2"); n.addColorStop(.75, "#f3ead9"); g.fillStyle = n; g.fillRect(0, 0, w, h);
  g.fillStyle = "rgba(255,255,255,.7)"; for (const [x, y, q] of [[120, 200, 60], [180, 190, 80], [250, 210, 55], [380, 330, 60], [430, 320, 45]]) { g.beginPath(); g.ellipse((x + i * 170) % w, y, q, q * .4, 0, 0, 7); g.fill(); }
  for (let k = 0; k < 6; k++) { const y = h - 170 - ((k + i) * 53 % 90), x = k * 90 - 8; g.fillStyle = m[(k + i) % 4]; g.fillRect(x, y, 88, h); g.fillStyle = "#58667a"; g.beginPath(); g.moveTo(x, y); g.lineTo(x + 12, y - 46); g.lineTo(x + 76, y - 46); g.lineTo(x + 88, y); g.fill(); g.fillStyle = "#5b6a78"; for (let v = y + 22; v < h; v += 48) for (let u = 0; u < 3; u++) g.fillRect(x + 12 + u * 26, v, 13, 26); }
  g.fillStyle = "#5d8a5a"; for (let k = 0; k < 9; k++) { g.beginPath(); g.arc(k * 64, h - 18, 48, 0, 7); g.fill(); }
});

/** Người bo tròn, áo phản quang, mũ bảo hộ. Khớp tay chân nằm ở n.tay và n.chan. */
export function nguoi(cha, c, mauMu = c) {
  const n = new T.Group(), da = vl(0xf1c7a3, .6), ao = vl(c, .8), so = vl(0xe8eef4, .85), quan = vl(0x2a3a4c, .9), pq = vl(0xf0f2b0, .35), toc = vl(0x2b1d14, .9), mu = vl(mauMu, .28), con = (r, d) => new T.CapsuleGeometry(r, d, 5, 14);
  n.chan = [-.12, .12].map(x => { const k = new T.Group(); k.position.set(x, .62, 0); khoi(k, con(.095, .4), quan, 0, -.27, 0); hop(k, .16, .1, .28, 0x3a2a1e, 0, -.57, .04, .045); n.add(k); return k; });
  khoi(n, con(.24, .34), ao, 0, .97, 0).scale.set(1.08, 1, .74);
  for (const y of [.8, .98]) khoi(n, new T.CylinderGeometry(.247, .247, .05, 28, 1, true), pq, 0, y, 0).scale.set(1.08, 1, .76);
  for (const x of [-.13, .13]) hop(n, .05, .3, .02, pq, x, 1.1, .165, 0);
  khoi(n, new T.ConeGeometry(.09, .16, 4), so, 0, 1.2, .14).rotation.x = PI; hop(n, .035, .16, .02, 0x9d2b2b, 0, 1.13, .187, 0); hop(n, .1, .13, .015, 0xffffff, .14, .9, .19, 0);
  n.tay = [-.31, .31].map(x => { const k = new T.Group(); k.position.set(x, 1.2, 0); khoi(k, con(.075, .36), so, 0, -.21, 0); cau(k, .075, da, 0, -.5, 0); k.rotation.z = x * .25; n.add(k); return k; });
  tru(n, .075, .12, da, 0, 1.33, 0); cau(n, .225, da, 0, 1.55, 0).scale.set(.95, 1.05, .95); khoi(n, new T.SphereGeometry(.236, 20, 14, 0, 7, 0, 1.9), toc, 0, 1.555, -.03).rotation.x = -.35;
  for (const x of [-.08, .08]) { cau(n, .028, 0x1a2330, x, 1.55, .2).scale.y = 1.35; hop(n, .06, .012, .02, toc, x, 1.62, .205, 0); cau(n, .04, da, x * 2.75, 1.54, 0); }
  cau(n, .026, da, 0, 1.51, .222); khoi(n, new T.TorusGeometry(.05, .009, 6, 14, PI), 0xb0574a, 0, 1.475, .195).rotation.z = PI;
  khoi(n, new T.SphereGeometry(.275, 26, 12, 0, 7, 0, T2), mu, 0, 1.62, 0).scale.set(1, .95, 1.08); tru(n, .3, .022, mu, 0, 1.625, .05).scale.z = 1.18; khoi(n, new T.TorusGeometry(.268, .025, 6, 20, PI), mu, 0, 1.625, 0).rotation.y = T2;
  cha.add(n); return n;
}

// Bàn họp giữa phòng và khoảng ghế quanh bàn; nhân vật phải đi vòng.
const BAN = { x: -1.3, z: 1.15, dai: 4.2, rong: 1.5 }, VUNG = [BAN.x - 2.4, BAN.x + 2.4, BAN.z - 1.45, BAN.z + 1.45];
/** Hai ghế bàn họp dành cho người đang rảnh. */
export const GHE_HOP = [[BAN.x - 1.35, BAN.z + 1.02], [BAN.x + 1.35, BAN.z + 1.02]];
/** Điểm nằm giữa các ghế thì ra vào thẳng theo phía gần nhất, không băng qua bàn. */
const cua = ([x, z]) => x > VUNG[0] && x < VUNG[1] && z > VUNG[2] && z < VUNG[3] ? [x, z > BAN.z ? VUNG[3] : VUNG[2]] : null;
/** Đoạn thẳng a-b có cắt vùng bàn họp không. */
export function vuongBan([ax, az], [bx, bz]) {
  let t0 = 0, t1 = 1; for (const [p, d, a, b] of [[ax, bx - ax, VUNG[0], VUNG[1]], [az, bz - az, VUNG[2], VUNG[3]]]) { if (Math.abs(d) < 1e-9) { if (p <= a || p >= b) return false; continue; } const u = (a - p) / d, v = (b - p) / d; t0 = Math.max(t0, Math.min(u, v)); t1 = Math.min(t1, Math.max(u, v)); }
  return t1 - t0 > 1e-6;
}
/** Đường ngắn nhất từ a đến b, vòng qua góc bàn họp khi cần. */
export function duong(a, b) {
  const ra = cua(a), vao = cua(b); if (ra || vao) return [...(ra ? [ra] : []), ...duong(ra ?? a, vao ?? b), ...(vao ? [b] : [])];
  const [x0, x1, z0, z1] = VUNG, goc = [[x0, z0], [x1, z0], [x1, z1], [x0, z1]], dai = d => d.reduce((s, p, i) => i ? s + Math.hypot(p[0] - d[i - 1][0], p[1] - d[i - 1][1]) : 0, 0);
  const thu = [[a, b]]; goc.forEach((g, i) => { thu.push([a, g, b]); for (const k of [1, 3]) thu.push([a, g, goc[(i + k) % 4], b]); });
  const duoc = thu.filter(d => d.every((p, i) => !i || !vuongBan(d[i - 1], p))).sort((p, q) => dai(p) - dai(q));
  return (duoc[0] ?? [a, b]).slice(1);
}

/** Gộp vật tĩnh cùng vật liệu thành một khối: ít lệnh vẽ, chạy nhẹ trên máy không có card rời. */
function gop(g) {
  g.updateMatrixWorld(true); const nhom = new Map(), bo = [];
  g.traverse(m => { if (!m.isMesh) return; const k = `${m.material.uuid}|${m.castShadow}`; if (!nhom.has(k)) nhom.set(k, []); nhom.get(k).push(m); });
  for (const ds of nhom.values()) {
    if (ds.length < 2) continue; const hinh = ds.map(m => (m.geometry.index ? m.geometry.toNonIndexed() : m.geometry.clone()).applyMatrix4(m.matrixWorld)), kq = new T.BufferGeometry();
    for (const [ten, co] of [["position", 3], ["normal", 3], ["uv", 2]]) { const v = new Float32Array(hinh.reduce((s, h) => s + h.attributes[ten].array.length, 0)); let i = 0; for (const h of hinh) { v.set(h.attributes[ten].array, i); i += h.attributes[ten].array.length; } kq.setAttribute(ten, new T.BufferAttribute(v, co)); }
    const m = new T.Mesh(kq, ds[0].material); m.castShadow = ds[0].castShadow; m.receiveShadow = true; g.parent.add(m); ds.forEach(x => { bo.push(x); x.geometry.dispose(); });
  }
  bo.forEach(m => m.removeFromParent());
}

/** Dựng toàn bộ phòng. `h` là các hàm vẽ tranh, bảng, cụm bơm của van-phong.js. */
export function dungPhong(canh, { tranh, bang, matBang, bieuDo, bangTinh, tienDo, cumBom, vai }) {
  const s = new T.Group(); canh.add(s);
  const thep = vl(DEN, .5, .85), do_ = vl(0xc8321b, .35), da = vl(DA, .45), goN = go(["#8a5a35", "#94633c", "#7f512e", "#8e5e38"]), la = [vl(0x3f7a4c, .6), vl(0x2f6a40, .6), vl(0x558f58, .6)];

  // Sàn gỗ, tường gạch, viền thép
  hop(s, 17.4, .3, 12.4, 0x4a3524, 0, -.16, 0, 0); hop(s, 17, .02, 12, go(["#7b5a3e", "#6f5037", "#866347", "#745439"], [4, 8]), 0, 0, 0, 0);
  const g = gach(); hop(s, 17.4, H, .2, g, 0, H / 2, -6.1, 0); hop(s, .2, H, 12.2, g, -8.6, H / 2, 0, 0);
  hop(s, 17.4, .05, .24, DEN, 0, H + .02, -6.1, 0); hop(s, .24, .05, 12.2, DEN, -8.6, H + .02, 0, 0); hop(s, 17, .14, .05, DEN, 0, .08, -5.975, 0); hop(s, .05, .14, 12, DEN, -8.475, .08, 0, 0);

  // Mảng tên công ty; hai mép chừa chỗ cho câu đối hoặc vòng nguyệt quế
  hop(s, 3.9, H - .1, .06, 0x23272a, -1.7, H / 2, -5.97, 0);
  const ten = khoi(s, new T.PlaneGeometry(2.5, 1.44), new T.MeshBasicMaterial({ transparent: true, toneMapped: false, map: anh(1024, 590, (c, w, h) => { c.fillStyle = "#fff"; c.textAlign = "center"; c.textBaseline = "middle"; c.font = `bold ${h * .29}px "Segoe UI",Arial,sans-serif`; c.fillText("DAU-OPC", w / 2, h * .36); c.fillStyle = "#e2703a"; c.fillRect(w * .3, h * .57, w * .4, 6); c.fillStyle = "#fff"; c.font = `${h * .115}px "Segoe UI",Arial,sans-serif`; c.fillText("KỸ THUẬT PCCC & QS", w / 2, h * .74); }) }), -1.7, 2.75, -5.92); ten.castShadow = false;

  // Cửa sổ khung thép ô nhỏ
  [-4.45, 1.05, 2.9].forEach((x, i) => {
    const w = 1.4, h = 3.1, y = .9; khoi(s, new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ map: canhPho(i), toneMapped: false }), x, y + h / 2, -5.975).castShadow = false;
    for (const q of [-1, 1]) { hop(s, .05, h, .12, thep, x + q * w / 2, y + h / 2, -5.94, 0); hop(s, .03, h, .07, thep, x + q * w / 4, y + h / 2, -5.94, 0); }
    hop(s, .035, h, .08, thep, x, y + h / 2, -5.94, 0); for (let k = 0; k < 8; k++) hop(s, w, k % 7 ? .03 : .05, k % 7 ? .07 : .12, thep, x, y + h * k / 7, -5.94, 0); hop(s, w + .3, .08, .26, thep, x, y - .03, -5.88);
  });
  hop(s, 2.5, 1.5, .08, 0x14181c, -6.7, 2.65, -5.9, .03); tranh(s, 2.36, 1.36, -6.7, 2.65, -5.85, matBang(true)); hop(s, 1.75, 1.35, .06, DEN, 5.15, 2.7, -5.92); tranh(s, 1.62, 1.22, 5.15, 2.7, -5.88, tienDo);

  // Hệ PCCC của văn phòng và ống gió
  tru(s, .05, 16.6, do_, 0, H - .16, -5.45).rotation.z = T2; tru(s, .07, H - .1, do_, 8.25, H / 2, -5.7); for (let x = -7; x < 8; x += 2.8) { tru(s, .025, .14, do_, x, H - .26, -5.45); tru(s, .075, .02, 0xd9a441, x, H - .34, -5.45); }
  hop(s, .8, 1.1, .24, do_, 7.35, 1.25, -5.86, .04); bang(s, "HỌNG\nNƯỚC", "#8f2412", .6, .44, 7.35, 1.42, -5.73);
  for (const x of [6.4, 6.68]) { tru(s, .1, .46, do_, x, .28, -5.75); cau(s, .1, do_, x, .51, -5.75); tru(s, .035, .12, 0x16222f, x, .64, -5.75); }
  hop(s, .46, .58, .12, 0xf2f4f5, 6.55, 1.95, -5.92, .03); hop(s, .32, .14, .02, sang(0x8fe0bd, .5), 6.55, 2.08, -5.85);
  tru(s, .26, 11.6, vl(0x8f979c, .35, .8), -8, H - .3, 0).rotation.x = T2; for (let z = -5; z < 6; z += 1.4) khoi(s, new T.TorusGeometry(.265, .02, 6, 28), vl(0x767e83, .4, .8), -8, H - .3, z);

  // Tường trái: kệ sách, bảng RFI, mũ bảo hộ, cửa EXIT
  const sach = [0x1f3d5a, 0xe8dcc2, 0x8d2f3a, 0x2d5a47, 0xe8dcc2, 0xc08a3e];
  for (let i = 0; i < 2; i++) {
    const z = -4.35 + i * 1.75; hop(s, .04, 3, 1.62, goN, -8.44, 1.5, z, 0); for (const q of [-1, 1]) hop(s, .46, 3, .06, thep, -8.24, 1.5, z + q * .82, 0); for (let t = 0; t < 6; t++) hop(s, .46, .045, 1.62, goN, -8.24, .1 + t * .575, z, 0);
    for (let t = 0; t < 5; t++) {
      const cho = (t + i) % 3 === 1, y = .125 + t * .575; let zz = z - .72;
      for (let k = 0; zz < z + .66 && !(cho && k > 7); k++) { const q = (t * 5 + k * 3 + i) % 7, r = .05 + q * .008, c = .34 + (q % 3) * .04; hop(s, .3, c, r, sach[(t * 2 + k + i) % 6], -8.16, y + c / 2, zz + r / 2, 0); zz += r + .008; }
      if (cho) { tru(s, .07, .16, 0xf3ede2, -8.16, y + .085, z + .45, .05); cau(s, .11, 0x5b8a5e, -8.16, y + .255, z + .45); }
    }
  }
  hop(s, .06, 1.35, 2.4, thep, -8.44, 2.3, .55); hop(s, .03, 1.22, 2.27, 0xf7f4ec, -8.41, 2.3, .55, 0); bang(s, "BẢNG RFI", "#23272a", 1.5, .26, -8.39, 2.76, .55, T2); for (let i = 0; i < 12; i++) hop(s, .012, .22, .26, [0xf6d77a, 0xe9a48f, 0xb3d3bb, 0xa9c7e0][i * 7 % 4], -8.39, 2.46 - (i % 3) * .27, -.36 + Math.floor(i / 3) * .6, 0);
  hop(s, .08, .1, 1, goN, -8.44, 2.1, 2.62); [0xffffff, 0xe0a21b, 0xc8421b].forEach((m, i) => khoi(s, new T.SphereGeometry(.15, 20, 10, 0, 7, 0, 1.57), vl(m, .3), -8.36, 1.95, 2.3 + i * .33).rotation.z = -T2);
  hop(s, .1, 2.75, 1.45, thep, -8.47, 1.38, 4.3); hop(s, .1, 2.55, 1.22, 0x2a3034, -8.43, 1.29, 4.3); for (const [y, h] of [[.65, .8], [1.8, 1.1]]) hop(s, .03, h, .9, vl(0xbfdbe6, .1), -8.375, y, 4.3, 0); cau(s, .045, 0xb9c0c5, -8.33, 1.2, 3.8); bang(s, "EXIT", "#13795b", .74, .28, -8.4, 3, 4.3, T2);

  // Bàn làm việc: mặt gỗ, chân thép, hai màn hình
  const manHinh = (b, x, ve, xoay) => { const m = new T.Group(); m.position.set(x, 0, -.28); m.rotation.y = xoay; b.add(m); hop(m, .96, .56, .035, 0x15191d, 0, 1.42, 0, .015); tru(m, .02, .28, thep, 0, 1.07, -.05); tru(m, .13, .018, thep, 0, .965, -.05); tranh(m, .92, .5, 0, 1.425, .02, ve); };
  const ghe = (cha, x, z, xoay = 0) => {
    const b = new T.Group(); b.position.set(x, 0, z); b.rotation.y = xoay; cha.add(b); hop(b, .54, .12, .52, da, 0, .52, 0, .055); hop(b, .52, .62, .1, da, 0, .95, .27, .048).rotation.x = .1;
    for (const i of [-1, 1]) { hop(b, .05, .04, .34, thep, i * .3, .74, .04, .018); tru(b, .015, .2, thep, i * .3, .63, .1); } tru(b, .03, .36, thep, 0, .3, 0);
    for (let i = 0; i < 5; i++) { const a = i * 1.257; hop(b, .035, .03, .3, thep, Math.sin(a) * .15, .09, Math.cos(a) * .15, 0).rotation.y = a; cau(b, .035, 0x16191c, Math.sin(a) * .3, .04, Math.cos(a) * .3); }
  };
  const ban = (x, z, c, ve1, ve2, rong = 2.6) => {
    const b = new T.Group(), n = rong / 2; b.position.set(x, 0, z); s.add(b); hop(b, rong, .075, 1.12, goN, 0, .915, 0, .03);
    for (const i of [-1, 1]) { for (const k of [-1, 1]) hop(b, .05, .88, .05, thep, i * (n - .1), .44, k * .46, 0); hop(b, .05, .05, .92, thep, i * (n - .1), .06, 0, 0); } hop(b, rong - .2, .04, .04, thep, 0, .25, -.46, 0);
    hop(b, .5, .02, .035, c, .4 - n, .965, .5, 0); manHinh(b, -.5, ve1, .14); manHinh(b, .5, ve2, -.14); hop(b, .52, .022, .17, 0xe9ebec, -.05, .965, .22, 0); hop(b, .07, .025, .11, 0xe9ebec, .36, .965, .22, 0);
    tru(b, .07, .02, thep, .22 - n, .97, -.3); tru(b, .011, .34, thep, .27 - n, 1.13, -.3).rotation.z = -.3; khoi(b, new T.ConeGeometry(.09, .13, 20), thep, .32 - n, 1.32, -.3);
    tru(b, .045, .09, 0xffffff, n - .22, 1, .28); for (let i = 0; i < 3; i++) tru(b, .035, .5, 0xfaf7ee, n - .33 + i * .08, .99 + (i % 2) * .06, -.25).rotation.x = T2; ghe(b, 0, 1.02);
  };
  const mh = { brain: [bieuDo, bangTinh], fp: [matBang(true), matBang(true, "bc")], qs: [bangTinh, matBang(true)], check: [matBang(false), bangTinh] }; for (const [k, [, c, x]] of Object.entries(vai)) ban(x, -4.3, c, ...mh[k]);
  const th = tham(); hop(s, 5.4, .025, 3.9, th, 4.7, .015, 3.55, 0); hop(s, 4.2, .025, 2.4, th, -5.1, .015, 4.5, 0); ban(4.6, 3.35, 0xe0a21b, bieuDo, matBang(true), 3.1);

  // Bàn gỗ lớn giữa phòng: họp và duyệt bản vẽ
  const { x: X, z: Z } = BAN; hop(s, BAN.dai, .12, BAN.rong, goN, X, .91, Z, .04); hop(s, 3, .06, .06, thep, X, .3, Z, 0);
  for (const i of [-1, 1]) for (const k of [-1, 1]) hop(s, .08, 1, .08, thep, X + i * 1.5, .42, Z + k * .3, 0).rotation.x = k * .5;
  for (const i of [-1.35, -.45, .45, 1.35]) { ghe(s, X + i, Z + 1.02); ghe(s, X + i, Z - 1.02, PI); }
  const to = (w, h, x, y, z, xoay, kieu) => tranh(s, w, h, x, y, z, matBang(false, kieu)).rotation.set(-T2, 0, xoay); to(1.7, 1.15, X - .35, .975, Z, 0); to(1, .7, X + .98, .979, Z - .12, -.18, "bc");
  khoi(s, new T.SphereGeometry(.17, 20, 10, 0, 7, 0, 1.57), vl(0xe0a21b, .3), X + 1.65, .975, Z + .4); tru(s, .2, .018, vl(0xe0a21b, .3), X + 1.65, .98, Z + .42); for (let i = 0; i < 3; i++) tru(s, .035, .8, 0xfaf7ee, X - 1.85 + i * .08, 1.01, Z).rotation.x = T2; tru(s, .045, .09, 0xffffff, X + .75, 1.015, Z + .5); tru(s, .045, .09, 0xffffff, X - 1.45, 1.015, Z - .5);

  // Góc tiếp khách: sofa da, bàn trà gỗ
  hop(s, 3.5, .26, .95, da, -5.1, .3, 5.2, .1); for (const i of [-1, 0, 1]) { hop(s, 1.07, .2, .82, da, -5.1 + i * 1.09, .5, 5.12, .085); hop(s, 1.05, .56, .24, da, -5.1 + i * 1.09, .82, 5.56, .1).rotation.x = .1; }
  for (const i of [-1, 1]) { hop(s, .24, .5, 1, da, -5.1 + i * 1.8, .42, 5.2, .06); tru(s, .16, 1.02, da, -5.1 + i * 1.8, .7, 5.2).rotation.x = T2; for (const k of [-1, 1]) tru(s, .03, .16, thep, -5.1 + i * 1.6, .08, 5.2 + k * .35); }
  hop(s, 1.5, .06, .65, goN, -5.1, .46, 4.05); for (const i of [-1, 1]) for (const k of [-1, 1]) tru(s, .025, .44, thep, -5.1 + i * .65, .22, 4.05 + k * .25); tru(s, .05, .09, 0xffffff, -5.3, .53, 4.05); hop(s, .34, .03, .24, 0x1f3d5a, -4.9, .5, 4, 0);

  // Cụm bơm trưng bày, tủ máy in
  cumBom(s, 7.35, .75); hop(s, 1.9, .8, .6, goN, 7.2, .42, -1.4, .03); hop(s, 1.94, .05, .64, goN, 7.2, .85, -1.4); for (const x of [6.75, 7.65]) { hop(s, .84, .66, .02, goN, x, .42, -1.09, 0); hop(s, .02, .2, .03, thep, x + (x < 7 ? .32 : -.32), .45, -1.07, 0); } hop(s, .7, .3, .46, 0xf2f4f5, 6.75, 1.03, -1.4, .04); hop(s, .5, .02, .24, 0xffffff, 6.75, 1.05, -1.1, 0);

  // Cây xanh
  const cay = (x, z, t) => { const b = new T.Group(); b.position.set(x, 0, z); b.scale.setScalar(t); s.add(b); khoi(b, new T.CylinderGeometry(.27, .19, .46, 24), 0x3a3f44, 0, .24, 0); tru(b, .25, .02, 0x3b2a1c, 0, .468, 0); tru(b, .022, .75, 0x6b4a2c, 0, .82, 0); for (let i = 0; i < 26; i++) { const a = i * 2.4, k = .36 - i * .007, l = khoi(b, new T.SphereGeometry(.17, 8, 6), la[i % 3], Math.sin(a) * k, .62 + i * .042, Math.cos(a) * k); l.scale.set(.5, .12, 1.25); l.rotation.set(-.55 + (i % 4) * .1, a, 0, "YXZ"); } };
  cay(-7.75, 5.4, 1.1); cay(7.9, 2.35, 1); cay(8, -3, 1.05); cay(-7.7, 1.95, .75);
  for (const x of [-3.65, -.15, 3.35]) { hop(s, .36, .44, 1.2, goN, x, .23, -4.5, .03); for (let i = 0; i < 12; i++) { const k = (i % 3) - 1, l = khoi(s, new T.SphereGeometry(.13, 8, 6), la[i % 2 * 2], x + k * .08, .56 + (i % 4) * .05, -5 + i * .09); l.scale.set(.35, 1.4, .8); l.rotation.z = k * -.5; } }

  // Đèn thả: bóng Edison dọc lối đi, hai chao đèn trên bàn họp
  const day = (x, y, z) => tru(s, .008, H + .4 - y, thep, x, (H + .4 + y) / 2, z).castShadow = false, vangDen = sang(0xffc070, 2), chao = new T.MeshStandardMaterial({ color: DEN, side: 2, roughness: .4 });
  for (let i = 0; i < 6; i++) { const x = -6.4 + i * 2.4, y = 3.1 + (i % 3) * .2; day(x, y, -2.3); tru(s, .035, .1, thep, x, y, -2.3); const l = cau(s, .085, vangDen, x, y - .12, -2.3); l.scale.y = 1.3; l.castShadow = false; }
  for (const i of [-1, 1]) { const x = X + i * .95; day(x, 2.85, Z); khoi(s, new T.CylinderGeometry(.08, .34, .28, 28, 1, true), chao, x, 2.75, Z).castShadow = false; cau(s, .09, vangDen, x, 2.65, Z).castShadow = false; }
  gop(s);
}

/** Ánh sáng môi trường tự dựng để kim loại và da có phản chiếu nhẹ. */
export function moiTruong(ve, s) {
  const e = new T.Scene(), p = new T.PMREMGenerator(ve); e.background = new T.Color(0xb9b2a8);
  for (const [c, m, w, h, ...o] of [[0xffffff, 5, 8, 5, 0, 9, 2], [0xfff0d8, 7, 4, 6, 9, 3, 5], [0xdbe9ff, 3, 5, 6, -9, 3, 4], [0x6b5a48, 1, 16, 16, 0, -8, .01]]) { const q = new T.Mesh(new T.BoxGeometry(w, h, .2), new T.MeshBasicMaterial({ color: new T.Color(c).multiplyScalar(m) })); q.position.set(...o); q.lookAt(0, 0, 0); e.add(q); }
  const kq = p.fromScene(e, .04); s.environment = kq.texture; s.environmentIntensity = .55; p.dispose(); e.traverse(m => { m.geometry?.dispose(); m.material?.dispose(); }); return kq;
}
