// Sơ đồ bộ não dạng mạng nơ-ron. Vị trí tính bằng lực đẩy, lực kéo; cùng dữ liệu thì luôn ra cùng một hình.
const RONG = 1120, CAO = 700;
const e = s => String(s ?? "").replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);

/** Tối đa hai dòng, tên đầy đủ xem ở khung chi tiết. */
function xuongDong(ten) {
  const dong = [""];
  for (const tu of ten.split(" ")) (dong.at(-1) + " " + tu).trim().length <= 21 || !dong.at(-1) ? dong[dong.length - 1] = (dong.at(-1) + " " + tu).trim() : dong.push(tu);
  return dong.length > 2 ? [dong[0], dong[1].slice(0, 19) + "…"] : dong;
}

function xep(cham, day) {
  const tam = { x: RONG / 2, y: CAO / 2 };
  // Khởi đầu theo vòng: vai ở giữa, rồi bài học, văn bản, hệ; văn bản chưa nối nằm ngoài cùng.
  const vong = { vai: 95, bai: 190, vb: 270, he: 330, roi: 420 }, dem = {}, tong = {};
  cham.forEach(c => tong[c.loai] = (tong[c.loai] ?? 0) + 1);
  cham.forEach(c => { const i = dem[c.loai] = (dem[c.loai] ?? -1) + 1, a = (i + .5) / tong[c.loai] * 2 * Math.PI + (c.loai === "he" ? .3 : 0); c.x = tam.x + Math.cos(a) * vong[c.loai] * 1.3; c.y = tam.y + Math.sin(a) * vong[c.loai] * .78; });
  for (let b = 0; b < 700; b++) {
    const nguoi = 1 - b / 700;
    for (const c of cham) { c.vx = (tam.x - c.x) * (c.loai === "roi" ? .002 : .003); c.vy = (tam.y - c.y) * (c.loai === "roi" ? .003 : .0065); }
    for (const [p, q] of day) { const dx = q.x - p.x, dy = q.y - p.y, d = Math.hypot(dx, dy) || 1, k = (d - 170) * .007; p.vx += dx / d * k; p.vy += dy / d * k; q.vx -= dx / d * k; q.vy -= dy / d * k; }
    for (let i = 0; i < cham.length; i++) for (let j = i + 1; j < cham.length; j++) {
      const p = cham[i], q = cham[j], dx = q.x - p.x || .1, dy = q.y - p.y || .1, d2 = dx * dx + dy * dy, k = Math.min(4, (p.loai === "roi" || q.loai === "roi" ? 2600 : 5200) / d2), d = Math.sqrt(d2);
      p.vx -= dx / d * k; p.vy -= dy / d * k; q.vx += dx / d * k; q.vy += dy / d * k;
    }
    for (const c of cham) { c.x += c.vx * (1 + nguoi * 2); c.y += c.vy * (1 + nguoi * 2); }
    // Khung bao gồm chấm và chữ không được chồng lên nhau.
    for (let i = 0; i < cham.length; i++) for (let j = i + 1; j < cham.length; j++) {
      const p = cham[i], q = cham[j], dx = q.x - p.x, dy = (q.y + q.lech) - (p.y + p.lech), cx = (p.w + q.w) / 2 + 8 - Math.abs(dx), cy = (p.h + q.h) / 2 + 5 - Math.abs(dy);
      if (cx <= 0 || cy <= 0) continue;
      if (cx < cy) { const s = Math.sign(dx || 1) * cx / 2; p.x -= s; q.x += s; } else { const s = Math.sign(dy || 1) * cy / 2; p.y -= s; q.y += s; }
    }
    for (const c of cham) { c.x = Math.min(RONG - c.w / 2 - 6, Math.max(c.w / 2 + 6, c.x)); c.y = Math.min(CAO - c.h + c.r - 4, Math.max(c.r + 8, c.y)); }
  }
}

/** nut: {id, ten, loai, mau, phu}; noi: [từ, đến, số]. Trả về hàm tô sáng (tập nút, tập nối, nút đang chọn). */
export function veMang(khung, nut, noi, khiBam) {
  const bac = id => noi.reduce((s, x) => s + (x[0] === id || x[1] === id ? x[2] : 0), 0);
  const cham = nut.map(n => { const dong = xuongDong(n.ten), r = n.loai === "roi" ? 5 : n.loai === "vai" ? 13 : 7 + Math.min(12, Math.sqrt(bac(n.id)) * 1.7), h = 2 * r + 6 + dong.length * 14; return { ...n, dong, r, w: Math.max(2 * r, ...dong.map(d => d.length * 6.9)), h, lech: h / 2 - r }; });
  const O = Object.fromEntries(cham.map(c => [c.id, c])); xep(cham, noi.map(([a, b]) => [O[a], O[b]]));
  const net = (p, q, i) => { const mx = (p.x + q.x) / 2 + (q.y - p.y) * .1, my = (p.y + q.y) / 2 - (q.x - p.x) * .1; return `<path data-i="${i}" d="M${p.x.toFixed(1)} ${p.y.toFixed(1)}Q${mx.toFixed(1)} ${my.toFixed(1)} ${q.x.toFixed(1)} ${q.y.toFixed(1)}" stroke-width="${Math.min(4, 1 + noi[i][2] / 12)}"/>`; };
  khung.innerHTML = `<svg viewBox="0 0 ${RONG} ${CAO}" role="group" aria-label="Mạng liên kết bộ não"><g class="day">${noi.map(([a, b], i) => net(O[a], O[b], i)).join("")}</g>`
    + cham.map((c, i) => `<g class="cham-nao ${c.mau} ${c.loai}" data-m="${e(c.id)}" tabindex="0" role="button" aria-pressed="false" aria-label="${e(c.ten)}. ${e(c.phu)}" transform="translate(${c.x.toFixed(1)} ${c.y.toFixed(1)})"><title>${e(c.ten)}\n${e(c.phu)}</title><circle class="quang" r="${(c.r * 2.1).toFixed(1)}" style="animation-delay:-${(i * .37 % 4).toFixed(2)}s"/><circle class="nhan-cham" r="${c.r.toFixed(1)}"/><circle class="loi" cx="${(-c.r * .3).toFixed(1)}" cy="${(-c.r * .3).toFixed(1)}" r="${(c.r * .28).toFixed(1)}"/>${c.dong.map((d, k) => `<text y="${(c.r + 15 + k * 14).toFixed(1)}">${e(d)}</text>`).join("")}</g>`).join("") + "</svg>";
  const G = [...khung.querySelectorAll("[data-m]")], P = [...khung.querySelectorAll("path")];
  for (const g of G) { g.onclick = () => khiBam(g.dataset.m); g.onkeydown = ev => { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); khiBam(g.dataset.m); } }; }
  khung.parentElement.scrollLeft = (khung.scrollWidth - khung.parentElement.clientWidth) / 2;
  return (co, canh, chon) => { khung.classList.toggle("co-chon", !!chon); G.forEach(g => { g.classList.toggle("sang", co.has(g.dataset.m)); g.setAttribute("aria-pressed", g.dataset.m === chon); }); P.forEach((p, i) => p.classList.toggle("sang", canh.has(i))); };
}
