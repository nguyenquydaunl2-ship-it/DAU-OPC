// Sân homestay quanh nhà cho Văn phòng 3D: hàng rào, cổng, chòi lá, võng, hồ vịt, vườn rau và vật nuôi.
// Mọi hình tự dựng bằng mã, không tải mô hình hay ảnh ngoài.
import * as T from "./three.module.min.js";
import { go, hop, khoi, tru, vl } from "./loft.js";

const T2 = Math.PI / 2, RAO = { x0: -16.6, x1: 14.8, z0: -10.4, z1: 12.7 }, CONG = -.2;
const cau = (c, r, m, x, y, z, a = 1, b = 1, d = 1) => { const q = khoi(c, new T.SphereGeometry(r, 28, 20), m, x, y, z); q.scale.set(a, b, d); return q; };
const nang = (c, r, d, m, x, y, z, rx = 0, rz = 0) => { const q = khoi(c, new T.CapsuleGeometry(r, d, 8, 20), m, x, y, z); q.rotation.set(rx, 0, rz); return q; };
const non = (c, r, h, m, x, y, z, rx = 0, rz = 0) => { const q = khoi(c, new T.ConeGeometry(r, h, 18), m, x, y, z); q.rotation.set(rx, 0, rz); return q; };

export function dungHomestay(canh, gop, y0) {
  const g = new T.Group(), dong = [], rac = []; canh.add(g); g.position.y = y0;
  const trang = vl(0xf7f5ef, .7), goN = go(["#a87b52", "#b2855b", "#9d7049", "#ab7f56"]), tranhLa = vl(0xb8934f, 1), den = vl(0x15171a, .4), sangDen = new T.MeshStandardMaterial({ color: 0xffdc9a, emissive: 0xffb84d, emissiveIntensity: 1.6 });
  const ve = (w, h, ham) => { const o = document.createElement("canvas"); o.width = w; o.height = h; ham(o.getContext("2d"), w, h); const t = new T.CanvasTexture(o); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; rac.push(t); return t; };

  // Hàng rào gỗ trắng đầu nhọn, chừa cổng
  const nan = new T.ExtrudeGeometry(new T.Shape([[-.075, 0], [.075, 0], [.075, .92], [0, 1.05], [-.075, .92]].map(p => new T.Vector2(...p))), { depth: .035, bevelEnabled: false });
  const rao = (ax, az, bx, bz) => { const dai = Math.hypot(bx - ax, bz - az), n = Math.round(dai / .24), a = Math.atan2(-(bz - az), bx - ax), b = new T.Group(); b.position.set(ax, 0, az); b.rotation.y = a; g.add(b); for (let i = 0; i <= n; i++) khoi(b, nan.clone(), trang, dai * i / n, .06, 0); for (const y of [.36, .8]) hop(b, dai, .09, .04, trang, dai / 2, y, -.03, 0); const k = Math.round(dai / 2.6); for (let i = 0; i <= k; i++) { hop(b, .13, 1.25, .13, trang, dai * i / k, .6, -.08, .015); cau(b, .085, trang, dai * i / k, 1.28, -.08); } };
  const { x0, x1, z0, z1 } = RAO; rao(x0, z1, CONG - 1.75, z1); rao(CONG + 1.75, z1, x1, z1); rao(x1, z1, x1, z0); rao(x1, z0, x0, z0); rao(x0, z0, x0, z1);
  for (const i of [-1, 1]) { hop(g, .26, 3.1, .26, goN, CONG + i * 1.6, 1.5, z1, .02); cau(g, .13, sangDen, CONG + i * 1.6, 3.2, z1); hop(g, 1.35, .95, .06, trang, CONG + i * 1.95, .6, z1 + .72, .01).rotation.y = i * 1.25; }
  hop(g, 4.1, .2, .3, goN, CONG, 2.98, z1, .03); hop(g, 3, .72, .1, goN, CONG, 2.45, z1, .04);
  const bien = khoi(g, new T.PlaneGeometry(2.86, .62), new T.MeshStandardMaterial({ roughness: .7, map: ve(1024, 222, (c, w, h) => { c.fillStyle = "#1f5c6e"; c.fillRect(0, 0, w, h); c.strokeStyle = "#f3e6c8"; c.lineWidth = 7; c.strokeRect(12, 12, w - 24, h - 24); c.fillStyle = "#fff7e2"; c.textAlign = "center"; c.textBaseline = "middle"; c.font = 'bold 92px "Segoe UI",Arial,sans-serif'; c.fillText("DAU-OPC HOMESTAY", w / 2, h * .53, w * .9); }) }), CONG, 2.45, z1 + .06); bien.castShadow = false;

  // Đèn dây từ hiên ra cổng
  const day = (a, b, vong, n) => { const c = new T.CatmullRomCurve3(Array.from({ length: 13 }, (_, i) => { const t = i / 12; return new T.Vector3().lerpVectors(a, b, t).add(new T.Vector3(0, -vong * 4 * t * (1 - t), 0)); })); khoi(g, new T.TubeGeometry(c, 30, .012, 5), den, 0, 0, 0); for (let i = 1; i < n; i++) { const p = c.getPointAt(i / n); cau(g, .06, sangDen, p.x, p.y - .06, p.z).castShadow = false; } };
  const V = (x, y, z) => new T.Vector3(x, y, z); day(V(-1.8, 2.8, 7.5), V(CONG - 1.6, 3.05, z1), .5, 11); day(V(1.4, 2.8, 7.5), V(CONG + 1.6, 3.05, z1), .5, 11);
  for (const [x, z] of [[5.2, z1 - .15], [10.4, z1 - .15], [-6, z1 - .15], [-11.4, z1 - .15]]) tru(g, .05, 3, goN, x, 1.5, z); day(V(CONG + 1.6, 3.05, z1), V(5.2, 3, z1 - .15), .45, 9); day(V(5.2, 3, z1 - .15), V(10.4, 3, z1 - .15), .45, 9); day(V(CONG - 1.6, 3.05, z1), V(-6, 3, z1 - .15), .45, 9); day(V(-6, 3, z1 - .15), V(-11.4, 3, z1 - .15), .45, 9);

  // Chòi lá có bàn nhỏ
  { const X = 11.9, Z = -2.2; for (let i = 0; i < 4; i++) tru(g, .08, 2.5, goN, X + (i < 2 ? -1 : 1) * 1.15, 1.25, Z + (i % 2 ? -1 : 1) * 1.15); tru(g, 1.75, .12, goN, X, .06, Z); for (let i = 0; i < 4; i++) { const m = khoi(g, new T.ConeGeometry(2.25 - i * .5, .8, 40, 1, true), tranhLa, X, 2.72 + i * .36, Z); m.material.side = T.DoubleSide; for (let k = 0; k < 44; k++) { const a = k / 44 * 6.283, r = 2.2 - i * .5; non(g, .1, .34, tranhLa, X + Math.sin(a) * r, 2.3 + i * .36, Z + Math.cos(a) * r, Math.PI); } } tru(g, .5, .05, goN, X, .78, Z); tru(g, .06, .7, goN, X, .42, Z); for (const i of [-1, 1]) tru(g, .24, .45, goN, X + i * .85, .33, Z); }

  // Võng giữa cây dừa và cột
  { const a = V(-7.95, 1.75, 11.1), b = V(-4.4, 1.75, 9.3), h = new T.PlaneGeometry(1, 1, 24, 10), p = h.attributes.position, d = b.clone().sub(a), ng = V(-d.z, 0, d.x).normalize(); for (let i = 0; i < p.count; i++) { const t = p.getX(i) + .5, s = p.getY(i) * 2, u = .13 + t * .74, r = Math.sin(Math.PI * t) ** .6; const q = a.clone().addScaledVector(d, u).addScaledVector(ng, s * .5 * r); p.setXYZ(i, q.x, 1.75 - 1.05 * Math.sin(Math.PI * u) + s * s * .2 * r, q.z); } h.computeVertexNormals();
    khoi(g, h, new T.MeshStandardMaterial({ side: T.DoubleSide, roughness: .95, map: ve(512, 128, (c, w, h2) => { ["#f3ead6", "#2f7f93", "#f3ead6", "#e2703a", "#f3ead6", "#2f7f93", "#f3ead6"].forEach((m, i) => { c.fillStyle = m; c.fillRect(0, h2 * i / 7, w, h2 / 7 + 1); }); }) }), 0, 0, 0); tru(g, .08, 2.1, goN, b.x, 1.05, b.z);
    for (const [q, u] of [[a, .13], [b, .87]]) { const e = a.clone().addScaledVector(d, u); e.y = 1.75 - 1.05 * Math.sin(Math.PI * u); khoi(g, new T.TubeGeometry(new T.LineCurve3(q, e), 1, .02, 6), goN, 0, 0, 0); } }

  // Bàn ăn ngoài trời, ván lướt, bếp lửa, chậu hoa
  hop(g, 2.2, .07, .9, goN, 4.6, .78, 9.6, .02); for (const i of [-1, 1]) { hop(g, 2.2, .06, .32, goN, 4.6, .46, 9.6 + i * .8, .02); for (const k of [-1, 1]) hop(g, .07, .95, .07, goN, 4.6 + k * .8, .4, 9.6 + i * .4, 0).rotation.x = i * -.5; } for (const x of [4, 4.6, 5.2]) { tru(g, .1, .02, 0xffffff, x, .83, 9.4); tru(g, .035, .1, 0xf2b84b, x + .15, .87, 9.75); }
  [[0xf2c230, 0x2f86b8], [0xffffff, 0xe2703a], [0x4fb3a5, 0xffffff]].forEach(([m, n], i) => { const v = new T.Group(); v.position.set(9.05, 1.25, -5.4 + i * .62); v.rotation.set(0, 0, .14); g.add(v); cau(v, 1.2, m, 0, 0, 0, .035, 1, .22); cau(v, 1.2, n, .012, 0, 0, .034, .98, .05); });
  for (let i = 0; i < 11; i++) { const a = i / 11 * 6.283; cau(g, .17, [0x8d8a84, 0xa39f97, 0x77746e][i % 3], -4.2 + Math.cos(a) * .62, .1, 7.95 + Math.sin(a) * .42, 1.1, .75, .9); }
  const hoa = [0xe8486b, 0xf6c445, 0xffffff, 0xb45fd0, 0xf4803c], chau = (x, z, k) => { const b = new T.Group(); b.position.set(x, 0, z); g.add(b); tru(b, .19, .36, 0xb9653c, 0, .18, 0, .25); for (let i = 0; i < 9; i++) { const a = i * 2.4, r = .06 + i * .022; cau(b, .1, vl(0x3f7f43, .8), Math.cos(a) * r, .42 + i % 3 * .05, Math.sin(a) * r, 1, .6, 1); } for (let i = 0; i < 12; i++) { const a = i * 2.4, r = .05 + i * .02; cau(b, .055, hoa[(k + (i % 4 ? 0 : 1)) % 5], Math.cos(a) * r, .55 + i % 3 * .05, Math.sin(a) * r, 1, .7, 1); } };
  [[-1.95, 7.6], [1.6, 7.6], [-1.95, 9.2], [1.6, 9.2], [-1.95, 10.8], [1.6, 10.8], [9.4, 7.1], [-12.3, 7.2], [6.9, 7.3], [-8.6, 7.3]].forEach(([x, z], i) => chau(x, z, i));

  // Vườn rau: luống gỗ, xà lách, bắp cải, cà chua, ớt và giàn mướp
  { const dat = vl(0x4a3220, 1), rau = [vl(0x6fae3e, .75), vl(0x8cc152, .75), vl(0x3f8a3f, .75), vl(0x5b9f5a, .75)], X = 11.9, L = 3.5;
    const luong = z => { hop(g, L, .26, 1, dat, X, .14, z, .03); for (const i of [-1, 1]) { hop(g, L + .12, .32, .06, goN, X, .16, z + i * .52, 0); hop(g, .06, .32, 1.1, goN, X + i * (L / 2 + .03), .16, z, 0); } };
    const la = (x, y, z, dai, rong, m, a, ng) => { const q = cau(g, 1, m, x + Math.sin(a) * dai * .5 * Math.cos(ng), y + Math.sin(ng) * dai * .5, z + Math.cos(a) * dai * .5 * Math.cos(ng), rong / 2, .012, dai / 2); q.rotation.set(-ng, a, 0, "YXZ"); };
    luong(2.2); luong(3.6); luong(5);
    for (let i = 0; i < 6; i++) for (const k of [-1, 1]) { const x = X - 1.45 + i * .58, z = 2.2 + k * .24; for (let j = 0; j < 11; j++) la(x, .28, z, .26 - (j > 6 ? .07 : 0), .17, rau[(i + j) % 2], j * 2.4, j > 6 ? 1 : .42); if (k < 0 && i % 2) cau(g, .1, rau[1], x, .37, z); }
    for (let i = 0; i < 5; i++) { const x = X - 1.4 + i * .7, z = 3.6; tru(g, .018, 1.25, goN, x, .8, z); tru(g, .02, .95, rau[2], x + .04, .7, z); for (let j = 0; j < 16; j++) la(x + .03, .45 + j * .05, z, .25, .13, rau[2 + j % 2], j * 2.4, .2 - (j % 3) * .2); for (let j = 0; j < 7; j++) { const a = j * 2.1; i % 2 ? non(g, .028, .16, j % 3 ? 0xd3261c : 0x5fa03a, x + Math.sin(a) * .17, .55 + j * .07, z + Math.cos(a) * .17, Math.PI) : cau(g, .058, j % 3 ? 0xd8301f : 0xe9a23b, x + Math.sin(a) * .16, .48 + j * .09, z + Math.cos(a) * .16); } }
    for (let i = 0; i < 5; i++) { const x = X - 1.4 + i * .7, z = 5; cau(g, .15, 0xb9d98a, x, .4, z, 1, .85, 1); for (let j = 0; j < 9; j++) la(x, .3, z, .34, .26, rau[3], j * .7, .35 + (j % 2) * .35); }
    for (const i of [-1, 0, 1]) for (const k of [-1, 1]) tru(g, .035, 2.1, goN, X + i * 1.6, 1.05, .65 + k * .5); for (let i = 0; i < 9; i++) hop(g, .035, .035, 1.4, goN, X - 1.7 + i * .425, 2.12, .65, 0); for (const k of [-1, 1]) hop(g, 3.6, .05, .05, goN, X, 2.08, .65 + k * .5, 0);
    for (let j = 0; j < 120; j++) { const u = (j * .618) % 1, v = (j * .755) % 1, q = j % 6 === 0; la(X - 1.75 + u * 3.4, q ? .4 + v * 1.7 : 2.14 + (j % 3) * .04, .65 + (q ? (j % 12 ? .5 : -.5) : (v - .5) * 1.4), .3, .26, rau[2 + j % 2], j * 2.4, -.15); } for (let j = 0; j < 7; j++) nang(g, .05, .3, 0x7fb04a, X - 1.45 + j * .48, 1.84 - (j % 2) * .1, .65 + (j % 3 - 1) * .32); for (let j = 0; j < 6; j++) cau(g, .06, 0xf6d23a, X - 1.5 + j * .6, 2.2, .9 - (j % 2) * .6, 1, .5, 1);
    tru(g, .17, .3, 0x4e8f9a, 9.7, .16, 2.9, .2); tru(g, .022, .34, 0x4e8f9a, 9.95, .3, 2.9).rotation.z = -.9; khoi(g, new T.TorusGeometry(.13, .018, 8, 24, Math.PI), 0x4e8f9a, 9.7, .32, 2.9);
  }

  // Hồ vịt viền đá
  const HO = [11.7, 8.7]; const nuoc = khoi(g, new T.CircleGeometry(1.75, 56), new T.MeshPhysicalMaterial({ color: 0x2f7f8c, roughness: .06, clearcoat: 1, envMapIntensity: 1.5 }), HO[0], .05, HO[1]); nuoc.rotation.x = -T2; nuoc.scale.y = .8; nuoc.castShadow = false;
  for (let i = 0; i < 30; i++) { const a = i / 30 * 6.283; cau(g, .2 + (i * 7 % 5) * .02, [0x9a968e, 0xb0aca3, 0x85817a][i % 3], HO[0] + Math.cos(a) * 1.85, .06, HO[1] + Math.sin(a) * 1.5, 1.15, .7, 1); }
  for (const [x, z] of [[-.9, -.6], [-1.1, -.2], [.9, .7]]) { tru(g, .22, .015, vl(0x4f9a52, .6), HO[0] + x, .065, HO[1] + z); if (x < -1) cau(g, .09, 0xf48fb1, HO[0] + x, .13, HO[1] + z); }

  // Chuồng chó, chuồng gà
  const nha = (x, z, xoay, w, h, mau, mai) => { const b = new T.Group(); b.position.set(x, 0, z); b.rotation.y = xoay; g.add(b); hop(b, w, h, w * 1.1, mau, 0, h / 2, 0, .01); const s = new T.Shape([[-w / 2, 0], [w / 2, 0], [0, w * .45]].map(p => new T.Vector2(...p))); khoi(b, new T.ExtrudeGeometry(s, { depth: w * 1.1, bevelEnabled: false }), mau, 0, h, -w * .55); for (const i of [-1, 1]) hop(b, w * .78, .05, w * 1.35, mai, i * w * .29, h + w * .235, 0, .01).rotation.z = i * -.733; khoi(b, new T.CircleGeometry(w * .27, 30, 0, Math.PI), den, 0, h * .5, w * .555); hop(b, w * .54, h * .5, .01, den, 0, h * .25, w * .553, 0); };
  nha(8.1, 11.2, -.5, 1.15, .75, goN, 0xb5442f); nha(-13.4, 3.2, .9, 1.5, .95, goN, 0x3d7d73);

  // ---- Vật nuôi: thân tĩnh gộp sẵn, đầu và đuôi cử động ----
  const con = (x, z, xoay, ty, than, dau, viDau, duoi, viDuoi) => {
    const n = new T.Group(), lam = (ham, vi) => { if (!ham) return null; const b = new T.Group(), t = new T.Group(); b.add(t); ham(t); gop(t); b.position.set(...vi); n.add(b); return b; };
    const kq = { n, dau: lam(dau, viDau), duoi: lam(duoi, viDuoi), l: dong.length * 1.7, x, z }; lam(than, [0, 0, 0]); n.position.set(x, 0, z); n.rotation.y = xoay; n.scale.setScalar(ty); g.add(n); dong.push(kq); return kq;
  };
  const mat = (c, r, x, y, z) => { for (const i of [-1, 1]) { cau(c, r, den, i * x, y, z); cau(c, r * .35, 0xffffff, i * x + r * .25, y + r * .4, z + r * .8); } };
  const cho = (x, z, xoay, m, bung, ngoi) => Object.assign(con(x, z, xoay, 1.45, c => {
    if (ngoi) { nang(c, .15, .26, m, 0, .33, -.03, -.5); cau(c, .17, m, 0, .17, -.16, 1.15, .9, 1); cau(c, .125, bung, 0, .38, .1, .85, 1.2, .6); for (const i of [-1, 1]) { nang(c, .045, .28, m, i * .08, .19, .14); cau(c, .055, bung, i * .08, .04, .17, 1, .7, 1.3); cau(c, .055, bung, i * .15, .04, .03, 1, .7, 1.6); } }
    else { nang(c, .15, .38, m, 0, .42, 0, T2); cau(c, .14, bung, 0, .37, .17, .85, .9, 1); for (const i of [-1, 1]) for (const k of [-1, 1]) { nang(c, .05, .24, m, i * .085, .2, k * .2); cau(c, .055, bung, i * .085, .04, k * .2 + .02, 1, .7, 1.25); } }
    khoi(c, new T.TorusGeometry(.115, .02, 10, 28), 0xc8321b, 0, ngoi ? .53 : .53, ngoi ? .09 : .24).rotation.x = ngoi ? 1.3 : .9;
  }, c => { cau(c, .145, m, 0, 0, 0, 1, .95, 1); cau(c, .08, bung, 0, -.045, .13, .95, .75, 1.15); cau(c, .028, den, 0, -.015, .222); cau(c, .05, bung, 0, .07, .1, .5, 1, .6); mat(c, .021, .058, .03, .128); for (const i of [-1, 1]) cau(c, .07, vl(0x5b3a22, .9), i * .125, .03, -.01, .4, 1.25, .8); cau(c, .032, 0xe8788a, 0, -.105, .165, .8, .35, 1.2); }, ngoi ? [0, .68, .13] : [0, .63, .33],
  c => nang(c, .035, .22, m, 0, .13, -.05, -.4), ngoi ? [0, .12, -.28] : [0, .47, -.3]), { kieu: "cho" });
  const meo = (x, z, xoay, m, bung, y = 0) => { const k = con(x, z, xoay, 1.35, c => { cau(c, .125, m, 0, .14, -.05, 1, 1.05, 1.1); nang(c, .085, .13, m, 0, .27, .02, -.25); cau(c, .075, bung, 0, .26, .075, .85, 1.3, .55); for (const i of [-1, 1]) { nang(c, .027, .16, m, i * .045, .12, .1); cau(c, .033, bung, i * .045, .025, .12, 1, .7, 1.3); } for (let i = 0; i < 3; i++) cau(c, .11, vl(0x9a5a2c, .9), 0, .2 + i * .045, -.06 - i * .008, .95, .12, 1); }, c => { cau(c, .1, m, 0, 0, 0, 1.08, .92, .95); cau(c, .045, bung, 0, -.03, .075, 1.2, .7, .8); cau(c, .012, 0xe88a94, 0, -.012, .108); mat(c, .017, .04, .015, .086); for (const i of [-1, 1]) { non(c, .042, .085, m, i * .062, .095, 0, 0, i * -.2); for (const q of [-1, 0, 1]) hop(c, .09, .003, .003, trang, i * .085, -.03 + q * .014, .09, 0); } }, [0, .43, .06], c => { khoi(c, new T.TubeGeometry(new T.CatmullRomCurve3([V(0, .03, 0), V(.1, .02, -.1), V(.17, .06, -.02), V(.18, .16, .02)]), 20, .024, 10), m, 0, 0, 0); }, [0, .04, -.17]); k.n.position.y = y; k.kieu = "meo"; };
  const ga = (x, z, xoay, m, k = 1, trong = false) => Object.assign(con(x, z, xoay, 1.35 * k, c => { cau(c, .13, m, 0, .25, 0, .85, .9, 1.2); cau(c, .1, m, 0, .32, .09, .75, 1.1, .8); for (const i of [-1, 1]) { cau(c, .09, vl(trong ? 0x8c3b1c : m, .9), i * .095, .26, -.02, .3, .75, 1.25); tru(c, .009, .14, 0xe8a33a, i * .045, .08, 0); hop(c, .05, .01, .08, 0xe8a33a, i * .045, .008, .02, 0); } for (let i = 0; i < (trong ? 7 : 4); i++) { const q = cau(c, .1, vl(trong ? [0x173d35, 0x1f5548, 0x122a2b][i % 3] : m, .7), (i % 3 - 1) * .035, .36 + i * .015, -.15 - (trong ? i % 3 * .025 : 0), .18, trong ? 1.5 : .9, .45); q.rotation.x = -.7 - (i % 3) * .22; } }, c => { cau(c, .06, m, 0, 0, 0); nang(c, .045, .08, m, 0, -.07, -.015, .2); non(c, .02, .06, 0xe8a33a, 0, -.005, .075, T2); mat(c, .01, .035, .012, .04); if (k > .6) for (let i = 0; i < 4; i++) cau(c, .024, 0xd62f27, 0, .062 + (i === 1 ? .012 : 0), .035 - i * .022, .4, 1.1, .8); if (k > .6) cau(c, .02, 0xd62f27, 0, -.05, .055, .6, 1.3, .6); }, [0, .47, .15]), { kieu: "ga" });
  const vit = (a0, m, dauMau, k = 1) => Object.assign(con(HO[0], HO[1], 0, 1.35 * k, c => { cau(c, .14, m, 0, .08, 0, .8, .68, 1.3); non(c, .06, .14, m, 0, .14, -.18, -1.9); for (const i of [-1, 1]) cau(c, .1, m, i * .09, .11, -.02, .3, .62, 1.3); }, c => { nang(c, .035, .1, dauMau, 0, -.07, -.02, .15); cau(c, .058, dauMau, 0, .02, .01); cau(c, .035, 0xf0a030, 0, .005, .075, .8, .35, 1.2); mat(c, .009, .033, .035, .04); }, [0, .27, .13]), { kieu: "vit", a0 });

  cho(6.6, 10.9, .5, 0xc98a4b, 0xf6ead8, true); cho(2.7, 11.3, -2.2, 0x33302e, 0xe9d2ae, false); meo(-3.1, 10.7, .5, 0xe09a52, 0xfbf1e2); meo(4.1, 9.75, 1.2, 0xb8b4ae, 0xffffff, .81);
  ga(-6.4, 8.5, 1, 0xb5542a, 1.12, true); ga(-7.6, 9, 2.2, 0xf3ead9); ga(-5.4, 10.4, -.6, 0xa9683a); ga(-14.7, 6.6, -1.8, 0xf3ead9); for (let i = 0; i < 6; i++) ga(-7.2 + (i % 3) * .34 + (i > 2 ? .15 : 0), 9.7 + (i > 2 ? .33 : 0), 2 + i * .7, 0xf7d358, .42);
  ga(-13.6, 5.2, .4, 0xb5542a); ga(-12.7, 4.6, 2.6, 0xf3ead9); vit(0, 0xfdfdfb, 0xfdfdfb); vit(.62, 0xfdfdfb, 0xfdfdfb, .5); vit(.98, 0xf7d96a, 0xf7d96a, .42); vit(1.3, 0xf7d96a, 0xf7d96a, .42); vit(3.3, 0x9a8468, 0x1d5b41);
  gop(g);

  const bay = t => { for (const k of dong) { const s = t + k.l; if (k.kieu === "cho") { k.duoi.rotation.z = Math.sin(s * 9) * .5; k.dau.rotation.z = Math.sin(s * .7) * .12; k.dau.rotation.y = Math.sin(s * .45) * .4; } else if (k.kieu === "meo") { k.duoi.rotation.y = Math.sin(s * 1.3) * .3; k.dau.rotation.y = Math.sin(s * .5) * .5; } else if (k.kieu === "ga") { const m = Math.max(0, Math.sin(s * .9)) ** 6 * (.75 + .25 * Math.sin(s * 11)); k.dau.rotation.x = m * 1.6; k.dau.position.y = .47 - m * .24; k.dau.position.z = .15 + m * .08; } else { const a = k.a0 - t * .16; k.n.position.set(HO[0] + Math.cos(a) * 1.1, .05 + Math.sin(s * 1.6) * .008, HO[1] + Math.sin(a) * .85); k.n.rotation.y = Math.atan2(Math.sin(a) * 1.1, -Math.cos(a) * .85); } } };
  bay(0); return { bay, xoa: () => rac.forEach(x => x.dispose()) };
}
