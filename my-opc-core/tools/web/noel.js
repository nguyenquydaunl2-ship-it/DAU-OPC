// Trang trí Giáng sinh cho Văn phòng 3D. Tách riêng để tắt hoặc bỏ mà không đụng phần văn phòng.
import * as T from "./three.module.min.js";

/** Số giả ngẫu nhiên cố định để cảnh không đổi mỗi lần mở. */
function ngau(hat) { return () => (hat = (hat * 16807) % 2147483647) / 2147483647; }

export function trangTriNoel(s, { hop, tru, khoi, tranh, nguoi }) {
  const g = new T.Group(), T2 = Math.PI / 2, XANH = 0x1f6b3f, DO = 0xc22230, VANG = 0xf2c230, TRANG = 0xffffff, r = ngau(2512); s.add(g);
  const cau = (cha, k, m, x, y, z) => khoi(cha, new T.SphereGeometry(k, 14, 10), m, x, y, z);
  const chu = (c, noi, x, y, co, mau) => { c.fillStyle = mau; c.font = `bold ${co}px "Segoe UI",Arial,sans-serif`; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(noi, x, y); };

  // Thảm trước bàn họp
  const tham = tranh(g, 4.4, 1.1, -.35, .03, 3.5, (c, w, h) => {
    c.fillStyle = "#17563a"; c.fillRect(0, 0, w, h); c.strokeStyle = "#ffd84a"; c.lineWidth = w * .012; c.strokeRect(w * .03, w * .03, w * .94, h - w * .06);
    chu(c, "GIÁNG SINH AN LÀNH", w / 2, h * .4, h * .32, "#fff"); chu(c, "MERRY CHRISTMAS", w / 2, h * .72, h * .19, "#ffd84a");
  });
  tham.rotation.x = -T2; tham.receiveShadow = true;

  // Dây đèn nháy: ba nhóm màu sáng luân phiên
  const den = [0xff4b4b, 0xffd84a, 0x4bd07a].map(m => new T.MeshLambertMaterial({ color: m, emissive: m, emissiveIntensity: .5 }));
  let soDen = 0; const bong = (x, y, z, k = .055) => khoi(g, new T.SphereGeometry(k, 8, 8), den[soDen++ % 3], x, y, z).castShadow = false;
  for (let i = 0; i <= 52; i++) bong(-7.7 + i * .3, 4.12 - Math.abs(Math.sin(i * .3927)) * .24, -5.5);
  for (let i = 0; i <= 34; i++) bong(-7.7, 3.85 - Math.abs(Math.sin(i * .3927)) * .22, -5.2 + i * .3);

  // Cây thông lớn, đặt tránh lối EXIT và họng nước
  const X = -2.55, Z = 5.05;
  tru(g, .3, .4, DO, X, .2, Z, .36); tru(g, .1, .4, 0x5b3b25, X, .55, Z);
  for (let i = 0; i < 5; i++) { const n = khoi(g, new T.ConeGeometry(.86 - i * .15, .78, 14), i % 2 ? 0x26794a : XANH, X, .98 + i * .4, Z); n.rotation.y = i; tru(g, .87 - i * .15, .03, 0xeaf4ef, X, .6 + i * .4, Z, .84 - i * .15); }
  for (let i = 0; i < 60; i++) { const h = i / 60, a = i * 2.4, tang = Math.min(4, Math.floor(h * 5)), trong = h * 5 - tang, k = (.86 - tang * .15) * (1 - trong * .75) + .03, y = .64 + tang * .4 + trong * .55; i % 2 ? bong(X + Math.cos(a) * k, y, Z + Math.sin(a) * k, .04) : cau(g, .055, [DO, VANG, 0x3f7fc4][i / 2 % 3], X + Math.cos(a) * k, y, Z + Math.sin(a) * k); }
  const sao = new T.Shape(); for (let i = 0; i < 10; i++) { const a = i * Math.PI / 5 + T2, k = i % 2 ? .1 : .24; sao[i ? "lineTo" : "moveTo"](Math.cos(a) * k, Math.sin(a) * k); }
  khoi(g, new T.ExtrudeGeometry(sao, { depth: .06, bevelEnabled: false }), new T.MeshLambertMaterial({ color: VANG, emissive: 0x8a6a00 }), X, 3.16, Z - .03);

  // Hộp quà
  const qua = (x, z, k, m, n) => { const q = new T.Group(); q.position.set(x, 0, z); q.rotation.y = r() - .5; g.add(q); hop(q, k, k * .8, k, m, 0, k * .4, 0); hop(q, k * .2, k * .81, k * 1.02, n, 0, k * .4, 0); hop(q, k * 1.02, k * .81, k * .2, n, 0, k * .4, 0); for (const i of [-1, 1]) cau(q, k * .13, n, i * k * .13, k * .88, 0).scale.y = .7; };
  qua(-1.5, 5.45, .46, DO, VANG); qua(-1.0, 5.62, .34, 0x2f6ea5, TRANG); qua(-1.72, 5.0, .28, VANG, DO); qua(-.55, 5.5, .42, XANH, VANG); qua(-3.1, 5.72, .3, TRANG, DO);
  qua(7.35, 4.6, .4, XANH, DO); qua(7.3, 3.45, .3, DO, TRANG);

  // Người tuyết cạnh bàn chủ OPC
  const N = [7.95, 3.9]; cau(g, .4, TRANG, N[0], .36, N[1]); cau(g, .29, TRANG, N[0], .92, N[1]); cau(g, .2, TRANG, N[0], 1.33, N[1]);
  const nt = new T.Group(); nt.position.set(N[0], 0, N[1]); g.add(nt);
  const mui = khoi(nt, new T.ConeGeometry(.035, .2, 8), 0xf28c1b, 0, 1.32, .26); mui.rotation.x = T2; for (const i of [-1, 1]) { cau(nt, .025, 0x16222f, i * .07, 1.39, .18); const t = tru(nt, .018, .45, 0x5b3b25, i * .42, 1.02, 0); t.rotation.z = i * -1; }
  for (const y of [.82, .98]) cau(nt, .03, 0x16222f, 0, y, .28); const khan = khoi(nt, new T.TorusGeometry(.18, .05, 8, 20), DO, 0, 1.14, 0); khan.rotation.x = T2; hop(nt, .1, .34, .04, DO, .1, .98, .27);
  tru(nt, .24, .03, 0x16222f, 0, 1.5, 0); tru(nt, .15, .22, 0x16222f, 0, 1.61, 0); tru(nt, .155, .05, DO, 0, 1.54, 0);

  // Vòng nguyệt quế hai bên tên công ty
  for (const x of [-3.35, -.05]) {
    khoi(g, new T.TorusGeometry(.36, .1, 10, 28), XANH, x, 2.3, -5.86); for (let i = 0; i < 9; i++) cau(g, .045, i % 3 ? DO : VANG, x + Math.cos(i * .698) * .36, 2.3 + Math.sin(i * .698) * .36, -5.75);
    for (const i of [-1, 1]) { const n = khoi(g, new T.ConeGeometry(.1, .22, 4), DO, x + i * .11, 1.94, -5.74); n.rotation.z = i * T2; } cau(g, .05, VANG, x, 1.94, -5.7);
  }

  // Mũ ông già Noel cho mọi người, ôm sát tóc
  const mu = nguoi.map(n => { const m = new T.Group(); m.scale.setScalar(.84); m.position.y = .22; n.add(m); tru(m, .31, .1, TRANG, 0, 1.76, 0); const c = khoi(m, new T.ConeGeometry(.29, .46, 16), DO, .03, 2.02, 0); c.rotation.z = -.16; cau(m, .08, TRANG, .1, 2.27, 0); return m; });

  // Tuyết rơi nhẹ
  const SO = 260, vt = new Float32Array(SO * 3), goc = Array.from({ length: SO }, () => [r() * 17 - 8.5, r() * 4.2, r() * 12 - 6, .22 + r() * .28, r() * 6]);
  const hinh = new T.BufferGeometry(); hinh.setAttribute("position", new T.BufferAttribute(vt, 3));
  const tuyet = new T.Points(hinh, new T.PointsMaterial({ size: .075, color: TRANG })); tuyet.frustumCulled = false; g.add(tuyet);
  const bay = t => {
    goc.forEach(([x, y, z, v, l], i) => { vt[i * 3] = x + Math.sin(t * .5 + l) * .25; vt[i * 3 + 1] = .04 + (((y - t * v) % 4.2) + 4.2) % 4.2; vt[i * 3 + 2] = z + Math.cos(t * .4 + l) * .2; }); hinh.attributes.position.needsUpdate = true;
    den.forEach((m, i) => m.emissiveIntensity = .35 + .65 * Math.max(0, Math.sin(t * 1.6 + i * 2.1)));
  };
  bay(0);
  return { bay, bat: co => { g.visible = co; mu.forEach(m => m.visible = co); } };
}
