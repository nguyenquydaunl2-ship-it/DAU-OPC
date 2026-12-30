// Văn phòng 3D ở tầng 1 homestay nhìn ra biển. Vị trí nhân vật lấy từ trạng thái phiếu việc, không gọi AI.
import * as T from "./three.module.min.js";
import { GHE_HOP, NEN, dungPhong, duong, hop, khoi, moiTruong, nguoi, tru, xoaVatLieu } from "./loft.js";
import { NANG } from "./bien.js";
import { taoRender } from "./render.js";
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

function bang(cha, chu, nen, w, h, x, y, z, xoay = 0) {
  const o = document.createElement("canvas"), W = 512, cao = Math.round(512 * h / w); o.width = W * 2; o.height = cao * 2;
  const g = o.getContext("2d"); g.scale(2, 2); g.fillStyle = nen; g.fillRect(0, 0, W, cao);
  g.fillStyle = "#fff"; g.textAlign = "center"; g.textBaseline = "middle";
  const dong = chu.split("\n"), phong = n => g.font = `bold ${n}px "Segoe UI",Arial,sans-serif`; phong(100);
  phong(Math.min(cao / (dong.length + .6), 100 * 450 / Math.max(...dong.map(s => g.measureText(s).width))));
  dong.forEach((s, i) => g.fillText(s, 256, cao * (i + .5) / dong.length));
  const tx = new T.CanvasTexture(o); tx.anisotropy = 8; tx.colorSpace = T.SRGBColorSpace;
  const m = khoi(cha, new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ map: tx, toneMapped: false }), x, y, z); m.rotation.y = xoay; m.castShadow = false; return m;
}

/** Mặt phẳng có hình tự vẽ bằng canvas, không cần tệp ảnh. */
function tranh(cha, w, h, x, y, z, ham, xoay = 0) {
  const o = document.createElement("canvas"); const cao = Math.round(640 * h / w), g = o.getContext("2d"); o.width = 1280; o.height = cao * 2; g.scale(2, 2); ham(g, 640, cao);
  const tx = new T.CanvasTexture(o); tx.anisotropy = 8; tx.colorSpace = T.SRGBColorSpace; tx.anisotropy = 4;
  const m = khoi(cha, new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ map: tx, toneMapped: false }), x, y, z); m.rotation.y = xoay; m.castShadow = false; return m;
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
/** Cụm bơm chữa cháy thu nhỏ trên bệ trưng bày. */
function cumBom(s, x, z) {
  const b = new T.Group(); b.position.set(x, 0, z); s.add(b); const d = 0xc8421b, tr = Math.PI / 2;
  hop(b, 1.7, .5, 1.15, 0xf4f6f9, 0, .25, 0); hop(b, 1.72, .05, 1.17, 0x33475b, 0, .52, 0); bang(b, "CỤM BƠM CHỮA CHÁY", "#06233f", 1.4, .2, 0, .3, .585);
  for (const k of [-.28, .28]) { hop(b, 1.25, .06, .3, 0x33475b, -.05, .58, k); tru(b, .13, .5, 0x2f6ea5, -.35, .77, k).rotation.z = tr; for (let i = 0; i < 4; i++) tru(b, .145, .025, 0x255a88, -.52 + i * .11, .77, k).rotation.z = tr; tru(b, .15, .14, d, .1, .77, k).rotation.z = tr; tru(b, .055, .36, d, .1, 1, k); tru(b, .09, .03, d, .1, 1.05, k); const v = khoi(b, new T.TorusGeometry(.08, .016, 8, 20), 0xe0a21b, .1, 1.1, k + .12); v.rotation.x = 0; }
  tru(b, .07, .95, d, .1, 1.2, 0).rotation.x = tr; tru(b, .07, .6, d, .1, 1.2, -.4); tru(b, .06, .03, 0xffffff, .1, 1.32, .3); hop(b, .3, .62, .26, 0xb8321a, .62, .86, 0); hop(b, .2, .12, .02, 0x9fe0c0, .62, 1.02, .14);
}
/** `net`: "auto" vẽ kỹ như ảnh render khi đứng yên, "dong" luôn chuyển động, "nhe" cho máy yếu. Máy chậm thì tự giảm độ nét. */
export function moVanPhong(khung, chon, kieu = "khong", net = "auto") {
  const ve = new T.WebGLRenderer({ antialias: true }); let tiLe = net === "nhe" ? 1 : Math.max(1.5, Math.min(devicePixelRatio, 2)), cham = 0, dem = 0; ve.setPixelRatio(tiLe); ve.shadowMap.enabled = true; ve.shadowMap.type = T.PCFShadowMap;
  ve.domElement.setAttribute("aria-hidden", "true"); khung.append(ve.domElement);
  const s = new T.Scene(); s.background = new T.Color(NEN); ve.toneMapping = T.ACESFilmicToneMapping; ve.toneMappingExposure = .9; const mt = moiTruong(ve, s);
  const hemi = new T.HemisphereLight(0xe8f4ff, 0xcdb48c, .35); s.add(hemi); const den = new T.DirectionalLight(0xffedd0, 3.6); den.position.copy(NANG).multiplyScalar(40); den.castShadow = true;
  const bd = net === "nhe" ? 2048 : 4096; den.shadow.mapSize.set(bd, bd); Object.assign(den.shadow.camera, { left: -22, right: 22, top: 20, bottom: -22, near: 5, far: 80 }); den.shadow.radius = 2.2; den.shadow.bias = -.0004; den.shadow.normalBias = .02; s.add(den);
  const bien = dungPhong(s, { tranh, bang, matBang, bieuDo, bangTinh, tienDo, cumBom, vai: VAI });
  const mayQuay = new T.PerspectiveCamera(40, 1, .5, 1000), goc = { a: .58, b: .4, r: 30 }, dung = matchMedia("(prefers-reduced-motion: reduce)").matches;

  const chu = nguoi(s, 0x1f3a57); chu.position.set(4.6, -.06, 4.33); chu.rotation.y = Math.PI; chu.chan.forEach(k => k.rotation.x = -1.45); chu.tay.forEach(k => k.rotation.x = -.9);
  const kyThuat = net === "auto" ? taoRender(ve, s, mayQuay, den, { hemi }) : null; let yen = 0, thoiGian = 0, cu = "";
  const nv = {};
  Object.entries(VAI).forEach(([k, [ten, c, x]], i) => {
    const n = nguoi(s, c, [0x2b1d14, 0x15161a, 0x4a2f1c, 0x24262b][i]), nh = document.createElement("button");
    nh.className = "nhan-nv"; nh.onclick = () => chon(k); khung.append(nh);
    // Mỗi điểm: x, z, hướng nhìn
    nv[k] = { n, nh, ten, i, cho: { ban: [x, -3.32, Math.PI], kiem: [6.3 - i * 1.3, -.6, Math.PI], duyet: [2.8 + i * 1.2, 1.9, 0], rfi: [-7.2, -.5 + i * .75, -Math.PI / 2], nghi: i < 2 ? [-6.4 + i * 2.3, 5.05, Math.PI] : [...GHE_HOP[i - 2], Math.PI] }, dau: true };
  });
  // Mỗi kiểu trang trí chỉ dựng khi được chọn lần đầu.
  const TAO = { tet: trangTriTet, noel: trangTriNoel }, daDung = {}; let nay = null, kieuNay = "";
  const trangTri = k => { if (TAO[k] && !daDung[k]) daDung[k] = TAO[k](s, { hop, tru, khoi, tranh, nguoi: [chu, ...Object.values(nv).map(v => v.n)] }); for (const [x, d] of Object.entries(daDung)) d.bat(x === k); nay = daDung[k]; kieuNay = k; };
  trangTri(kieu);
  const NOI = { cho_duyet: "duyet", cho_kiem: "kiem", dang_lam: "ban", moi: "ban", cho_rfi: "rfi", nghi: "nghi" };
  function capNhat(tt) {
    for (const [k, v] of Object.entries(nv)) {
      const dich = v.cho[NOI[tt[k].tt]]; v.tt = tt[k].tt; if (dich !== v.dich) { v.dich = dich; v.di = duong([v.n.position.x, v.n.position.z], dich); }
      if (v.dau || dung) { v.n.position.set(v.dich[0], 0, v.dich[1]); v.n.rotation.y = v.dich[2]; v.di = [v.dich]; v.dau = false; }
      v.nh.dataset.tt = v.tt; v.nh.replaceChildren(Object.assign(document.createElement("b"), { textContent: v.ten }), `${CHU[v.tt]}${tt[k].viec.length ? ` · ${tt[k].viec.length} việc` : ""}`);
    }
  }

  const tam = new T.Vector2(.2, .8); let keo = null; const o = ve.domElement; o.oncontextmenu = e => e.preventDefault();
  o.onpointerdown = e => { keo = [e.clientX, e.clientY]; keo.doi = e.button === 2 || e.shiftKey; o.setPointerCapture(e.pointerId); };
  o.onpointermove = e => { if (!keo) return;
    if (keo.doi) { const m = goc.r * .0014, x = (e.clientX - keo[0]) * m, z = (e.clientY - keo[1]) * m / Math.max(.35, Math.sin(goc.b)), c = Math.cos(goc.a), n = Math.sin(goc.a); tam.set(T.MathUtils.clamp(tam.x - x * c - z * n, -17, 16), T.MathUtils.clamp(tam.y + x * n - z * c, -12, 15)); keo[0] = e.clientX; keo[1] = e.clientY; return; }
    goc.a -= (e.clientX - keo[0]) * .005; goc.b = T.MathUtils.clamp(goc.b + (e.clientY - keo[1]) * .004, .06, 1.3); keo = [e.clientX, e.clientY]; };
  o.onpointerup = o.onpointercancel = () => keo = null;
  o.addEventListener("wheel", e => { e.preventDefault(); goc.r = T.MathUtils.clamp(goc.r + e.deltaY * .02, 9, 60); }, { passive: false });

  const p = new T.Vector3(); let truoc = 0;
  function khungHinh(ms) {
    if (!khung.isConnected) { ve.setAnimationLoop(null); s.traverse(m => { m.geometry?.dispose(); m.material?.map?.dispose(); m.material?.dispose(); }); mt.dispose(); bien.xoa(); kyThuat?.xoa(); xoaVatLieu(); ve.dispose(); return; }
    const t = ms / 1000, dt = Math.min(t - truoc, .1), w = khung.clientWidth, h = khung.clientHeight; truoc = t;
    // Máy chậm thì giảm dần độ nét để không giật.
    if (net !== "nhe" && !kyThuat?.n && t > 3 && ++dem && (cham += dt) > 2) { if (dem / cham < 24 && tiLe > 1) ve.setPixelRatio(tiLe = Math.max(1, tiLe - .25)); cham = dem = 0; }
    if (o.clientWidth !== w || o.clientHeight !== h) { ve.setSize(w, h); mayQuay.aspect = w / h; mayQuay.updateProjectionMatrix(); }
    const r = goc.r * Math.max(1, 1.45 / mayQuay.aspect);
    // Nhìn ra sân thì hạ điểm nhìn xuống mặt đất.
    const xa = Math.max(tam.x - 8.7, -11.4 - tam.x, Math.abs(tam.y) - 6.4, 0), cao = -.2 - 2.8 * T.MathUtils.smoothstep(xa, 0, 2);
    mayQuay.position.set(tam.x + Math.sin(goc.a) * Math.cos(goc.b) * r, Math.max(-3.2, cao + Math.sin(goc.b) * r), tam.y + Math.cos(goc.a) * Math.cos(goc.b) * r); mayQuay.lookAt(tam.x, cao, tam.y);
    // Đứng yên hơn 1,5 giây thì chuyển sang vẽ kỹ; vừa đụng vào là chuyển động lại ngay.
    const dang = [tam.x, tam.y, goc.a, goc.b, goc.r, w, h, tiLe, kieuNay, ...Object.values(nv).map(v => v.tt)].join(); let dungYen = dang === cu && !keo; cu = dang;
    for (const v of Object.values(nv)) if (v.dich && Math.hypot(v.dich[0] - v.n.position.x, v.dich[1] - v.n.position.z) > .05) dungYen = false;
    if (!dungYen) { yen = t; kyThuat?.dung(); } else if (kyThuat && t - yen > 1.5) { kyThuat.them(); return; }
    thoiGian += dt;
    for (const v of Object.values(nv)) {
      if (!v.dich) continue;
      const n = v.n; while (v.di.length > 1 && Math.hypot(v.di[0][0] - n.position.x, v.di[0][1] - n.position.z) < .06) v.di.shift();
      const dx = v.di[0][0] - n.position.x, dz = v.di[0][1] - n.position.z, xa = Math.hypot(dx, dz), di = xa > .04, buoc = Math.min(xa, dt * 2.4), nhip = dung ? 0 : thoiGian * 9 + v.i;
      if (di) { n.position.x += dx / xa * buoc; n.position.z += dz / xa * buoc; n.rotation.y = Math.atan2(dx, dz); } else n.rotation.y = v.dich[2];
      const ngoi = !di && (NOI[v.tt] === "ban" || v.tt === "nghi");
      n.position.y = ngoi ? -.06 : 0;
      n.chan.forEach((k, i) => k.rotation.x = di ? Math.sin(nhip + i * Math.PI) * .6 : ngoi ? -1.45 : 0);
      n.tay.forEach((k, i) => k.rotation.x = di ? -Math.sin(nhip + i * Math.PI) * .6 : v.tt === "dang_lam" ? -1.15 + Math.sin(nhip * 1.6 + i * 2) * .09 : v.tt === "cho_duyet" && i ? -2.7 + Math.sin(nhip * .4) * .15 : ngoi ? -.5 : 0);
      p.set(n.position.x, 2.25, n.position.z).project(mayQuay); v.nh.style.transform = `translate(-50%,-100%) translate(${(p.x + 1) / 2 * w}px,${(1 - p.y) / 2 * h}px)`;
    }
    if (!dung) { bien.bay(thoiGian); nay?.bay(thoiGian); }
    ve.render(s, mayQuay);
  }
  ve.setAnimationLoop(khungHinh);
  return { capNhat, trangTri };
}
