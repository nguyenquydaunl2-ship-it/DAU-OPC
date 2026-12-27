// Văn phòng ảo 3D. Vị trí nhân vật lấy từ trạng thái phiếu việc, không gọi AI.
import * as T from "./three.module.min.js";

const VAI = { brain: ["Điều phối", 0x6b4fa3, -5.4], fp: ["Kỹ thuật PCCC", 0xc8421b, -1.9], qs: ["Khối lượng", 0x0b57a4, 1.6], check: ["Trưởng phòng", 0x13795b, 5.1] };
export const CHU = { cho_duyet: "Chờ bạn duyệt", dang_lam: "Đang làm", cho_rfi: "Chờ RFI", moi: "Có việc mới", nghi: "Đang rảnh" };
const THU_TU = ["cho_duyet", "dang_lam", "cho_rfi", "moi"];

/** Mỗi vai một trạng thái: việc cần chủ OPC chú ý nhất được ưu tiên. */
export function trangThai(duAn) {
  const kq = {};
  for (const k of Object.keys(VAI)) {
    const viec = duAn.flatMap(d => d.phieu.filter(p => p.owner === k && p.trang_thai !== "xong").map(p => ({ ...p, du_an: d.ma })));
    kq[k] = { viec, tt: THU_TU.find(t => viec.some(p => p.trang_thai === t)) ?? "nghi" };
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

function nguoi(cha, c) {
  const n = new T.Group(), da = 0xf0c49c;
  n.chan = [-.13, .13].map(x => { const k = new T.Group(); k.position.set(x, .62, 0); hop(k, .19, .62, .22, 0x26384a, 0, -.31, 0); n.add(k); return k; });
  hop(n, .54, .66, .32, c, 0, .95, 0);
  n.tay = [-.35, .35].map(x => { const k = new T.Group(); k.position.set(x, 1.22, 0); hop(k, .15, .56, .17, c, 0, -.25, 0); hop(k, .13, .12, .14, da, 0, -.58, 0); n.add(k); return k; });
  khoi(n, new T.SphereGeometry(.25, 20, 16), da, 0, 1.55, 0);
  const mu = khoi(n, new T.SphereGeometry(.29, 20, 10, 0, 7, 0, 1.5), c, 0, 1.6, 0); mu.scale.y = .9; tru(n, .36, .04, c, 0, 1.62, .05);
  for (const x of [-.09, .09]) khoi(n, new T.SphereGeometry(.032, 8, 8), 0x16222f, x, 1.54, .235);
  cha.add(n); return n;
}

function ban(cha, x, z, c, rong = 2.3) {
  const b = new T.Group(); b.position.set(x, 0, z); cha.add(b);
  hop(b, rong, .09, 1.05, 0xdcc3a0, 0, .92, 0);
  for (const i of [-1, 1]) hop(b, .09, .9, .9, 0x8b98a5, i * (rong / 2 - .12), .45, 0);
  hop(b, .95, .58, .06, 0x16222f, 0, 1.36, .22); hop(b, .1, .2, .1, 0x5a6876, 0, 1.04, .22);
  const man = khoi(b, new T.PlaneGeometry(.86, .48), new T.MeshBasicMaterial({ color: c }), 0, 1.36, .185); man.rotation.y = Math.PI; man.castShadow = false;
  hop(b, .62, .03, .2, 0xf4f6f9, 0, .98, -.2); hop(b, .28, .05, .36, 0xffffff, .82, .99, -.1);
  hop(b, .56, .09, .54, 0x33475b, 0, .55, -.95); hop(b, .56, .6, .09, 0x33475b, 0, .95, -1.24); tru(b, .05, .5, 0x8b98a5, 0, .28, -.95); tru(b, .28, .05, 0x8b98a5, 0, .04, -.95);
  return b;
}

function phong(s) {
  hop(s, 17, .2, 12, 0xcfd8e1, 0, -.1, 0); hop(s, 17, 3.6, .2, 0xf4f6f9, 0, 1.8, -6.1); hop(s, .2, 3.6, 12, 0xe6ebf1, -8.6, 1.8, 0);
  hop(s, 13.6, .02, 3.6, 0xb7c7d8, -.1, .01, -3.4);
  // Hệ chữa cháy nước: ống đỏ, đầu phun, tủ họng nước, bình, chuông.
  const ong = tru(s, .07, 16.6, 0xc8421b, 0, 3.3, -5.7); ong.rotation.z = Math.PI / 2; tru(s, .09, 3.3, 0xc8421b, 8, 1.65, -5.7);
  for (let x = -7; x < 8; x += 2.8) { tru(s, .035, .22, 0xc8421b, x, 3.14, -5.7); tru(s, .12, .03, 0xd9a441, x, 3.02, -5.7); }
  hop(s, .9, 1.15, .28, 0xb8321a, 6.9, 1.2, -5.84); bang(s, "HỌNG\nNƯỚC", "#8f2412", .7, .5, 6.9, 1.35, -5.69);
  for (const x of [5.75, 6.1]) { tru(s, .12, .55, 0xc8421b, x, .3, -5.75); tru(s, .05, .12, 0x16222f, x, .63, -5.75); }
  bang(s, "EXIT", "#13795b", 1.1, .4, -8.47, 2.9, 3.6, Math.PI / 2); hop(s, .06, 2.3, 1.2, 0x9fb2c5, -8.47, 1.15, 3.6);
  bang(s, "DAU-OPC", "#06233f", 3.4, .75, -1.9, 2.45, -5.98);
  // Tủ tiêu chuẩn
  for (let i = 0; i < 2; i++) { hop(s, .5, 2.2, 1.6, 0x9c7a52, -8.2, 1.1, -3.8 + i * 1.7); for (let t = 0; t < 4; t++) for (let k = 0; k < 6; k++) hop(s, .1, .36, .16, [0x0b57a4, 0xc8421b, 0x13795b, 0xd9a441][(t + k + i) % 4], -7.93, .32 + t * .52, -4.4 + i * 1.7 + k * .22); }
  bang(s, "TIÊU CHUẨN", "#33475b", 2, .4, -8.47, 2.6, -2.95, Math.PI / 2);
  // Bảng RFI
  hop(s, .08, 1.7, 2.9, 0x8b98a5, -8.42, 1.6, .6); bang(s, "BẢNG RFI", "#9a5b00", 2.7, 1.5, -8.36, 1.6, .6, Math.PI / 2);
  // Góc nghỉ
  hop(s, 4.4, .02, 2.6, 0xdfe9df, -5.2, .012, 4.2); hop(s, 3.6, .42, .85, 0x4c7a9f, -5.2, .3, 5.2); hop(s, 3.6, .7, .2, 0x416a8b, -5.2, .7, 5.65);
  tru(s, .5, .06, 0xdcc3a0, -5.2, .45, 3.7); tru(s, .06, .42, 0x8b98a5, -5.2, .22, 3.7);
  for (const [x, z] of [[-7.8, 5.3], [7.8, 5.2], [7.7, -3.4]]) { tru(s, .22, .45, 0xb9785a, x, .22, z, .3); for (let i = 0; i < 5; i++) { const l = khoi(s, new T.SphereGeometry(.24, 10, 8), 0x3c8a5c, x + Math.sin(i * 1.3) * .2, .7 + i * .15, z + Math.cos(i * 1.3) * .2); l.scale.y = 1.4; } }
  // Bàn chủ OPC
  hop(s, 5.4, .02, 4, 0xe9d9c4, 4.6, .013, 3.4); ban(s, 4.6, 3.4, 0xd9a441, 3).rotation.y = Math.PI;
  const ten = bang(s, "CHỦ OPC", "#06233f", 1.9, .42, 6.1, .03, 5.05); ten.rotation.x = -Math.PI / 2;
}

export function moVanPhong(khung, chon) {
  const ve = new T.WebGLRenderer({ antialias: true }); ve.setPixelRatio(Math.min(devicePixelRatio, 2)); ve.shadowMap.enabled = true; ve.shadowMap.type = T.PCFSoftShadowMap;
  ve.domElement.setAttribute("aria-hidden", "true"); khung.append(ve.domElement);
  const s = new T.Scene(); s.background = new T.Color(0xdfe7ef);
  s.add(new T.HemisphereLight(0xffffff, 0xa9b6c4, 2.1)); const den = new T.DirectionalLight(0xfff4e2, 1.9); den.position.set(7, 13, 9); den.castShadow = true;
  den.shadow.mapSize.set(2048, 2048); Object.assign(den.shadow.camera, { left: -12, right: 12, top: 12, bottom: -12 }); den.shadow.bias = -.0006; s.add(den); phong(s);
  const mayQuay = new T.PerspectiveCamera(36, 1, .1, 100), goc = { a: .52, b: .68, r: 23 }, dung = matchMedia("(prefers-reduced-motion: reduce)").matches;

  const chu = nguoi(s, 0x06233f); chu.position.set(4.6, -.06, 4.3); chu.rotation.y = Math.PI; chu.chan.forEach(k => k.rotation.x = -1.45); chu.tay.forEach(k => k.rotation.x = -.9);
  const nv = {};
  Object.entries(VAI).forEach(([k, [ten, c, x]], i) => {
    ban(s, x, -3.2, c); const n = nguoi(s, c), nh = document.createElement("button");
    nh.className = "nhan-nv"; nh.onclick = () => chon(k); khung.append(nh);
    // Mỗi điểm: x, z, hướng nhìn
    nv[k] = { n, nh, ten, i, cho: { ban: [x, -4.15, 0], duyet: [2.8 + i * 1.2, 1.9, 0], rfi: [-7.2, -.5 + i * .75, -Math.PI / 2], nghi: [-6.5 + i * .87, 5.05, Math.PI] }, dau: true };
  });
  const NOI = { cho_duyet: "duyet", dang_lam: "ban", moi: "ban", cho_rfi: "rfi", nghi: "nghi" };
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
    if (!khung.isConnected) { ve.setAnimationLoop(null); s.traverse(m => m.geometry?.dispose()); ve.dispose(); return; }
    const t = ms / 1000, dt = Math.min(t - truoc, .1), w = khung.clientWidth, h = khung.clientHeight; truoc = t;
    if (o.clientWidth !== w || o.clientHeight !== h) { ve.setSize(w, h); mayQuay.aspect = w / h; mayQuay.updateProjectionMatrix(); }
    const r = goc.r * Math.max(1, 1.45 / mayQuay.aspect);
    mayQuay.position.set(Math.sin(goc.a) * Math.cos(goc.b) * r, Math.sin(goc.b) * r, Math.cos(goc.a) * Math.cos(goc.b) * r); mayQuay.lookAt(-.2, .2, .75);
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
    ve.render(s, mayQuay);
  }
  ve.setAnimationLoop(khungHinh);
  return capNhat;
}
