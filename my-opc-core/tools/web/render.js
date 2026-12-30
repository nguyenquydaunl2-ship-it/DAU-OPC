// Vẽ kỹ khung hình đứng yên cho Văn phòng 3D: chồng nhiều lượt, mỗi lượt lệch nhẹ điểm ảnh, hướng nắng và hướng ánh sáng trời.
// Trung bình lại thành bóng mềm, góc khuất tối dần và cạnh mịn. Chạy trên card đồ họa của máy, không gọi mạng.
import * as T from "./three.module.min.js";

export function taoRender(ve, canh, may, nang, { hemi, luot = 96 }) {
  const vom = new T.DirectionalLight(0xdcebff, 2.1), goc = nang.position.clone(), a = new T.Vector3(1, 0, 0).cross(goc).normalize(), b = goc.clone().normalize().cross(a), co = new T.Vector2();
  vom.castShadow = true; vom.shadow.mapSize.set(2048, 2048); Object.assign(vom.shadow.camera, { left: -24, right: 24, top: 24, bottom: -24, near: 5, far: 90 }); vom.shadow.bias = -.0006; vom.shadow.normalBias = .04; vom.visible = false; canh.add(vom);
  const manh = new T.Mesh(new T.PlaneGeometry(2, 2)), phim = new T.Scene().add(manh), mat = new T.Camera(); manh.frustumCulled = false;
  const vl = (u, f) => new T.ShaderMaterial({ depthTest: false, depthWrite: false, toneMapped: false, uniforms: Object.fromEntries(u.map(k => [k, { value: null }])), vertexShader: "varying vec2 q; void main(){ q = uv; gl_Position = vec4(position.xy, 0., 1.); }", fragmentShader: `varying vec2 q; uniform sampler2D anhMoi, tong, dau; uniform float n, tron; void main(){ ${f} }` });
  const cong = vl(["anhMoi", "tong", "n"], "vec3 m = pow(texture2D(anhMoi, q).rgb, vec3(2.2)); gl_FragColor = vec4(n < .5 ? m : texture2D(tong, q).rgb + m, 1.);");
  const chieu = vl(["tong", "dau", "n", "tron"], `vec3 c = pow(texture2D(tong, q).rgb / n, vec3(1. / 2.2));
    c = mix(vec3(dot(c, vec3(.3, .59, .11))), c, 1.1); c = mix(c, c * c * (3. - 2. * c), .28); c *= 1. - .16 * smoothstep(.35, .95, length(q - .5) * 1.25);
    gl_FragColor = vec4(mix(texture2D(dau, q).rgb, c, tron), 1.);`);
  let n = 0, chup = null, dau = null, k = [], moiTruong0 = canh.environmentIntensity; const hemi0 = hemi.intensity;
  const don = () => { [chup, dau, ...k].forEach(x => x?.dispose()); chup = dau = null; k = []; };
  const pass = (m, dich) => { manh.material = m; ve.setRenderTarget(dich); ve.render(phim, mat); ve.setRenderTarget(null); };
  /** Trả cảnh về trạng thái chuyển động. */
  function dung() { if (!n) return; n = 0; vom.visible = false; nang.position.copy(goc); hemi.intensity = hemi0; canh.environmentIntensity = moiTruong0; may.clearViewOffset(); }
  /** Vẽ thêm một lượt; xong hết thì giữ nguyên hình, card đồ họa nghỉ. */
  function them() {
    if (n >= luot) return false;
    ve.getDrawingBufferSize(co); const { x: w, y: h } = co;
    if (chup?.image.width !== w || chup.image.height !== h) { don(); chup = new T.FramebufferTexture(w, h); dau = new T.FramebufferTexture(w, h); k = [0, 1].map(() => new T.WebGLRenderTarget(w, h, { type: T.FloatType, minFilter: T.NearestFilter, magFilter: T.NearestFilter, depthBuffer: false })); }
    if (!n) { ve.render(canh, may); ve.copyFramebufferToTexture(dau); hemi.intensity = hemi0 * .35; canh.environmentIntensity = moiTruong0 * .5; vom.visible = true; }
    const le = (i, m) => (i * m + .5) % 1, u = le(n, .7548776662), v = le(n, .5698402909), g = le(n, .6180339887) * 6.2832, r = Math.sqrt(le(n, .7548776662)) * .75, cao = .06 + .94 * v, ng = Math.sqrt(1 - cao * cao);
    nang.position.copy(goc).addScaledVector(a, Math.cos(g) * r).addScaledVector(b, Math.sin(g) * r); vom.position.set(Math.cos(u * 6.2832) * ng, cao, Math.sin(u * 6.2832) * ng).multiplyScalar(45);
    const cs = ve.getSize(new T.Vector2()), tl = cs.x / w; may.setViewOffset(cs.x, cs.y, (le(n, .8191725134) - .5) * tl, (le(n, .6710436067) - .5) * tl, cs.x, cs.y);
    ve.render(canh, may); ve.copyFramebufferToTexture(chup);
    cong.uniforms.anhMoi.value = chup; cong.uniforms.tong.value = k[n % 2].texture; cong.uniforms.n.value = n; pass(cong, k[(n + 1) % 2]); n++;
    Object.assign(chieu.uniforms.tong, { value: k[n % 2].texture }); chieu.uniforms.dau.value = dau; chieu.uniforms.n.value = n; chieu.uniforms.tron.value = T.MathUtils.smoothstep(n, 4, 28); pass(chieu, null); return true;
  }
  return { them, dung, get n() { return n; }, xoa: () => { don(); cong.dispose(); chieu.dispose(); manh.geometry.dispose(); vom.dispose(); } };
}
