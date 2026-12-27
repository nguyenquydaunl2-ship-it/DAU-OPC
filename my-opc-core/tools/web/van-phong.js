// Văn phòng ảo 3D. Vị trí nhân vật lấy từ trạng thái phiếu việc, không gọi AI.
import * as T from "./three.module.min.js";
import { trangTriTet } from "./tet.js";
import { trangTriNoel } from "./noel.js";

const VAI = { brain: ["Điều phối", 0x6b4fa3, -5.4], fp: ["Kỹ thuật PCCC", 0xc8421b, -1.9], qs: ["Khối lượng", 0x0b57a4, 1.6], check: ["Trưởng phòng", 0x13795b, 5.1] };
export const CHU = { cho_duyet: "Chờ bạn duyệt", cho_kiem: "Chờ Trưởng phòng", dang_lam: "Đang làm", cho_rfi: "Chờ RFI", moi: "Có việc mới", nghi: "Đang rảnh" };
const THU_TU = ["cho_duyet", "cho_kiem", "dang_lam", "cho_rfi", "moi"];

/** Mỗi vai một trạng thái: việc cần chủ OPC chú ý nhất được ưu tiên. */
export function trangThai(duAn) {
  const kq = {};
  for (const k of Object.keys(VAI)) {
    const viec = duAn.flatMap(d => d.phieu.filter(p => p.owner === k && p.trang_thai !== "xong" && !p._khoa).map(p => ({ ...p, du_an: d.ma })));
    const nay = p => p.trang_thai === "cho_duyet" && p._cho_kiem ? "cho_kiem" : p.trang_thai;
    kq[k] = { viec, tt: THU_TU.find(t => viec.some(p => nay(p) === t)) ?? "nghi" };
  }
  return kq;
}

const vatLieu = new Map();
const mau = c => { if (!vatLieu.has(c)) vatLieu.set(c, new T.MeshLambertMaterial({ color: c })); return vatLieu.get(c); };
function khoi(cha, hinh, c, x, y, z) {
  const m = new T.Mesh(hinh, typeof c === "number" ? mau(c) : c);
  m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; cha.add(m); return m;
}
const hop = (cha, w, h, d, c, x, y, z) => khoi(cha, new T.BoxGeometry(w, h, d), c, x, y, z);
const tru = (cha, r, h, c, x, y, z, r2 = r) => khoi(cha, new T.CylinderGeometry(r2, r, h, 20), c, x, y, z);

function bang(cha, chu, nen, w, h, x, y, z, xoay = 0) {
  const o = document.createElement("canvas"); o.width = 512; o.height = Math.round(512 * h / w);
  const g = o.getContext("2d"); g.fillStyle = nen; g.fillRect(0, 0, o.width, o.height);
  g.fillStyle = "#fff"; g.textAlign = "center"; g.textBaseline = "middle";
  const dong = chu.split("\n"), phong = n => g.font = `bold ${n}px "Segoe UI",Arial,sans-serif`; phong(100);
  phong(Math.min(o.height / (dong.length + .6), 100 * 450 / Math.max(...dong.map(s => g.measureText(s).width))));
  dong.forEach((s, i) => g.fillText(s, 256, o.height * (i + .5) / dong.length));
  const tx = new T.CanvasTexture(o); tx.colorSpace = T.SRGBColorSpace;
  const m = khoi(cha, new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ map: tx }), x, y, z); m.rotation.y = xoay; m.castShadow = false; return m;
}

function nguoi(cha, c, mauMu = c) {
  const n = new T.Group(), da = 0xf0c49c;
  n.chan = [-.13, .13].map(x => { const k = new T.Group(); k.position.set(x, .62, 0); hop(k, .19, .62, .22, 0x26384a, 0, -.31, 0); n.add(k); return k; });
  hop(n, .54, .66, .32, c, 0, .95, 0);
  for (const y of [.8, 1.02]) hop(n, .56, .055, .34, 0xe9edc9, 0, y, 0);
  for (const x of [-.15, .15]) hop(n, .06, .5, .34, 0xe9edc9, x, 1.02, 0);
  hop(n, .13, .17, .02, 0xffffff, .02, .92, .18); hop(n, .13, .05, .022, 0x0b57a4, .02, .98, .18);
  n.tay = [-.35, .35].map(x => { const k = new T.Group(); k.position.set(x, 1.22, 0); hop(k, .15, .56, .17, c, 0, -.25, 0); hop(k, .13, .12, .14, da, 0, -.58, 0); n.add(k); return k; });
  khoi(n, new T.SphereGeometry(.25, 20, 16), da, 0, 1.55, 0);
  const mu = khoi(n, new T.SphereGeometry(.29, 20, 10, 0, 7, 0, 1.5), mauMu, 0, 1.6, 0); mu.scale.y = .9; tru(n, .36, .04, mauMu, 0, 1.62, .05); hop(n, .07, .05, .5, mauMu, 0, 1.86, 0);
  for (const x of [-.09, .09]) khoi(n, new T.SphereGeometry(.032, 8, 8), 0x16222f, x, 1.54, .235);
  cha.add(n); return n;
}

/** Mặt phẳng có hình tự vẽ bằng canvas, không cần tệp ảnh. */
function tranh(cha, w, h, x, y, z, ham, xoay = 0) {
  const o = document.createElement("canvas"); o.width = 640; o.height = Math.round(640 * h / w); ham(o.getContext("2d"), o.width, o.height);
  const tx = new T.CanvasTexture(o); tx.colorSpace = T.SRGBColorSpace; tx.anisotropy = 4;
  const m = khoi(cha, new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ map: tx }), x, y, z); m.rotation.y = xoay; m.castShadow = false; return m;
}
const net = (g, mau, day, ...d) => { g.strokeStyle = mau; g.lineWidth = day; g.beginPath(); d.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.stroke(); };

/** Mặt bằng minh họa: trục, tường, ống nhánh, đầu phun hoặc đầu báo. */
const matBang = (toi, kieu = "spk") => (g, w, h) => {
  const nen = toi ? "#12202e" : "#fbfcfd", tuong = toi ? "#e8eef4" : "#22303d", mo = toi ? "#35506a" : "#b9c6d2", ong = kieu === "spk" ? "#e2482a" : kieu === "bc" ? "#e0a21b" : "#2f9e6e";
  g.fillStyle = nen; g.fillRect(0, 0, w, h); const l = w * .07, t = h * .13, r = w * .8, b = h * .87;
  for (let i = 0; i <= 5; i++) { const x = l + (r - l) * i / 5; g.setLineDash([12, 6]); net(g, mo, 1.5, [x, t - 26], [x, b + 14]); g.setLineDash([]); g.strokeStyle = mo; g.beginPath(); g.arc(x, t - 34, 11, 0, 7); g.stroke(); }
  g.strokeStyle = tuong; g.lineWidth = 6; g.strokeRect(l, t, r - l, b - t); g.lineWidth = 4;
  net(g, tuong, 4, [l + (r - l) * .62, t], [l + (r - l) * .62, t + (b - t) * .42], [r, t + (b - t) * .42]); net(g, tuong, 4, [l, t + (b - t) * .7], [l + (r - l) * .25, t + (b - t) * .7], [l + (r - l) * .25, b]);
  net(g, ong, 5, [l + 14, (t + b) / 2], [r - 14, (t + b) / 2]);
  for (let i = 0; i < 7; i++) { const x = l + (r - l) * (i + .6) / 7.2; net(g, ong, 2.5, [x, t + 18], [x, b - 18]); for (let k = 0; k < 4; k++) { const y = t + (b - t) * (k + .5) / 4; g.fillStyle = nen; g.strokeStyle = ong; g.lineWidth = 3; g.beginPath(); kieu === "bc" ? g.rect(x - 7, y - 7, 14, 14) : g.arc(x, y, 7, 0, 7); g.fill(); g.stroke(); } }
  g.strokeStyle = tuong; g.lineWidth = 2.5; g.strokeRect(6, 6, w - 12, h - 12); g.strokeRect(w * .84, 6, w * .16 - 6, h - 12);
  for (let i = 1; i < 9; i++) net(g, mo, 2, [w * .84, h * i / 9], [w - 6, h * i / 9]);
  g.fillStyle = ong; g.fillRect(w * .86, h * .8, w * .1, h * .06);
};
function bangTinh(g, w, h) {
  g.fillStyle = "#fff"; g.fillRect(0, 0, w, h); g.fillStyle = "#1d7a4d"; g.fillRect(0, 0, w, h * .12); g.fillStyle = "#dfe9f3"; g.fillRect(0, h * .12, w, h * .1);
  for (let i = 2; i < 11; i++) { net(g, "#c9d3dc", 2, [0, h * i / 10.5], [w, h * i / 10.5]); for (let k = 0; k < 5; k++) { g.fillStyle = k === 4 && i % 3 === 0 ? "#c8421b" : "#8494a3"; g.fillRect(w * (k * .19 + .03), h * (i + .32) / 10.5, w * (k === 1 ? .15 : .08 + (i * k % 3) * .02), h * .03); } }
}
function bieuDo(g, w, h) {
  g.fillStyle = "#0d2438"; g.fillRect(0, 0, w, h); const c = ["#35c08a", "#4b9be0", "#f0a53c", "#e2482a"];
  for (let i = 0; i < 6; i++) { g.fillStyle = c[i % 4]; const k = h * (.25 + (i * 37 % 50) / 100); g.fillRect(w * (.07 + i * .085), h * .88 - k, w * .055, k); }
  for (let i = 0; i < 5; i++) { g.fillStyle = "#29496a"; g.fillRect(w * .64, h * (.14 + i * .16), w * .3, h * .1); g.fillStyle = c[i % 4]; g.fillRect(w * .64, h * (.14 + i * .16), w * (.1 + i * 23 % 19 / 100), h * .1); }
}
function tienDo(g, w, h) {
  g.fillStyle = "#fff"; g.fillRect(0, 0, w, h); g.fillStyle = "#06233f"; g.fillRect(0, 0, w, h * .17); g.fillStyle = "#fff"; g.font = `bold ${h * .11}px "Segoe UI",Arial,sans-serif`; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("TIẾN ĐỘ", w / 2, h * .09);
  for (let i = 0; i < 9; i++) net(g, "#d8dee6", 2, [w * (.26 + i * .09), h * .17], [w * (.26 + i * .09), h]);
  [[0, 3], [1, 3], [2.4, 2.6], [3.2, 3], [4.6, 2.4], [5.8, 2]].forEach(([a, d], i) => { const y = h * (.23 + i * .125); g.fillStyle = "#8494a3"; g.fillRect(w * .03, y + h * .02, w * .17, h * .035); g.fillStyle = ["#0b57a4", "#c8421b", "#13795b", "#e0a21b"][i % 4]; g.fillRect(w * (.26 + a * .09), y, w * d * .09, h * .075); });
  net(g, "#e2482a", 4, [w * .6, h * .17], [w * .6, h]);
}
function thanhPho(g, w, h) {
  const n = g.createLinearGradient(0, 0, 0, h); n.addColorStop(0, "#8fc1ea"); n.addColorStop(1, "#e6f2fb"); g.fillStyle = n; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 11; i++) { const k = h * (.25 + (i * 47 % 45) / 100), x = w * i / 10.4; g.fillStyle = i % 2 ? "#7f9cb8" : "#9bb4cb"; g.fillRect(x, h - k, w * .085, k); g.fillStyle = "#dbe8f4"; for (let y = h - k + 12; y < h - 8; y += 20) for (let q = 0; q < 3; q++) g.fillRect(x + 7 + q * 16, y, 8, 9); }
  net(g, "#e0a21b", 6, [w * .3, h], [w * .3, h * .16], [w * .12, h * .16]); net(g, "#e0a21b", 6, [w * .3, h * .16], [w * .62, h * .16]); net(g, "#e0a21b", 3, [w * .55, h * .16], [w * .55, h * .4]);
}
function thamO(g, w, h) { const n = 10, a = w / n; for (let i = 0; i < n; i++) for (let k = 0; k * a < h; k++) { g.fillStyle = (i + k) % 2 ? "#566b80" : "#5d7389"; g.fillRect(i * a, k * a, a, a); } }

function manHinh(b, x, z, w, ham, xoay = 0) {
  const m = new T.Group(); m.position.set(x, 0, z); m.rotation.y = xoay; b.add(m);
  hop(m, w, .56, .05, 0x141d26, 0, 1.4, 0); hop(m, .07, .24, .07, 0x5a6876, 0, 1.05, -.05); hop(m, .34, .025, .2, 0x5a6876, 0, .975, -.03); tranh(m, w - .06, .49, 0, 1.41, .028, ham);
}
/** Vân gỗ sồi vẽ bằng canvas; dùng chung một lần cho mỗi văn phòng. */
function vanGo(mau = ["#b9814a", "#c28b53", "#b27a43", "#bd864e"], lap = null) {
  const o = document.createElement("canvas"); o.width = 1024; o.height = 512; const c = o.getContext("2d"); let hat = 7; const r = () => (hat = (hat * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 4; i++) {
    const y = i * 128; c.save(); c.beginPath(); c.rect(0, y, 1024, 128); c.clip(); c.fillStyle = mau[i]; c.fillRect(0, y, 1024, 128);
    const tam = r() * 1024, lech = y + 30 + r() * 68;
    for (let k = 0; k < 34; k++) { const d = (k - 17) * 6; c.strokeStyle = `rgba(${k % 3 ? "92,52,20" : "235,190,130"},${.12 + r() * .24})`; c.lineWidth = .8 + r() * 2.2; c.beginPath(); for (let x = 0; x <= 1024; x += 16) c.lineTo(x, lech + d + Math.sign(d || 1) * 16 * Math.exp(-(((x - tam) / 150) ** 2)) + Math.sin(x * .008 + k * .3) * 3); c.stroke(); }
    c.restore(); c.fillStyle = "rgba(70,38,14,.55)"; c.fillRect(0, y, 1024, lap ? 4 : 2); if (lap) c.fillRect((i * 397 + 90) % 1024, y, 4, 128);
  }
  const t = new T.CanvasTexture(o); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; if (lap) { t.wrapS = t.wrapT = T.RepeatWrapping; t.repeat.set(...lap); } return new T.MeshLambertMaterial({ map: t });
}
let go = null;
/** Bàn kỹ sư: hai màn hình, máy trạm, cuộn bản vẽ. Người ngồi phía +z. */
function ban(cha, x, z, c, ham1, ham2, rong = 2.7) {
  const b = new T.Group(); b.position.set(x, 0, z); cha.add(b);
  hop(b, rong, .08, 1.15, go, 0, .92, 0); hop(b, rong, .1, .05, c, 0, .86, .55);
  for (const i of [-1, 1]) { hop(b, .07, .88, .07, 0x33475b, i * (rong / 2 - .1), .44, .45); hop(b, .07, .88, .07, 0x33475b, i * (rong / 2 - .1), .44, -.45); }
  manHinh(b, -.54, -.28, 1.02, ham1, .14); manHinh(b, .54, -.28, 1.02, ham2, -.14);
  hop(b, .58, .03, .19, 0x26313c, -.05, .975, .22); hop(b, .1, .035, .15, 0x26313c, .4, .975, .22);
  hop(b, .24, .56, .52, 0x1c2732, rong / 2 - .32, .3, -.1); hop(b, .02, .3, .02, 0x4b9be0, rong / 2 - .32, .34, .17);
  for (let i = 0; i < 3; i++) { const r = tru(b, .045, .7, [0xffffff, 0xf4f1e6, 0xdfeaf5][i], -rong / 2 + .2 + i * .1, .99, -.1); r.rotation.x = Math.PI / 2; }
  tru(b, .055, .13, c, rong / 2 - .25, 1.02, .3);
  hop(b, .56, .09, .54, 0x26313c, 0, .55, .98); hop(b, .54, .66, .08, 0x26313c, 0, .98, 1.27); tru(b, .04, .5, 0x8b98a5, 0, .28, .98); for (let i = 0; i < 5; i++) { const q = hop(b, .05, .04, .32, 0x5a6876, Math.sin(i * 1.257) * .15, .06, .98 + Math.cos(i * 1.257) * .15); q.rotation.y = i * 1.257; }
  return b;
}
/** Cụm bơm chữa cháy thu nhỏ trên bệ trưng bày. */
function cumBom(s, x, z) {
  const b = new T.Group(); b.position.set(x, 0, z); s.add(b); const d = 0xc8421b, tr = Math.PI / 2;
  hop(b, 1.7, .5, 1.15, 0xf4f6f9, 0, .25, 0); hop(b, 1.72, .05, 1.17, 0x33475b, 0, .52, 0); bang(b, "CỤM BƠM CHỮA CHÁY", "#06233f", 1.4, .2, 0, .3, .585);
  for (const k of [-.28, .28]) { hop(b, 1.25, .06, .3, 0x33475b, -.05, .58, k); tru(b, .13, .5, 0x2f6ea5, -.35, .77, k).rotation.z = tr; for (let i = 0; i < 4; i++) tru(b, .145, .025, 0x255a88, -.52 + i * .11, .77, k).rotation.z = tr; tru(b, .15, .14, d, .1, .77, k).rotation.z = tr; tru(b, .055, .36, d, .1, 1, k); tru(b, .09, .03, d, .1, 1.05, k); const v = khoi(b, new T.TorusGeometry(.08, .016, 8, 20), 0xe0a21b, .1, 1.1, k + .12); v.rotation.x = 0; }
  tru(b, .07, .95, d, .1, 1.2, 0).rotation.x = tr; tru(b, .07, .6, d, .1, 1.2, -.4); tru(b, .06, .03, 0xffffff, .1, 1.32, .3); hop(b, .3, .62, .26, 0xb8321a, .62, .86, 0); hop(b, .2, .12, .02, 0x9fe0c0, .62, 1.02, .14);
}
function mayIn(s, x, z) {
  const b = new T.Group(); b.position.set(x, 0, z); s.add(b);
  for (const i of [-.75, .75]) { hop(b, .08, .75, .08, 0x5a6876, i, .38, 0); hop(b, .1, .06, .8, 0x5a6876, i, .06, 0); }
  hop(b, 1.95, .34, .55, 0xf4f6f9, 0, .95, 0); hop(b, 1.97, .08, .5, 0x26313c, 0, 1.14, -.02); hop(b, .3, .14, .06, 0x0b57a4, .74, 1.17, .22); tru(b, .1, 1.6, 0xffffff, 0, 1.24, -.16).rotation.z = Math.PI / 2;
  const g = tranh(b, 1.45, 1, -.08, .58, .43, matBang(false)); g.rotation.x = -.28;
}
/** Bàn duyệt bản vẽ A0. */
function banDuyet(s, x, z) {
  const b = new T.Group(); b.position.set(x, 0, z); s.add(b); hop(b, 2.9, .09, 1.7, 0x33475b, 0, .93, 0); hop(b, 2.82, .02, 1.62, 0xf4f6f9, 0, .985, 0);
  for (const i of [-1, 1]) hop(b, .12, .9, 1.4, 0x5a6876, i * 1.2, .45, 0); hop(b, 2.3, .06, 1.2, 0x8b98a5, 0, .25, 0);
  const a = tranh(b, 1.75, 1.2, -.35, 1.002, .02, matBang(false)); a.rotation.x = -Math.PI / 2; const k = tranh(b, 1.1, .76, .72, 1.006, -.28, matBang(false, "bc")); k.rotation.set(-Math.PI / 2, 0, -.18);
  for (let i = 0; i < 4; i++) { const r = tru(b, .055, 1.1, [0xffffff, 0xdfeaf5, 0xf4f1e6, 0xffffff][i], -.6 + i * .12, .33, .1); r.rotation.x = Math.PI / 2; }
  const mu = khoi(b, new T.SphereGeometry(.17, 18, 10, 0, 7, 0, 1.57), 0xe0a21b, 1.08, 1, .48); mu.castShadow = true; tru(b, .21, .02, 0xe0a21b, 1.08, 1, .5); hop(b, .7, .015, .05, 0xe0a21b, .5, 1.01, .5); tru(b, .05, .12, 0xc8421b, -1.28, 1.05, -.6);
}
function cay(s, x, z) { tru(s, .22, .5, 0x33475b, x, .25, z, .28); for (let i = 0; i < 7; i++) { const l = khoi(s, new T.SphereGeometry(.2, 10, 8), i % 2 ? 0x3c8a5c : 0x2f7650, x + Math.sin(i * 2.4) * .2, .72 + i * .12, z + Math.cos(i * 2.4) * .2); l.scale.set(.8, 1.5, .8); } }

function phong(s) {
  const T2 = Math.PI / 2;
  hop(s, 17.2, .3, 12.2, 0x33475b, 0, -.16, 0); hop(s, 17, .02, 12, vanGo(["#d8b98d", "#d2b184", "#dcbf95", "#cfad7f"], [4, 8]), 0, 0, 0); // sàn gỗ sáng hơn mặt bàn
  hop(s, 17.2, 3.6, .2, 0xf1f4f7, 0, 1.8, -6.1); hop(s, .2, 3.6, 12, 0xe3e8ee, -8.6, 1.8, 0); hop(s, 17, .16, .05, 0x33475b, 0, .1, -5.98); hop(s, .05, .16, 12, 0x33475b, -8.48, .1, 0);
  hop(s, 5.4, 3.6, .04, 0x0b3a68, -1.9, 1.8, -5.98);
  const th = tranh(s, 14.6, 3.7, .1, .02, -3.75, thamO); th.rotation.x = -T2; th.receiveShadow = true;

  // Tường chính: màn hình điều phối, tên công ty, cửa sổ, bảng tiến độ
  hop(s, 3.3, 1.9, .1, 0x141d26, -6.4, 2.05, -5.94); tranh(s, 3.16, 1.76, -6.4, 2.05, -5.88, matBang(true));
  bang(s, "DAU-OPC", "#0b3a68", 3.6, .8, -1.9, 2.6, -5.94); bang(s, "KỸ THUẬT PCCC & QS", "#0b3a68", 3.6, .34, -1.9, 2.02, -5.94);
  hop(s, 2.9, 1.95, .08, 0x33475b, 2.4, 2.05, -5.96); tranh(s, 2.76, 1.8, 2.4, 2.05, -5.91, thanhPho); hop(s, .05, 1.8, .05, 0x33475b, 2.4, 2.05, -5.89); hop(s, 2.76, .05, .05, 0x33475b, 2.4, 1.75, -5.89);
  hop(s, 1.95, 1.45, .06, 0x8b98a5, 5.05, 2.1, -5.96); tranh(s, 1.85, 1.35, 5.05, 2.1, -5.92, tienDo);

  // Hệ PCCC thật của văn phòng
  tru(s, .07, 16.6, 0xc8421b, 0, 3.38, -5.7).rotation.z = T2; tru(s, .09, 3.4, 0xc8421b, 8.1, 1.7, -5.7); for (const y of [.8, 2.6]) tru(s, .13, .05, 0xa53212, 8.1, y, -5.7); khoi(s, new T.TorusGeometry(.13, .025, 8, 20), 0xe0a21b, 8.1, 1.5, -5.5);
  for (let x = -7; x < 8; x += 2.8) { tru(s, .035, .2, 0xc8421b, x, 3.24, -5.7); tru(s, .11, .03, 0xd9a441, x, 3.12, -5.7); }
  hop(s, .85, 1.15, .28, 0xb8321a, 7.2, 1.2, -5.84); bang(s, "HỌNG\nNƯỚC", "#8f2412", .66, .48, 7.2, 1.35, -5.69);
  for (const x of [6.25, 6.55]) { tru(s, .11, .52, 0xc8421b, x, .3, -5.75); tru(s, .05, .12, 0x16222f, x, .62, -5.75); }
  hop(s, .5, .62, .14, 0xd9dee3, 6.45, 1.95, -5.9); hop(s, .34, .14, .02, 0x9fe0c0, 6.45, 2.1, -5.82); for (let i = 0; i < 3; i++) hop(s, .05, .05, .02, [0x35c08a, 0xe0a21b, 0xe2482a][i], 6.33 + i * .12, 1.88, -5.82);
  bang(s, "EXIT", "#13795b", 1.1, .4, -8.47, 2.75, 3.7, T2); hop(s, .06, 2.3, 1.2, 0x7f95aa, -8.47, 1.15, 3.7); hop(s, .08, .5, .8, 0xbfe0f2, -8.45, 1.65, 3.7); hop(s, .1, .05, .3, 0x33475b, -8.42, 1.05, 3.4);
  // Ống gió tôn mạ kẽm và máng cáp dọc tường trái
  hop(s, .62, .42, 11.8, 0xb9c3cc, -8.12, 3.36, 0); for (let z = -5.4; z < 6; z += 1.35) hop(s, .67, .47, .05, 0x9aa6b1, -8.12, 3.36, z); for (const z of [-2.2, 1.2]) hop(s, .06, .22, .5, 0x5a6876, -7.79, 3.36, z);
  // Tủ hồ sơ, tiêu chuẩn
  for (let i = 0; i < 2; i++) { const z = -3.75 + i * 1.72; hop(s, .55, 2.3, 1.66, 0x5a6876, -8.18, 1.15, z); for (let t = 0; t < 4; t++) { hop(s, .5, .04, 1.58, 0xe3e8ee, -8.1, .16 + t * .55, z); for (let k = 0; k < 9; k++) hop(s, .12, .4, .13, [0x0b57a4, 0xf4f6f9, 0xc8421b, 0x13795b, 0xf4f6f9, 0xe0a21b][(t * 2 + k + i) % 6], -7.93, .4 + t * .55, z - .68 + k * .17); } for (let k = 0; k < 4; k++) tru(s, .06, .85, 0xf4f1e6, -8.2, 2.38, z - .5 + k * .16).rotation.z = T2; }
  bang(s, "TIÊU CHUẨN · HỒ SƠ", "#33475b", 2.6, .34, -8.47, 2.88, -2.9, T2);
  hop(s, .08, 1.6, 2.7, 0x8b98a5, -8.42, 1.75, .55); bang(s, "BẢNG RFI", "#9a5b00", 2.5, .4, -8.36, 2.32, .55, T2); hop(s, .02, 1.05, 2.5, 0xffffff, -8.37, 1.55, .55);
  for (let i = 0; i < 12; i++) hop(s, .02, .26, .3, [0xffe08a, 0xffb4a2, 0xbfe3c8, 0xbcd9f5][i * 7 % 4], -8.35, 1.86 - (i % 3) * .32, -.45 + Math.floor(i / 3) * .62);
  // Móc treo mũ bảo hộ
  hop(s, .06, .12, 1, 0xdcc3a0, -8.44, 1.95, 2.55); [0xffffff, 0xe0a21b, 0xc8421b].forEach((m, i) => { const k = khoi(s, new T.SphereGeometry(.15, 16, 10, 0, 7, 0, 1.57), m, -8.36, 1.82, 2.22 + i * .33); k.rotation.z = -T2; });
  // Phong cách mở: không vách ngăn, chỉ có bồn cây thấp giữa các bàn
  for (const x of [-3.65, -.15, 3.35]) { hop(s, .34, .42, 1.3, go, x, .21, -4.5); for (let i = 0; i < 5; i++) { const l = khoi(s, new T.SphereGeometry(.15, 10, 8), i % 2 ? 0x3c8a5c : 0x2f7650, x + (i % 2 ? .05 : -.05), .56 + (i % 3) * .05, -4.98 + i * .24); l.scale.set(.8, 1.25, .8); } }

  // Góc trao đổi
  hop(s, 4.4, .02, 2.7, 0xc9d6cf, -5.2, .012, 4.2); hop(s, 3.6, .42, .85, 0x3d566e, -5.2, .3, 5.2); hop(s, 3.6, .66, .2, 0x33485d, -5.2, .7, 5.65); for (const i of [-1, 1]) hop(s, .2, .55, .95, 0x33485d, -5.2 + i * 1.85, .4, 5.25);
  hop(s, 1.5, .05, .7, go, -5.2, .45, 3.7); for (const i of [-1, 1]) hop(s, .05, .43, .6, 0x33475b, -5.2 + i * .65, .22, 3.7); const tap = tranh(s, .5, .36, -5.4, .485, 3.7, matBang(false)); tap.rotation.x = -T2; tru(s, .05, .1, 0xffffff, -4.8, .52, 3.75);
  banDuyet(s, -.75, 4.05); mayIn(s, 7.15, -1.35); cumBom(s, 7.35, .75); cay(s, -7.8, 5.35); cay(s, 7.9, 5.4); cay(s, 8, -2.7);

  // Khu chủ OPC
  hop(s, 5.5, .02, 4.1, 0x4a5f74, 4.65, .013, 3.5); 
  ban(s, 4.6, 3.35, 0xe0a21b, bieuDo, matBang(true), 3.1); const ten = bang(s, "CHỦ OPC", "#06233f", 1.9, .42, 6, .03, 5.25); ten.rotation.x = -T2;
}

export function moVanPhong(khung, chon, kieu = "khong") {
  const ve = new T.WebGLRenderer({ antialias: true }); ve.setPixelRatio(Math.min(devicePixelRatio, 2)); ve.shadowMap.enabled = true; ve.shadowMap.type = T.PCFSoftShadowMap;
  ve.domElement.setAttribute("aria-hidden", "true"); khung.append(ve.domElement);
  const s = new T.Scene(); s.background = new T.Color(0xd3dde7);
  s.add(new T.HemisphereLight(0xffffff, 0xa9b6c4, 2.1)); const den = new T.DirectionalLight(0xfff4e2, 1.9); den.position.set(7, 13, 9); den.castShadow = true;
  den.shadow.mapSize.set(2048, 2048); Object.assign(den.shadow.camera, { left: -12, right: 12, top: 12, bottom: -12 }); den.shadow.bias = -.0006; s.add(den); go = vanGo(); phong(s);
  const mayQuay = new T.PerspectiveCamera(36, 1, .1, 100), goc = { a: .52, b: .68, r: 24.5 }, dung = matchMedia("(prefers-reduced-motion: reduce)").matches;

  const chu = nguoi(s, 0x1f3a57, 0xffffff); chu.position.set(4.6, -.06, 4.33); chu.rotation.y = Math.PI; chu.chan.forEach(k => k.rotation.x = -1.45); chu.tay.forEach(k => k.rotation.x = -.9);
  const nv = {};
  Object.entries(VAI).forEach(([k, [ten, c, x]], i) => {
    const mh = { brain: [bieuDo, bangTinh], fp: [matBang(true), matBang(true, "bc")], qs: [bangTinh, matBang(true)], check: [matBang(false), bangTinh] }[k];
    ban(s, x, -4.3, c, ...mh); const n = nguoi(s, c, k === "check" ? 0xffffff : c), nh = document.createElement("button");
    nh.className = "nhan-nv"; nh.onclick = () => chon(k); khung.append(nh);
    // Mỗi điểm: x, z, hướng nhìn
    nv[k] = { n, nh, ten, i, cho: { ban: [x, -3.32, Math.PI], kiem: [6.3 - i * 1.3, -.6, Math.PI], duyet: [2.8 + i * 1.2, 1.9, 0], rfi: [-7.2, -.5 + i * .75, -Math.PI / 2], nghi: [-6.5 + i * .87, 5.05, Math.PI] }, dau: true };
  });
  // Mỗi kiểu trang trí chỉ dựng khi được chọn lần đầu.
  const TAO = { tet: trangTriTet, noel: trangTriNoel }, daDung = {}; let nay = null;
  const trangTri = k => { if (TAO[k] && !daDung[k]) daDung[k] = TAO[k](s, { hop, tru, khoi, tranh, nguoi: [chu, ...Object.values(nv).map(v => v.n)] }); for (const [x, d] of Object.entries(daDung)) d.bat(x === k); nay = daDung[k]; };
  trangTri(kieu);
  const NOI = { cho_duyet: "duyet", cho_kiem: "kiem", dang_lam: "ban", moi: "ban", cho_rfi: "rfi", nghi: "nghi" };
  function capNhat(tt) {
    for (const [k, v] of Object.entries(nv)) {
      v.tt = tt[k].tt; v.dich = v.cho[NOI[v.tt]];
      if (v.dau || dung) { v.n.position.set(v.dich[0], 0, v.dich[1]); v.n.rotation.y = v.dich[2]; v.dau = false; }
      v.nh.dataset.tt = v.tt; v.nh.replaceChildren(Object.assign(document.createElement("b"), { textContent: v.ten }), `${CHU[v.tt]}${tt[k].viec.length ? ` · ${tt[k].viec.length} việc` : ""}`);
    }
  }

  let keo = null; const o = ve.domElement;
  o.onpointerdown = e => { keo = [e.clientX, e.clientY]; o.setPointerCapture(e.pointerId); };
  o.onpointermove = e => { if (!keo) return; goc.a = T.MathUtils.clamp(goc.a - (e.clientX - keo[0]) * .005, -.15, 1.35); goc.b = T.MathUtils.clamp(goc.b + (e.clientY - keo[1]) * .004, .25, 1.3); keo = [e.clientX, e.clientY]; };
  o.onpointerup = o.onpointercancel = () => keo = null;
  o.addEventListener("wheel", e => { e.preventDefault(); goc.r = T.MathUtils.clamp(goc.r + e.deltaY * .012, 11, 30); }, { passive: false });

  const p = new T.Vector3(); let truoc = 0;
  function khungHinh(ms) {
    if (!khung.isConnected) { ve.setAnimationLoop(null); s.traverse(m => { m.geometry?.dispose(); m.material?.map?.dispose(); m.material?.dispose(); }); ve.dispose(); return; }
    const t = ms / 1000, dt = Math.min(t - truoc, .1), w = khung.clientWidth, h = khung.clientHeight; truoc = t;
    if (o.clientWidth !== w || o.clientHeight !== h) { ve.setSize(w, h); mayQuay.aspect = w / h; mayQuay.updateProjectionMatrix(); }
    const r = goc.r * Math.max(1, 1.45 / mayQuay.aspect);
    mayQuay.position.set(Math.sin(goc.a) * Math.cos(goc.b) * r, Math.sin(goc.b) * r, Math.cos(goc.a) * Math.cos(goc.b) * r); mayQuay.lookAt(.1, 0, 1.15);
    for (const v of Object.values(nv)) {
      if (!v.dich) continue;
      const n = v.n, dx = v.dich[0] - n.position.x, dz = v.dich[1] - n.position.z, xa = Math.hypot(dx, dz), di = xa > .04, buoc = Math.min(xa, dt * 2.4), nhip = dung ? 0 : t * 9 + v.i;
      if (di) { n.position.x += dx / xa * buoc; n.position.z += dz / xa * buoc; n.rotation.y = Math.atan2(dx, dz); } else n.rotation.y = v.dich[2];
      const ngoi = !di && (NOI[v.tt] === "ban" || v.tt === "nghi");
      n.position.y = ngoi ? -.06 : 0;
      n.chan.forEach((k, i) => k.rotation.x = di ? Math.sin(nhip + i * Math.PI) * .6 : ngoi ? -1.45 : 0);
      n.tay.forEach((k, i) => k.rotation.x = di ? -Math.sin(nhip + i * Math.PI) * .6 : v.tt === "dang_lam" ? -1.15 + Math.sin(nhip * 1.6 + i * 2) * .09 : v.tt === "cho_duyet" && i ? -2.7 + Math.sin(nhip * .4) * .15 : ngoi ? -.5 : 0);
      p.set(n.position.x, 2.25, n.position.z).project(mayQuay); v.nh.style.transform = `translate(-50%,-100%) translate(${(p.x + 1) / 2 * w}px,${(1 - p.y) / 2 * h}px)`;
    }
    if (nay && !dung) nay.bay(t);
    ve.render(s, mayQuay);
  }
  ve.setAnimationLoop(khungHinh);
  return { capNhat, trangTri };
}
