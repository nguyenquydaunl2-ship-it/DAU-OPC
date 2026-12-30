// Trang trí Tết cho Văn phòng 3D. Tách riêng để tắt hoặc bỏ mà không đụng phần văn phòng.
import * as T from "./three.module.min.js";

const CAN = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"];
const CHI = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"];
/** Từ tháng 7 trở đi là đón Tết năm sau. */
export function namTet(luc = new Date()) {
  const n = luc.getFullYear() + (luc.getMonth() > 5 ? 1 : 0);
  return `${CAN[(n + 6) % 10]} ${CHI[(n + 8) % 12]} ${n}`;
}

/** Số giả ngẫu nhiên cố định để cây không đổi dáng mỗi lần mở. */
function ngau(hat) { return () => (hat = (hat * 16807) % 2147483647) / 2147483647; }

export function trangTriTet(s, { hop, tru, khoi, tranh }) {
  const g = new T.Group(), T2 = Math.PI / 2, DO = 0xc81e1e, VANG = 0xf2c230; s.add(g);
  const chu = (c, noi, x, y, co, mauChu = "#ffd84a") => { c.fillStyle = mauChu; c.font = `bold ${co}px "Segoe UI",Arial,sans-serif`; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(noi, x, y); };
  const nenDo = (c, w, h) => { c.fillStyle = "#b71616"; c.fillRect(0, 0, w, h); c.strokeStyle = "#ffd84a"; c.lineWidth = w * .012; const l = w * .03; c.strokeRect(l, l, w - 2 * l, h - 2 * l); };

  // Thảm chúc Tết trước bàn họp
  const tham = tranh(g, 4.4, 1.1, -.35, .03, 3.5, (c, w, h) => { nenDo(c, w, h); chu(c, "CHÚC MỪNG NĂM MỚI", w / 2, h * .4, h * .34); chu(c, `XUÂN ${namTet().toUpperCase()}`, w / 2, h * .73, h * .19, "#fff"); });
  tham.rotation.x = -T2; tham.receiveShadow = true;

  // Câu đối hai bên tên công ty
  for (const [x, cau] of [[-3.3, ["AN", "KHANG", "THỊNH", "VƯỢNG"]], [-.1, ["VẠN", "SỰ", "NHƯ", "Ý"]]]) {
    tranh(g, .62, 2, x, 2.3, -5.92, (c, w, h) => { nenDo(c, w, h); cau.forEach((t, i) => chu(c, t, w / 2, h * (.17 + i * .22), w * .2)); });
    for (const y of [1.28, 3.32]) tru(g, .04, .72, VANG, x, y, -5.9).rotation.z = T2;
  }

  // Đèn lồng treo dọc ống và tường trái
  const long = (x, y, z) => {
    tru(g, .012, .3, VANG, x, y + .33, z); const q = khoi(g, new T.SphereGeometry(.22, 18, 12), new T.MeshLambertMaterial({ color: 0xd81f1f, emissive: 0x7a0c0c }), x, y, z); q.scale.y = .82;
    for (const k of [-1, 1]) tru(g, .1, .05, VANG, x, y + k * .18, z); tru(g, .035, .24, VANG, x, y - .33, z, .015);
  };
  for (const x of [-7.95, -5.3, 1.97, 3.95, 6.3]) long(x, 3.72, -5.45);
  for (const z of [-4.7, -1.6, 3]) long(-7.6, 3.45, z);

  // Mai vàng, đào hồng và quất
  function cayHoa(x, z, cao, hoa, hat) {
    const r = ngau(hat), dau = [], than = 0x5b3b25, tr = new T.Vector3(0, 1, 0);
    tru(g, .3, .46, DO, x, .23, z, .38); tru(g, .39, .06, VANG, x, .46, z); tru(g, .34, .02, 0x4a3324, x, .5, z);
    const canh = (a, huong, dai, day, bac) => {
      const b = a.clone().addScaledVector(huong, dai), m = khoi(g, new T.CylinderGeometry(day * .6, day, dai, 7), than, ...a.clone().lerp(b, .5).toArray()); m.quaternion.setFromUnitVectors(tr, huong);
      if (bac < 3) for (let i = 0; i < (bac ? 3 : 6); i++) canh(a.clone().lerp(b, bac ? .45 + r() * .55 : .35 + i * .13), new T.Vector3(r() * 2 - 1, .45 + r() * .7, r() * 2 - 1).normalize(), dai * (.42 + r() * .14), day * .5, bac + 1);
      if (bac) for (let i = 0; i < 4; i++) dau.push(a.clone().lerp(b, .3 + r() * .7).add(new T.Vector3(r() - .5, r() - .5, r() - .5).multiplyScalar(.14)));
    };
    canh(new T.Vector3(x, .5, z), new T.Vector3(.06, 1, .03).normalize(), cao, .06, 0);
    const lop = (hinh, mau, ds, ty) => { const n = new T.InstancedMesh(hinh, new T.MeshLambertMaterial({ color: mau }), ds.length), o = new T.Object3D(); ds.forEach((p, i) => { o.position.copy(p); o.rotation.set(r() * 6, r() * 6, r() * 6); o.scale.setScalar(ty * (.75 + r() * .5)); o.updateMatrix(); n.setMatrixAt(i, o.matrix); }); n.castShadow = true; g.add(n); };
    lop(new T.IcosahedronGeometry(1, 0), hoa, dau.filter((_, i) => i % 7), .055); lop(new T.OctahedronGeometry(1), 0x6fa644, dau.filter((_, i) => !(i % 7)), .05);
    for (let i = 0; i < 6; i++) { const p = dau[Math.floor(r() * dau.length)]; hop(g, .1, .17, .012, DO, p.x, p.y - .14, p.z); hop(g, .05, .05, .016, VANG, p.x, p.y - .13, p.z); }
  }
  cayHoa(-2.72, 5.35, 1.7, 0xffcf1f, 77); cayHoa(2.45, 5.0, 1.6, 0xf58bb0, 4242);
  const r = ngau(99); tru(g, .24, .4, DO, 7.85, .2, 3.9, .3); tru(g, .04, .3, 0x5b3b25, 7.85, .5, 3.9);
  for (let i = 0; i < 4; i++) khoi(g, new T.SphereGeometry(.36 - i * .07, 14, 10), 0x2f7a3d, 7.85, .72 + i * .2, 3.9);
  for (let i = 0; i < 26; i++) { const h = r(), a = i * 2.4, b = .38 - h * .24; khoi(g, new T.SphereGeometry(.055, 8, 8), 0xf28c1b, 7.85 + Math.cos(a) * b, .66 + h * .72, 3.9 + Math.sin(a) * b); }

  // Bàn Tết: bánh chưng, mâm ngũ quả, khay mứt, lì xì
  const b = new T.Group(); b.position.set(-.5, 0, 5.5); g.add(b);
  hop(b, 2.6, .06, .72, 0x7a4a2a, 0, .72, 0); hop(b, 2.62, .3, .74, DO, 0, .6, 0); hop(b, 2.64, .05, .76, VANG, 0, .46, 0); hop(b, .9, .012, .75, VANG, 0, .757, 0); for (const i of [-1, 1]) hop(b, .1, .7, .6, 0x5b3b25, i * 1.15, .35, 0);
  const banh = (x, y, z) => { hop(b, .34, .15, .34, 0x3f7d3a, x, y, z); for (const k of [-.07, .07]) { hop(b, .02, .156, .346, 0xe8dcae, x + k, y, z); hop(b, .346, .156, .02, 0xe8dcae, x, y, z + k); } hop(b, .14, .012, .14, DO, x, y + .082, z); };
  banh(-1.02, .83, .02); banh(-.6, .83, .02); banh(-.81, .985, .02);
  tru(b, .16, .1, VANG, 0, .8, 0); tru(b, .22, .04, VANG, 0, .87, 0, .36);
  for (const [m, x, y, z, k] of [[0x4d9a3a, -.14, 1.02, -.06, .15], [0xf28c1b, .13, .98, .1, .1], [0xd22f27, -.05, .97, .16, .09], [0xf2c230, .17, 1, -.1, .11], [0xf28c1b, .02, 1.13, .03, .09], [0xd22f27, -.22, .96, .12, .08]]) khoi(b, new T.SphereGeometry(k, 14, 10), m, x, y, z);
  for (let i = 0; i < 5; i++) { const c = khoi(b, new T.CapsuleGeometry(.035, .22, 4, 8), 0xf5d63d, -.1 + i * .065, .97, -.24); c.rotation.set(.5, 0, (i - 2) * .16); }
  tru(b, .22, .07, DO, .55, .79, 0); for (let i = 0; i < 6; i++) tru(b, .06, .03, [0xf5d63d, 0xffffff, 0xf58bb0, 0x6fa644, 0xf28c1b, 0x7a4a2a][i], .55 + Math.cos(i * 1.047) * .13, .835, Math.sin(i * 1.047) * .13);
  for (let i = 0; i < 5; i++) { const l = hop(b, .15, .01, .26, DO, .88 + i * .075, .765 + i * .011, .02); l.rotation.y = i * .22 - .4; hop(l, .07, .004, .07, VANG, 0, .007, 0); }

  // Cánh mai, cánh đào bay chậm
  const SO = 90, vt = new Float32Array(SO * 3), mc = new Float32Array(SO * 3), goc = Array.from({ length: SO }, () => [r() * 16 - 8, r() * 3.4, r() * 11 - 5.3, .12 + r() * .16, r() * 6]);
  goc.forEach((_, i) => new T.Color(i % 2 ? 0xffd23a : 0xf79ab9).toArray(mc, i * 3));
  const hinh = new T.BufferGeometry(); hinh.setAttribute("position", new T.BufferAttribute(vt, 3)); hinh.setAttribute("color", new T.BufferAttribute(mc, 3));
  const canhHoa = new T.Points(hinh, new T.PointsMaterial({ size: .085, vertexColors: true })); canhHoa.frustumCulled = false; g.add(canhHoa);
  const bay = t => { goc.forEach(([x, y, z, v, l], i) => { vt[i * 3] = x + Math.sin(t * .6 + l) * .3; vt[i * 3 + 1] = .04 + (((y - t * v) % 3.4) + 3.4) % 3.4; vt[i * 3 + 2] = z + Math.cos(t * .5 + l) * .25; }); hinh.attributes.position.needsUpdate = true; };
  bay(0); return { bay, bat: co => g.visible = co };
}
