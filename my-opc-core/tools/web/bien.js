// Cảnh ngoài trời cho Văn phòng 3D: nhà 1 trệt trên bãi cát, bốn phía là biển. Sàn văn phòng tầng 1 ở cao độ 0.
// Mọi hình tự dựng bằng mã, không tải mô hình hay ảnh ngoài.
import * as T from "./three.module.min.js";
import { go, hop, khoi, tru, vl } from "./loft.js";
import { dungHomestay } from "./homestay.js";

const T2 = Math.PI / 2, DAT = -4, NUOC = -4.4;
/** Mép nhà. Phía trái rộng hơn để có chỗ cho tum thang. */
export const NHA = { x0: -11.4, x1: 8.7, z0: -6.4, z1: 6.4 };
const ngau = hat => () => (hat = (hat * 16807) % 2147483647) / 2147483647;
function ve2d(w, h, ham) { const o = document.createElement("canvas"); o.width = w; o.height = h; ham(o.getContext("2d"), w, h); return new T.CanvasTexture(o); }

/** Hướng nắng, dùng chung cho trời, nước và bóng đổ. */
export const NANG = new T.Vector3(8, 12, 9).normalize();
const NHIEU = `
float bam(vec2 p){ p = fract(p * vec2(123.34, 345.45)); p += dot(p, p + 34.345); return fract(p.x * p.y); }
float nhieu(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * f * (f * (f * 6. - 15.) + 10.); return mix(mix(bam(i), bam(i + vec2(1, 0)), f.x), mix(bam(i + vec2(0, 1)), bam(i + vec2(1, 1)), f.x), f.y); }
const mat2 XOAY = mat2(.8, .6, -.6, .8);
vec3 mauTroi(float y){ return mix(vec3(.72, .86, .94), vec3(.10, .33, .68), pow(clamp(y, 0., 1.), .52)); }`;
const mauSac = ` gl_FragColor.rgb = pow(clamp(gl_FragColor.rgb, 0., 1.), vec3(1. / 2.2)); `;

/** Vòm trời có mây trôi, tính ngay trên card đồ họa. `phang` là bản không chỉnh màu để làm ánh sáng phản chiếu. */
export function taoTroi(phang) {
  return new T.Mesh(new T.SphereGeometry(480, 48, 32), new T.ShaderMaterial({
    side: T.BackSide, depthWrite: false, toneMapped: false, uniforms: { t: { value: 0 }, nang: { value: NANG } },
    vertexShader: `varying vec3 h; void main(){ h = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }`,
    fragmentShader: `uniform float t; uniform vec3 nang; varying vec3 h; ${NHIEU}
      void main(){ vec3 d = normalize(h); vec3 c = mauTroi(d.y); float s = max(dot(d, nang), 0.); c += vec3(1., .85, .6) * (pow(s, 6.) * .12 + pow(s, 90.) * .35 + smoothstep(.9994, .9998, s) * 3.);
        if (d.y > 0.) { vec2 p = d.xz / (d.y + .16) * 1.25 + t * .006; float a = .5, m = 0., n = 0.; vec2 q = p; for (int i = 0; i < 6; i++) { m += a * nhieu(q); n += a * nhieu(q + nang.xz * .22); q = XOAY * q * 2.07 + 3.1; a *= .5; }
          float k = smoothstep(.5, .78, m) * smoothstep(.015, .16, d.y); vec3 may = mix(vec3(.66, .73, .82), vec3(1., .985, .96), clamp(.62 + (m - n) * 3.2, 0., 1.)); c = mix(c, may, k * .92); }
        else c = ${phang ? "mix(vec3(.55, .66, .66), vec3(.62, .55, .42), smoothstep(0., .6, -d.y))" : "mauTroi(0.)"};
        gl_FragColor = vec4(c, 1.);${phang ? "" : mauSac} }`,
  }));
}

/** Mặt biển: sóng nhiều cỡ không lặp, phản chiếu trời, lóa nắng, nước nông trong dần và bọt ở mép cát. */
function taoNuoc() {
  const h = new T.RingGeometry(17, 470, 128, 24); h.rotateX(-T2);
  return new T.Mesh(h, new T.ShaderMaterial({
    transparent: true, toneMapped: false, uniforms: { t: { value: 0 }, nang: { value: NANG } },
    vertexShader: `varying vec3 w; void main(){ vec4 p = modelMatrix * vec4(position, 1.); w = p.xyz; gl_Position = projectionMatrix * viewMatrix * p; }`,
    fragmentShader: `uniform float t; uniform vec3 nang; varying vec3 w; ${NHIEU}
      float cao(vec2 p, float xa){ float a = .3, f = .42, s = 0.; for (int i = 0; i < 6; i++) { float m = 1. - smoothstep(.25, 1.1, f * xa * .012); if (m > 0.) s += a * m * (1. - abs(nhieu(p * f + t * (.22 + float(i) * .1)) * 2. - 1.)); p = XOAY * p; f *= 2.05; a *= .47; } return s; }
      void main(){ vec3 v = cameraPosition - w; float xa = length(v); v /= xa; vec2 p = w.xz; float e = .05 + xa * .0025, c0 = cao(p, xa);
        vec3 n = normalize(vec3((c0 - cao(p + vec2(e, 0), xa)) * .75, e, (c0 - cao(p + vec2(0, e), xa)) * .75));
        float a = atan(p.x, p.y), bo = length(p) / (1. + .045 * sin(a * 3. + .6) + .025 * sin(a * 5. + 2.)) - 27., sau = max(bo, 0.);
        vec3 nen = mix(vec3(.36, .74, .70), vec3(.06, .47, .55), smoothstep(0., 13., sau)); nen = mix(nen, vec3(.012, .15, .30), smoothstep(8., 70., sau)); nen *= .8 + .45 * c0; nen += vec3(.02, .10, .09) * smoothstep(.35, .75, c0);
        float f = .02 + .98 * pow(1. - max(dot(n, v), 0.), 5.); vec3 r = reflect(-v, n); r.y = abs(r.y); vec3 c = mix(nen, mauTroi(r.y), min(f, .72));
        c += vec3(1., .92, .75) * pow(max(dot(r, nang), 0.), 260.) * 1.6;
        float g = nhieu(p * 1.7 + t * .12) * .6 + nhieu(p * 5. - t * .2) * .4, dich = sin(t * .5) * .5 + (nhieu(p * .35) - .5) * 2.2; float bot = smoothstep(1.3, .1, abs(bo - .9 - dich)) * smoothstep(.34, .62, g) + .55 * smoothstep(.8, .1, abs(bo - 4.2 - dich * 1.5)) * smoothstep(.5, .68, g);
        c = mix(c, vec3(.97), clamp(bot, 0., .92)); float mo = clamp(smoothstep(-.6 + dich * .5, 4.5, bo) * .55 + smoothstep(2., 14., bo) * .45 + bot, 0., 1.);
        c = mix(c, mauTroi(0.), smoothstep(110., 440., xa)); gl_FragColor = vec4(c, mo);${mauSac} }`,
  }));
}

/** Vân hạt mịn cho cát, tường: màu loang nhẹ và mặt gồ. */
function hat(c1, c2, seed, manh) {
  const r = ngau(seed), n = 512, t = ve2d(n, n, g => { g.fillStyle = c1; g.fillRect(0, 0, n, n); for (let i = 0; i < 90; i++) { const x = r() * n, y = r() * n, q = 30 + r() * 90; for (const [a, b] of [[0, 0], [n, 0], [-n, 0], [0, n], [0, -n]]) { const l = g.createRadialGradient(x + a, y + b, 0, x + a, y + b, q); l.addColorStop(0, c2); l.addColorStop(1, c2.slice(0, 7) + "00"); g.fillStyle = l; g.globalAlpha = .16; g.fillRect(0, 0, n, n); } } g.globalAlpha = 1; const d = g.getImageData(0, 0, n, n); for (let i = 0; i < d.data.length; i += 4) { const k = (r() - .5) * manh; for (let j = 0; j < 3; j++) d.data[i + j] += k; } g.putImageData(d, 0, 0); });
  t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 8; t.colorSpace = T.SRGBColorSpace; return t;
}
/** Tàu lá dừa có lá chét, nền trong suốt. */
const taoLa = () => { const t = ve2d(1024, 384, (g, w, h) => { const r = ngau(31), m = h / 2; for (let i = 0; i < 120; i++) { const u = .05 + i / 120 * .93, x = u * w, k = h * .47 * Math.sin(Math.PI * Math.min(1, u * .78 + .16)) * (.9 + r() * .12); for (const s of [1, -1]) { g.fillStyle = `hsl(${88 + r() * 22} ${42 + r() * 16}% ${24 + r() * 17}%)`; g.beginPath(); g.moveTo(x - 5, m); g.quadraticCurveTo(x + k * .3, m + s * k * .45, x + k * .62, m + s * k); g.quadraticCurveTo(x + k * .42, m + s * k * .42, x + 5, m); g.fill(); } } g.strokeStyle = "#a3a35a"; g.lineWidth = 7; g.beginPath(); g.moveTo(0, m); g.lineTo(w * .97, m); g.stroke(); }); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t; };
const taoTan = () => { const t = ve2d(512, 512, g => { const r = ngau(77); for (let i = 0; i < 95; i++) { const a = r() * 6.283, k = Math.sqrt(r()) * 200; g.save(); g.translate(256 + Math.cos(a) * k, 256 + Math.sin(a) * k); g.rotate(r() * 6.283); g.fillStyle = `hsl(${95 + r() * 28} ${36 + r() * 20}% ${20 + r() * 20}%)`; g.beginPath(); g.moveTo(-30, 0); g.quadraticCurveTo(0, -17, 32, 0); g.quadraticCurveTo(0, 17, -30, 0); g.fill(); g.strokeStyle = "rgba(210,230,170,.35)"; g.lineWidth = 1.5; g.beginPath(); g.moveTo(-26, 0); g.lineTo(28, 0); g.stroke(); g.restore(); } }); t.colorSpace = T.SRGBColorSpace; return t; };
/** Bên trong ô kính: rèm, đèn trần, đồ đạc mờ. */
const trongNha = () => { const t = ve2d(1024, 700, (g, w, h) => { const n = g.createLinearGradient(0, 0, 0, h); n.addColorStop(0, "#6d7f88"); n.addColorStop(.5, "#3e4e57"); n.addColorStop(1, "#27323a"); g.fillStyle = n; g.fillRect(0, 0, w, h); g.fillStyle = "#1f292f"; g.fillRect(w * .3, h * .62, w * .34, h * .2); g.fillRect(w * .36, h * .45, w * .09, h * .17); g.fillRect(w * .5, h * .45, w * .09, h * .17); for (const x of [.34, .5, .66]) { const l = g.createRadialGradient(w * x, h * .14, 0, w * x, h * .14, 80); l.addColorStop(0, "rgba(255,222,160,.95)"); l.addColorStop(1, "rgba(255,222,160,0)"); g.fillStyle = l; g.fillRect(w * x - 80, 0, 160, h * .4); } for (const [a, b] of [[0, .17], [.83, 1]]) for (let x = a * w; x < b * w; x += 22) { const l = g.createLinearGradient(x, 0, x + 22, 0); l.addColorStop(0, "#b9b6ad"); l.addColorStop(.5, "#efece3"); l.addColorStop(1, "#a9a69d"); g.fillStyle = l; g.fillRect(x, 0, 22, h); } }); t.colorSpace = T.SRGBColorSpace; return t; };

export function dungBien(canh, gop) {
  const r = ngau(2024), g = new T.Group(), xa = new T.Group(), nen = m => new T.MeshBasicMaterial({ toneMapped: false, ...m }), rac = []; canh.add(g, xa);
  const giu = t => (rac.push(t), t);
  const troi = taoTroi(); troi.renderOrder = -2; xa.add(troi); const nuoc = taoNuoc(); nuoc.position.y = NUOC; nuoc.renderOrder = 1; xa.add(nuoc);

  // Bãi cát lượn, ướt dần về phía nước
  const hc = new T.CircleGeometry(1, 128, 0, Math.PI * 2), hv = new T.RingGeometry(.01, 36, 128, 48), pc = hv.attributes.position, mc = new Float32Array(pc.count * 3); hc.dispose(); hv.rotateX(-T2);
  for (let i = 0; i < pc.count; i++) { const x = pc.getX(i), z = pc.getZ(i), d = Math.hypot(x, z), a = Math.atan2(x, z), k = 1 + .045 * Math.sin(a * 3 + .6) + .025 * Math.sin(a * 5 + 2); pc.setXYZ(i, x * k, DAT - Math.max(0, d - 20) * .057 - Math.max(0, d - 29) * .3 + (d > 14 && d < 25 ? .03 * Math.sin(x * .7) * Math.cos(z * .6) * Math.min(1, (d - 14) / 3, (25 - d) / 3) : 0), z * k); const u = T.MathUtils.smoothstep(d, 23.5, 27.5), m = 1 - u * .42; mc.set([m, m * (1 - u * .05), m * (1 - u * .12)], i * 3); hv.attributes.uv.setXY(i, x / 6, z / 6); }
  hv.setAttribute("color", new T.BufferAttribute(mc, 3)); hv.computeVertexNormals(); const vc = giu(hat("#e3cc9f", "#c9a873", 11, 46)), cat = new T.Mesh(hv, new T.MeshStandardMaterial({ vertexColors: true, map: vc, bumpMap: vc, bumpScale: 1.6, roughness: .95 })); cat.receiveShadow = true; xa.add(cat);
  const bong = new T.Mesh(new T.PlaneGeometry(30, 22), nen({ transparent: true, depthWrite: false, map: giu(ve2d(256, 192, (c, w, h) => { c.filter = "blur(9px)"; c.fillStyle = "rgba(50,34,14,.6)"; c.fillRect(38, 34, w - 76, h - 68); })) })); bong.rotation.x = -T2; bong.position.set((NHA.x0 + NHA.x1) / 2, DAT + .03, 0); xa.add(bong);

  // Đảo xa và thuyền buồm
  const dao = nen({ color: 0x8fb4c0 }); for (const [a, d, k] of [[2.5, 330, 34], [2.72, 350, 22], [-1.1, 340, 28], [.95, 350, 26]]) { const q = new T.Mesh(new T.SphereGeometry(k * 1.5, 40, 12, 0, 7, 0, T2), dao); q.position.set(Math.sin(a) * d, NUOC - 1, Math.cos(a) * d); q.scale.set(1.3, .3, .7); xa.add(q); }
  const thuyen = [[2.7, 62, 0], [-.75, 78, 1], [3.7, 95, 2], [1.75, 70, 3]].map(([a, d, l]) => {
    const t = new T.Group(); t.position.set(Math.sin(a) * d, NUOC, Math.cos(a) * d); t.rotation.y = a * 2; t.scale.setScalar(1.7); xa.add(t);
    const v = khoi(t, new T.CylinderGeometry(.55, .3, .6, 16), l % 2 ? 0xf4f6f7 : 0x1f5c8a, 0, .25, 0); v.scale.set(3, 1, 1); tru(t, .04, 3.8, 0x7a5a3a, .1, 2.3, 0);
    const buom = (ds, c) => khoi(t, new T.ShapeGeometry(new T.Shape(ds.map(x => new T.Vector2(...x)))), new T.MeshStandardMaterial({ color: c, side: T.DoubleSide, roughness: .9 }), 0, 0, 0); buom([[.2, .8], [.2, 4.1], [-1.5, .8]], 0xffffff); buom([[.3, .8], [.25, 3.6], [1.6, .7]], l % 2 ? 0xe2703a : 0xf6e8cf); t.l = l; return t;
  });

  // Tầng trệt
  const { x0, x1, z0, z1 } = NHA, X = (x0 + x1) / 2, Z = (z0 + z1) / 2, W = x1 - x0, D = z1 - z0, vt = giu(hat('#efece4', '#d9d4c8', 5, 14)), trang = new T.MeshStandardMaterial({ map: vt, bumpMap: vt, bumpScale: .6, roughness: .9 }), goT = go(['#9a6a43', '#a3734b', '#8f613c', '#a06f47']), khung = vl(0x2a2f33, .5, .6), kinh = new T.MeshPhysicalMaterial({ map: giu(trongNha()), roughness: .55, clearcoat: 1, clearcoatRoughness: .03, envMapIntensity: 1.6 }); vt.repeat.set(5, 1.6);
  hop(g, W + .5, .34, D + .5, trang, X, -.5, Z, 0); hop(g, W - .5, 3.4, D - .5, trang, X, -2.35, Z, 0); hop(g, W + 1.4, .16, D + 1.4, 0xcfc6b6, X, DAT + .05, Z, 0);
  /** Một ô cửa kính trên mặt nhà; `m` là hướng mặt: 0 trước, 1 phải, 2 sau, 3 trái. */
  const cua = (mat, u, y, w, h) => { const o = new T.Group(), a = mat * T2; o.rotation.y = a; o.position.set(mat === 1 ? x1 - .25 : mat === 3 ? x0 + .25 : u, y, mat === 0 ? z1 - .25 : mat === 2 ? z0 + .25 : u); g.add(o); hop(o, w, h, .06, kinh, 0, 0, .02, 0); for (const q of [-1, 1]) { hop(o, .08, h + .08, .16, khung, q * w / 2, 0, .04, 0); hop(o, w, .08, .16, khung, 0, q * h / 2, .04, 0); } const n = Math.round(w / 1.1); for (let i = 1; i < n; i++) hop(o, .05, h, .12, khung, w * (i / n - .5), 0, .04, 0); };
  { const y = -2.4; for (const m of [0, 2]) for (const x of [-9, -4.6, -.2, 4.6]) if (m || x !== -.2) cua(m, x, y, 3.3, 2.4); for (const m of [1, 3]) for (const z of [-3.1, 3.1]) cua(m, z, y, 3.6, 2.3); }
  cua(0, -.2, -2.55, 2.4, 2.7); hop(g, 3.6, .14, 1.5, goT, -.2, -1.02, z1 + .5, 0); for (const x of [-1.8, 1.4]) hop(g, .12, 2.95, .12, khung, x, -2.52, z1 + 1.1, 0);
  for (const m of [0, 2]) for (const x of [-6.8, 2.2]) for (let i = 0; i < 6; i++) hop(g, .09, 3.1, .1, goT, x - .45 + i * .18, -2.3, m ? z0 + .2 : z1 - .2, 0);
  for (let i = 0; i < 21; i++) hop(g, 2.6, .1, .4, goT, -.2, DAT + .09, z1 + .9 + i * .43, 0);

  // Cầu gỗ ra biển
  for (let i = 0; i < 30; i++) hop(g, 2.2, .08, .42, goT, -.2, DAT + .2, 16.4 + i * .5, 0); for (let i = 0; i < 6; i++) for (const q of [-1, 1]) tru(g, .09, 1.9, 0x6f4a2d, -.2 + q * 1.05, DAT - .1, 17 + i * 2.7);

  // Dừa: thân cong liền khối, tàu lá có lá chét. Bụi cây ghép từ nhiều tán lá nhỏ.
  const lam = (t, m) => new T.MeshStandardMaterial({ map: giu(t), alphaTest: .42, side: T.DoubleSide, roughness: .62, ...m }), vLa = lam(taoLa()), vTan = lam(taoTan(), { roughness: .8 });
  const hLa = new T.PlaneGeometry(3.5, 1.35, 14, 4); { const p = hLa.attributes.position; for (let i = 0; i < p.count; i++) { const t = p.getX(i) / 3.5 + .5, s = p.getY(i); p.setXYZ(i, t * 3.1, Math.sin(t * 1.9) * .75 - t * t * 1.75 - Math.abs(s) * .5 * (.4 + t * .6), s); } hLa.computeVertexNormals(); }
  const vThan = new T.MeshStandardMaterial({ roughness: .95, map: giu(ve2d(128, 1024, (c, w, h) => { const q = ngau(9); c.fillStyle = "#8b7358"; c.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 26) { c.fillStyle = `rgba(52,38,24,${.35 + q() * .3})`; c.fillRect(0, y, w, 5); c.fillStyle = `rgba(190,168,136,${.2 + q() * .25})`; c.fillRect(0, y + 6, w, 7); } for (let i = 0; i < 500; i++) { c.fillStyle = `rgba(40,28,16,${q() * .25})`; c.fillRect(q() * w, q() * h, 2, 8 + q() * 16); } })) }); vThan.map.colorSpace = T.SRGBColorSpace;
  const dua = (x, z, cao, a) => {
    const n = cao * .24, dg = new T.CatmullRomCurve3([[0, -.3], [.12, cao * .3], [.45, cao * .68], [1, cao]].map(([k, y]) => new T.Vector3(x + Math.sin(a) * n * k, DAT + y, z + Math.cos(a) * n * k))), th = new T.TubeGeometry(dg, 20, .17, 14), tp = th.attributes.position, tam = new T.Vector3();
    for (let i = 0; i <= 20; i++) { dg.getPointAt(i / 20, tam); const k = 1.25 - i / 20 * .5 + (i < 2 ? .35 - i * .2 : 0); for (let j = 0; j <= 14; j++) { const q = i * 15 + j; tp.setXYZ(q, tam.x + (tp.getX(q) - tam.x) * k, tam.y + (tp.getY(q) - tam.y) * k, tam.z + (tp.getZ(q) - tam.z) * k); } } const uv = th.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getY(i), uv.getX(i)); khoi(g, th, vThan, 0, 0, 0);
    dg.getPointAt(1, tam); for (let i = 0; i < 20; i++) { const l = khoi(g, hLa.clone(), vLa, tam.x, tam.y - .04, tam.z), cu = i % 3; l.rotation.set((r() - .5) * .5, i * 2.4 + a, [.55, .15, -.28][cu] + (r() - .5) * .22, "YZX"); l.scale.setScalar(.82 + r() * .26); } for (let i = 0; i < 6; i++) khoi(g, new T.SphereGeometry(.14, 18, 14), i % 2 ? 0x7f8f3a : 0x7a5a2c, tam.x + Math.cos(i * 1.05) * .21, tam.y - .2 - (i % 2) * .07, tam.z + Math.sin(i * 1.05) * .21).scale.y = 1.2;
  };
  const bui = (x, z, k) => { for (let i = 0; i < 26; i++) { const a = r() * 6.283, b = r(), l = khoi(g, new T.PlaneGeometry(k * 1.25, k * 1.25), vTan, x + Math.cos(a) * k * .55 * b, DAT + k * (.35 + r() * .75), z + Math.sin(a) * k * .55 * b), p = l.geometry.attributes.normal; l.rotation.set(r() * 1.6 - .8, a, r() * 3); const o = l.position.clone().sub(new T.Vector3(x, DAT + k * .2, z)).normalize(); o.applyQuaternion(l.quaternion.clone().invert()); for (let j = 0; j < 4; j++) p.setXYZ(j, o.x, o.y, o.z); } };
  for (const [x, z, c, a] of [[16.4, 7.4, 5.6, .8], [17.2, -1.4, 6, 1.5], [12.6, -7.6, 5.4, 2.2], [-7.8, 11.6, 5.4, -.4], [-14.6, 8, 6, -1], [-15.4, -3.4, 5.6, -1.6], [-6.5, -12.2, 5.8, 3.4], [4.6, -11.6, 5.3, 2.8], [-13.2, 11, 4.6, -.6]]) dua(x, z, c, a);
  for (let i = 0; i < 34; i++) { const m4 = i % 4, u = r() * 2 - 1, k = .4 + r() * .4, x = m4 < 2 ? X + u * W / 2 : m4 === 2 ? x0 - 1.1 : x1 + 1.1, z = m4 < 2 ? (m4 ? z1 + 1.1 : z0 - 1.1) : u * D / 2; if (m4 === 1 && Math.abs(x + .2) < 2.4) continue; bui(x, z, k * 1.15); }
  for (const [x, z, c] of [[17.8, 11.4, 0xe2703a], [19.6, 4, 0x2f86b8], [-9.4, 16.6, 0xf2c230]]) { tru(g, .05, 2.3, 0xffffff, x, DAT + 1.15, z); khoi(g, new T.ConeGeometry(1.5, .6, 10), c, x, DAT + 2.4, z); for (const q of [-1, 1]) { hop(g, .62, .1, 1.7, 0xffffff, x + q * .75, DAT + .3, z + .3); hop(g, .62, .1, .7, 0xffffff, x + q * .75, DAT + .5, z - .7).rotation.x = .7; } }
  gop(g); const san = dungHomestay(canh, gop, DAT);

  const bay = t => { san.bay(t); nuoc.material.uniforms.t.value = troi.material.uniforms.t.value = t; for (const q of thuyen) { q.rotation.z = Math.sin(t * .8 + q.l) * .05; q.position.y = NUOC + Math.sin(t * .7 + q.l * 2) * .08; } };
  bay(0); return { bay, xoa: () => { san.xoa(); rac.forEach(x => x.dispose()); } };
}
