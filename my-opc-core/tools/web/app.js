"use strict";
const $ = (s, g = document) => g.querySelector(s), $$ = (s, g = document) => [...g.querySelectorAll(s)];
const THE = $("meta[name=opc-the]").content;
const e = v => String(v ?? "").replace(/[&<>"']/g, k => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[k]));
const TEN_VAI = { brain: "Điều phối", fp: "Kỹ thuật PCCC", qs: "Khối lượng", check: "Trưởng phòng" };
const TT = { moi: ["Mới", ""], dang_lam: ["Đang làm", "xanh"], cho_rfi: ["Chờ RFI", "canh"], cho_duyet: ["Chờ duyệt", "canh"], xong: ["Xong", "tot"] };
const HE = ["Chữa cháy nước", "Báo cháy tự động", "Đèn sự cố & EXIT", "Hút khói & cấp bù"];
const LENH = { xem_dxf: "Xem DXF", dem_dxf: "Đếm DXF", doi_chieu: "Đối chiếu BOQ", phat_sinh: "So phiên bản", ra_soat: "Rà soát fp", kiem_excel: "Dò công thức", sao_luu: "Sao lưu", kiem_cheo_gui: "Gửi kiểm tra chéo", kiem_cheo_tu_dong: "Gọi Antigravity tự động", kiem_cheo_tu_sua: "Sửa các ý đã chọn", kiem_cheo_nhan: "Nhận kết quả kiểm tra", bao_cao_cuoi: "Báo cáo cuối cùng", bao_cao_ppt: "Báo cáo tạm PowerPoint", bao_cao_md: "Báo cáo tạm Markdown" };
const COT = { muc: "Phần", ket_qua: "Kết quả", ma: "Mã", ten: "Tên", quy_cach: "Quy cách", khu_vuc: "Khu vực", don_vi: "Đơn vị", kl_ban_ve: "KL bản vẽ", kl_boq: "KL BOQ", chenh_lech: "Chênh lệch", kl_gom_du_phong: "KL gồm dự phòng", ghi_chu: "Ghi chú", khoi_luong: "Khối lượng", nguon: "Nguồn", canh_bao: "Cảnh báo", ket_luan: "Kết luận AI", muc_do: "Mức", tep: "Tệp", vi_tri: "Vị trí", hien_trang: "Hiện trạng", yeu_cau: "Yêu cầu", van_ban: "Văn bản", dieu_khoan: "Điều khoản", de_xuat: "Đề xuất", doi_thiet_ke: "Đổi thiết kế", anh_huong_chi_phi: "Chi phí", can_cu_moi: "Căn cứ mới", chu_quyet: "Bạn chọn", chu_ly_do: "Lý do", tp_y_kien: "Ý kiến Trưởng phòng", fp_tra_loi: "fp trả lời", fp_ghi_chu: "fp ghi chú", thay_doi: "Thay đổi", kiem_phieu: "Kiểm phiếu", noi_dung: "Nội dung", he: "Hệ", nhom: "Nhóm" };
const mauNhan = s => /DÙNG ĐƯỢC|^ĐÃ ĐẠT|^KHỚP|^ĐẠT|^ĐỦ|Đã duyệt|^Xong$/.test(s) ? "tot" : /HẾT|QUÁ|SAI|THIẾU|SÓT|LỆCH|KHÔNG ĐẠT|Từ chối|TRÙNG|MÃ LẠ|TRƯỢT/.test(s) ? "xau" : "canh";
const nhan = (s, m) => `<span class="nhan ${m ?? mauNhan(String(s))}">${e(s)}</span>`;
const ngay = s => s ? String(s).slice(0, 16).replace("T", " ") : "";
const the = (td, than, phu = "") => `<section class="the"><div class="dau"><h2>${td}</h2><span>${phu}</span></div>${than}</section>`;
const trong = s => `<div class="trong">${s}</div>`;
const bang = (cot, dong) => `<div class="cuon"><table><thead><tr>${cot.map(x => `<th>${x}</th>`).join("")}</tr></thead><tbody>${dong.join("")}</tbody></table></div>`;
const hinh = p => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${p}"/></svg>`;

function bao(s, loi) {
  const d = document.createElement("div"); d.textContent = s; if (loi) d.className = "loi";
  $("#bao").append(d); setTimeout(() => d.remove(), loi ? 12000 : 5000);
}
async function goi(ten, than, tho) {
  let r;
  try {
    r = await fetch("/api/" + ten, than === undefined ? {} : { method: "POST", headers: { "X-OPC-The": THE }, body: tho ? than : JSON.stringify(than) });
  } catch { throw Error("Mất kết nối. Kiểm tra cửa sổ OPC còn mở không."); }
  const d = await r.json(); if (!r.ok) throw Error(d.loi); return d;
}
async function lam(nut, ham) {
  if (nut) nut.disabled = true;
  try { await ham(); } catch (x) { bao(x.message, true); } finally { if (nut) nut.disabled = false; }
}
const tai = (ma, tep) => `/tep?ma=${encodeURIComponent(ma)}&tep=${encodeURIComponent(tep)}`;

const MENU = [
  ["tong-quan", "Tổng quan", "M3 11l9-8 9 8v10h-6v-6H9v6H3z"], ["du-an", "Dự án", "M3 6h7l2 2h9v12H3z"], ["hoan-thien", "Đã hoàn thiện", "M3 4h18v5H3zM5 9v11h14V9M9 14l2 2 4-4"],
  ["so-do", "Sơ đồ tổ chức", "M9 3h6v5H9zM3 16h6v5H3zM15 16h6v5h-6zM12 8v4M6 16v-4h12v4"], ["van-phong", "Văn phòng 3D", "M12 3l9 5v8l-9 5-9-5V8zM3 8l9 5 9-5M12 13v8"], ["viec", "Việc", "M8 6h13M8 12h13M8 18h13M3 6h1M3 12h1M3 18h1"],
  ["giao-viec", "Giao việc", "M12 5v14M5 12h14"], ["cong-cu", "Công cụ", "M4 20l9-9M14 4a5 5 0 006 6l-4 4-6-6z"], null,
  ["bo-nao", "Sơ đồ bộ não", "M6 5a2 2 0 100 4 2 2 0 000-4zM18 4a2 2 0 100 4 2 2 0 000-4zM12 16a2 2 0 100 4 2 2 0 000-4zM8 7l8-1M7 9l4 7M17 8l-4 8"], ["duyet", "Phê duyệt bộ nhớ", "M12 3l8 3v6c0 5-4 8-8 9-4-1-8-4-8-9V6zM9 12l2 2 4-4"], ["tra-cuu", "Tra cứu nhanh", "M11 4a7 7 0 100 14 7 7 0 000-14zM16 16l5 5"],
  ["tieu-chuan", "Tiêu chuẩn", "M5 3h12l2 2v16H5zM8 8h8M8 12h8M8 16h5"], ["bo-nho", "Bộ nhớ & tri thức", "M4 5h7v15H4zM13 5h7v15h-7z"]];
let TQ = null;
const KIEU = { noel: "Giáng sinh", tet: "Tết", khong: "Không" };
let doiTrangTri = () => {};
/** Chưa chọn thì tháng 12 là Giáng sinh, còn lại là Tết như trước. */
const kieuTrangTri = () => { const k = localStorage.getItem("opc-trang-tri"); return KIEU[k] ? k : new Date().getMonth() === 11 ? "noel" : localStorage.getItem("opc-tet") === "0" ? "khong" : "tet"; };
const apTrangTri = () => document.body.dataset.trangTri = kieuTrangTri();
apTrangTri();
async function veMenu() {
  TQ = await goi("tong_quan");
  // Mọi trang chỉ làm với dự án dở dang; dự án đã hoàn thiện nằm riêng ở mục tra cứu.
  TQ.xong = TQ.du_an.filter(d => d.hoan_thien); TQ.du_an = TQ.du_an.filter(d => !d.hoan_thien);
  const dang = location.hash.slice(1).split("/"), cho = TQ.du_an.flatMap(d => d.phieu).filter(p => p.trang_thai === "cho_duyet" && !p._cho_kiem).length;
  const so = { viec: cho, duyet: TQ.de_xuat }, loc = $("#loc")?.value ?? "";
  $("#menu").innerHTML = `<div class="hieu"><span class="logo"><svg viewBox="0 0 64 64" aria-hidden="true"><path fill="#cfe3f5" d="M0 0h64v64H0z"/><path fill="#0b57a4" d="M8 64c0-11 9-17 24-17s24 6 24 17z"/><path fill="#f08a1c" d="M14 64V51l10-4 8 9 8-9 10 4v13z"/><path fill="#fff3b0" d="M18 50l4-2v16h-4zM42 48l4 2v14h-4z"/><path fill="#e3a878" d="M26 40h12v9l-6 7-6-7z"/><path fill="#33231a" d="M17 25h30v9H17z"/><path fill="#f6c89c" d="M19 25h26v9c0 8-6 13-13 13s-13-5-13-13z"/><circle cx="18.500" cy="33" r="3" fill="#f6c89c"/><circle cx="45.500" cy="33" r="3" fill="#f6c89c"/><path d="M23.500 29.500q2.500-1.500 5 0M35.500 29.500q2.500-1.500 5 0" fill="none" stroke="#33231a" stroke-width="1.800" stroke-linecap="round"/><circle cx="26.200" cy="33.500" r="1.900" fill="#16222f"/><circle cx="37.800" cy="33.500" r="1.900" fill="#16222f"/><path d="M27 39.500q5 4 10 0" fill="none" stroke="#8a4a2c" stroke-width="2" stroke-linecap="round"/><path fill="#c8421b" d="M16 24C16 12 23 6 32 6s16 6 16 18z"/><path fill="#a53212" d="M12 23h40q2 0 2 2t-2 2.500H12q-2-.5-2-2.500t2-2z"/><path fill="#e2643c" d="M29.500 5h5v7h-5z"/><path fill="#ffd84a" d="M32 11c.5 2.500 4 4 4 7.500a4 4 0 01-8 0c0-2 1.300-2.500 1.500-4.500 1 .6 1.600 1.200 1.700 2 .8-1.300 1-3 .8-5z"/></svg></span><div><b>DAU-OPC</b><small>Bản 30.12.2026-9</small></div></div>`
    + MENU.map(m => m ? `<a href="#${m[0]}" class="${m[0] === dang[0] && !dang[1] ? "dang" : ""}">${hinh(m[2])}${m[1]}${so[m[0]] ? `<em>${so[m[0]]}</em>` : ""}</a>` : "<h6>BỘ NÃO</h6>").join("")
    + `<h6>DỰ ÁN DỞ DANG</h6><input id="loc" placeholder="Tìm dự án" aria-label="Tìm dự án" value="${e(loc)}">`
    + TQ.du_an.map(d => `<a class="da ${dang[1] === d.ma ? "dang" : ""}" href="#du-an/${encodeURIComponent(d.ma)}"><span class="o-ma">${e(d.ma.slice(0, 2).toUpperCase())}</span>${e(d.ma)}<span class="cham ${["can_ban", "loi"].includes(d.tu_dong.trang_thai) || d.phieu.some(p => p._can_chu_y.length) || d.tep_hong.length ? "cam" : ""}"></span></a>`).join("")
    + `<div class="duoi"><span class="cham" style="display:inline-block;margin:0 6px 0 0"></span>Chạy trên máy này<br>Không gọi API, không phát sinh phí<label>Trang trí <select id="trang-tri">${Object.entries(KIEU).map(([k, x]) => `<option value="${k}" ${k === kieuTrangTri() ? "selected" : ""}>${x}</option>`).join("")}</select></label></div>`;
  $("#trang-tri").onchange = ev => { localStorage.setItem("opc-trang-tri", ev.target.value); apTrangTri(); doiTrangTri(ev.target.value); };
  const l = $("#loc"), f = () => $$("nav .da").forEach(a => a.hidden = !a.textContent.toLowerCase().includes(l.value.toLowerCase())); l.oninput = f; f();
}

const dongViec = (p, da) => `<tr><td class="gon"><code>${e(p.id)}</code></td><td>${e(p.tieu_de || "(chưa đặt tên)")}${p._can_chu_y.map(x => `<br>${nhan(x, "xau")}`).join("")}</td><td>${e(da)}</td><td>${e(TEN_VAI[p.owner] ?? p.owner)}</td><td>${e(p.cap_tham_quyen)}</td><td>${p._khoa ? nhan("Đang khóa", "") + `<br><small>${e(p._khoa)}</small>` : p._cho_kiem ? nhan("Chờ Trưởng phòng", "canh") + `<br><small>${e(p._cho_kiem)}</small>` : (p.phe_duyet?.nguoi && p.phe_duyet.quyet_dinh === "duyet" ? `<small>Trưởng phòng duyệt thay: ${e(p.phe_duyet.ghi_chu)}</small><br>` : "") + nhan(...(p.trang_thai === "cho_duyet" ? ["Chờ bạn duyệt", "canh"] : TT[p.trang_thai] ?? [p.trang_thai, "xau"]))}</td><td class="gon">${e(/^\d/.test(p.han ?? "") ? p.han : "")}</td>`;
const COT_VIEC = ["Mã", "Việc", "Dự án", "Owner", "Cấp", "Trạng thái", "Hạn"];
// Dự án tìm thấy ở nơi khác: có kho chung thì chép vào kho, chưa có thì mở tại chỗ.
const moBan = async (d, ngan = "") => TQ.kho_chung ? (await goi("nhap_vao_kho", { duong_dan: d.goc, ma: d.ma, ngan })).thong_bao : (d.dang_mo || await goi("doi_kho", { duong_dan: d.goc }), `Đã mở ${d.ma} ở ${d.goc}.`);
// Dự án thật nằm trong Thùng rác: hỏi một câu rồi chép về, Thùng rác giữ nguyên.
const cuuRac = async (r, ma, ngan = "") => {
  const d = r.rac_ct.find(x => x.ma.toLowerCase() === ma.toLowerCase() && !x.trong);
  if (!d || !confirm(`Dự án cũ ${d.ma} đang nằm trong Thùng rác:\n${d.cu}\n${d.vong} vòng kiểm, ${d.y} ý chưa xử lý.\n\nBấm OK để chép về và mở. Thùng rác vẫn giữ nguyên.`)) return "";
  bao((await goi("cuu_tu_rac", { o: d.o, ngan })).thong_bao); return d.ma;
};
const chonNgan = so => `<select class="ngan" aria-label="Công ty hoặc người" style="width:auto"><option value="">Chưa xếp</option>${TQ.ngan_tu.map((n, i) => `<option value="${i}" ${i === so ? "selected" : ""}>${e(n)}</option>`).join("")}</select>`;
const TRANG = {
  async "tong-quan"(t) {
    const p = TQ.du_an.flatMap(d => d.phieu.map(x => [x, d.ma])), cho = p.filter(([x]) => x.trang_thai === "cho_duyet" && !x._cho_kiem), rfi = TQ.du_an.flatMap(d => d.rfi).filter(r => r.trang_thai !== "Đóng");
    const lon = Math.max(1, ...TQ.hieu_luc.map(x => x[1])), dung = TQ.hieu_luc.find(x => x[0] === "DÙNG ĐƯỢC")?.[1] ?? 0;
    t.innerHTML = `<h1>Tổng quan</h1><p class="gt">Mọi kết quả trong hệ thống là bản Draft cho tới khi bạn duyệt.</p><div class="so">`
      + [["du-an", TQ.du_an.length, "dự án dở dang"], ["hoan-thien", TQ.xong.length, "dự án đã hoàn thiện"], ["viec", p.filter(([x]) => x.trang_thai !== "xong").length, "việc chưa xong"], ["viec", cho.length, "việc chờ bạn duyệt"], ["du-an", rfi.length, "RFI chưa đóng"], ["duyet", TQ.de_xuat, "đề xuất bộ nhớ"], ["tieu-chuan", dung, "văn bản dùng được"]].map(x => `<a href="#${x[0]}"><b>${x[1]}</b><small>${x[2]}</small></a>`).join("") + "</div>"
      + (x => x.length ? the("Antigravity đã góp ý, chờ bạn xử lý", bang(["Dự án", "Vòng", "Lý do"], x.map(d => `<tr><td><a href="#du-an/${encodeURIComponent(d.ma)}">${e(d.ma)}</a></td><td class="gon">${e(d.tu_dong.vong)}</td><td>${e(d.tu_dong.tin)}</td></tr>`))) : "")(TQ.du_an.filter(d => ["can_ban", "loi"].includes(d.tu_dong.trang_thai)))
      + the("Chờ bạn duyệt", cho.length ? bang(COT_VIEC, cho.map(([x, m]) => dongViec(x, m) + "</tr>")) : trong("Không có việc nào chờ duyệt."), `<a href="#viec">Xem tất cả việc</a>`)
      + `<div class="hai">${the("Hiệu lực tiêu chuẩn", `<div class="than">${TQ.hieu_luc.map(([k, n]) => `<div class="bien"><span>${nhan(k)}</span><i style="width:${n / lon * 40}%"></i><b>${n}</b></div>`).join("")}</div>`)}`
      + the("Hoạt động gần đây", TQ.nhat_ky.length ? bang(["Lúc", "Việc", "Nơi", "Kết quả"], TQ.nhat_ky.map(n => `<tr><td class="gon">${e(n.luc)}</td><td>${e(LENH[n.viec] ?? n.viec)}</td><td>${e(n.noi)}</td><td>${e(n.ket_qua)}</td></tr>`)) : trong("Chưa có hoạt động. Bắt đầu bằng cách tạo một dự án.")) + "</div>";
  },
  async "du-an"(t, ma) {
    if (ma) return chiTiet(t, ma);
    t.innerHTML = `<h1>Dự án</h1><p class="gt">Các dự án còn dở dang. Dự án đã xong nằm ở mục <a href="#hoan-thien">Đã hoàn thiện</a>. Dữ liệu nằm ở <code>${e(TQ.goc)}</code>, ngoài Git. Không để đơn giá, giá thầu hay hợp đồng vào đây.</p>`
      + the("Mở hoặc tạo dự án", `<form class="than hang"><input name="ma" required pattern="[A-Za-z0-9][A-Za-z0-9_\\-]*" placeholder="Ví dụ: DA001" aria-label="Mã dự án" style="max-width:240px">${chonNgan(null)}<button class="chinh">Mở hoặc tạo</button><small>Chỉ cần gõ mã. Mã đã có thì máy tự tìm trên các ổ đĩa và mở dự án cũ; chưa có mới tạo. Chữ không dấu, số, gạch nối, không dùng tên khách hàng.</small></form><div id="kq-tao" aria-live="polite"></div>`)
      + the("Danh sách", TQ.du_an.length ? bang(["Mã", "Việc chưa xong", "RFI mở", "Kết quả kiểm tra", ""], TQ.du_an.map(d => `<tr><td><b>${e(d.ma)}</b></td><td>${d.phieu.filter(p => p.trang_thai !== "xong").length}</td><td>${d.rfi.filter(r => r.trang_thai !== "Đóng").length}</td><td>${d.ket_qua.length}</td><td><a href="#du-an/${encodeURIComponent(d.ma)}">Mở</a></td></tr>`)) : trong("Không có dự án dở dang.")) + `<div id="kho"></div>`;
    if (!TQ.kho_chung) {
      const ds = [...TQ.du_an, ...TQ.xong];
      $("#kho").insertAdjacentHTML("beforebegin", the("Lưu riêng theo công ty hoặc người", `<form id="lap-kho" class="than"><p style="margin-top:0">Dự án đang nằm trong thư mục cài đặt, xóa bản cũ là mất theo. Chuyển sang kho cố định, mỗi bên một thư mục: ${TQ.ngan_tu.map(n => `<b>${e(n)}</b>`).join(", ")}. Máy chép và đối chiếu từng tệp, bản cũ vẫn nguyên.</p><label>Kho cố định<input name="dd" required value="${e(TQ.kho_de_nghi)}"></label>${ds.map(d => `<div class="hang" data-xep="${e(d.ma)}" style="margin:8px 0"><b style="min-width:240px">${e(d.ma)}</b>${chonNgan(d.ngan)}</div>`).join("")}<button class="chinh">Lập kho và chép dự án</button></form>`));
      $("#lap-kho").onsubmit = ev => { ev.preventDefault(); lam(ev.submitter, async () => {
        bao((await goi("tao_kho", { duong_dan: ev.target.dd.value, xep: Object.fromEntries($$("[data-xep]", ev.target).map(x => [x.dataset.xep, $("select", x).value])) })).thong_bao); await ve();
      }); };
    }
    const kho = (await goi("kho_du_an")).kho;
    const bangKho = ds => ds.length ? bang(["Thư mục", "Dự án", "Làm việc gần nhất", ""], ds.map(k => `<tr><td><code>${e(k.goc)}</code></td><td>${k.du_an.map(d => `<b>${e(d.ma)}</b>: ${d.vong} vòng kiểm, ${d.y} ý chưa xử lý`).join("<br>")}</td><td class="gon">${e(ngay(k.luc))}</td><td>${k.dang_mo ? nhan("Đang mở", "tot") : `<button data-kho="${e(k.goc)}">Mở thư mục này</button>`}</td></tr>`)) : "";
    $("#kho").innerHTML = the("Thư mục dự án trên máy", `<p class="than" style="margin:0">Mỗi bản cài có thể còn dữ liệu riêng. Thiếu dự án, vòng kiểm hay góp ý thì gõ <b>mã dự án</b> vào ô dưới rồi bấm <b>Tìm trên cả máy</b>. Hệ thống chỉ tìm và mở, không chép và không xóa.</p>${bangKho(kho)}
      <form class="than hang"><input name="p" placeholder="Mã dự án, hoặc đường dẫn thư mục" aria-label="Mã dự án hoặc đường dẫn" style="flex:1;min-width:240px"><button class="chinh">Tìm trên cả máy</button></form><div id="kq-tim" aria-live="polite"></div>`, `${kho.length} thư mục`);
    const mo = async p => { bao((await goi("doi_kho", { duong_dan: p })).thong_bao); await ve(); };
    const gan = () => $$("[data-kho]", t).forEach(n => n.onclick = () => lam(n, () => mo(n.dataset.kho))); gan();
    $("#kho form").onsubmit = ev => { ev.preventDefault(); const p = ev.target.p.value.trim(); lam(ev.submitter, async () => {
      if (/[\\/]/.test(p)) return mo(p);
      const o = $("#kq-tim"); o.innerHTML = `<p class="than">Đang tìm trên các ổ đĩa, có thể mất tới 3 phút. Giữ nguyên trang này...</p>`;
      let r; try { r = await goi("tim_du_an?ma=" + encodeURIComponent(p)); } catch (x) { o.innerHTML = ""; throw x; }
      o.innerHTML = `<p class="than"><b>${r.kho.length ? `Tìm thấy ${r.kho.length} thư mục. Chọn dòng có số ý chưa xử lý lớn hơn 0:` : "Không tìm thấy trên các ổ đĩa của máy này."}</b>${r.het_gio ? " Đã hết thời gian tìm, có thể còn thư mục chưa quét tới." : ""}${!r.kho.length && !r.rac.length ? " Dự án có thể nằm ở máy khác hoặc ổ rời chưa cắm. Chép thư mục projects từ máy đó sang rồi tìm lại." : ""}</p>${bangKho(r.kho)}`
        + (r.rac.length ? `<div class="than">${nhan("Có trong Thùng rác", "canh")} Mở Recycle Bin, bấm chuột phải vào thư mục, chọn Restore, rồi tìm lại:${r.rac.map(x => `<br><code>${e(x)}</code>`).join("")}</div>` : "");
      gan();
    }); };
    $("form", t).onsubmit = ev => { ev.preventDefault(); const go = ev.target.ma.value.trim(), la = d => d.ma.toLowerCase() === go.toLowerCase(), den = ma => { location.hash = "du-an/" + encodeURIComponent(ma); }; lam(ev.submitter, async () => {
      const san = [...TQ.du_an, ...TQ.xong].find(la);
      if (san && (san.ket_qua.length || san.phieu.some(p => p.tieu_de) || san.rfi.length)) return den(san.ma);
      // Chưa có, hoặc chỉ là bản trống: tìm bản có góp ý trước khi tạo để không sinh dự án trùng mã.
      const o = $("#kq-tao"); o.innerHTML = `<p class="than">Đang tìm ${e(go)} trên các ổ đĩa, có thể mất tới 3 phút. Giữ nguyên trang này...</p>`;
      let r; try { r = await goi("tim_du_an?ma=" + encodeURIComponent(go)); } finally { o.innerHTML = ""; }
      const co = r.kho.flatMap(k => k.du_an.filter(la).map(d => ({ ...d, goc: k.goc, dang_mo: k.dang_mo, luc: k.luc }))).sort((a, b) => b.y - a.y || b.vong - a.vong || String(b.luc).localeCompare(String(a.luc)));
      if (!co[0]?.vong) { const m = await cuuRac(r, go, $("select.ngan", ev.target).value); if (m) return den(m); }
      if (co.length) {
        const d = co[0], trong_ = !d.vong, tin = d.dang_mo ? `Đã mở ${d.ma} ở ${d.goc}.` : await moBan(d, $("select.ngan", ev.target).value);
        bao(`${tin} Có ${d.vong} vòng kiểm, ${d.y} ý chưa xử lý.${trong_ ? ` Bản này CHƯA CÓ góp ý.${r.rac.length ? " Có bản trong Thùng rác: " + r.rac.join("; ") + ". Restore rồi gõ lại mã." : r.het_gio ? " Chưa quét hết ổ đĩa, có thể còn bản khác." : " Máy này không còn bản nào khác có góp ý."}` : ""}${co.length > 1 ? ` Máy còn ${co.length - 1} bản khác cùng mã, xem ở trang Dự án.` : ""}`); return den(d.ma);
      }
      if (san) return den(san.ma); // dự án đang mở còn trống và máy không có bản nào khác
      if (r.rac.length && !confirm(`${go} đang nằm trong Thùng rác:\n${r.rac.join("\n")}\n\nNên bấm Cancel, mở Recycle Bin, chọn Restore rồi gõ lại mã.\nBấm OK nếu vẫn muốn tạo dự án mới trống.`)) return;
      if (!r.rac.length && r.het_gio && !confirm(`Chưa quét hết các ổ đĩa mà chưa thấy ${go}. Bấm OK để tạo dự án mới trống.`)) return;
      const m = await goi("tao_du_an", { ma: go, ngan: $("select.ngan", ev.target).value }); bao("Không thấy dự án cũ trên máy này. " + m.thong_bao); den(m.ma);
    }); };
  },
  async "hoan-thien"(t) {
    const xep = [...TQ.xong].sort((a, b) => b.hoan_thien.localeCompare(a.hoan_thien)), ten = TQ.ngan_tu;
    const sach = d => `<button class="sach" data-ma="${e(d.ma)}" title="${e(d.ma)}, hoàn thiện ${e(d.hoan_thien)}"><b>${e(d.ma)}</b><small>${e(d.hoan_thien.slice(0, 4))}</small></button>`;
    const ke = (n, i) => { const ds = xep.filter(d => d.ngan === i); return i === null && !ds.length ? "" : `<section class="ke k${i ?? "x"}"><h2>${e(n)} <small>${ds.length} dự án</small></h2><div class="hang-sach">${ds.map(sach).join("") || `<span class="ke-trong">Ngăn trống</span>`}</div></section>`; };
    t.innerHTML = `<div class="dau-trang"><div><h1>Đã hoàn thiện</h1><p class="gt">Tủ lưu trữ dự án đã xong. Bấm vào gáy sách để xem. Tệp vẫn ở nguyên chỗ cũ.</p></div><button id="ten-ngan">Đổi tên ngăn</button></div>
      <form id="f-ngan" class="the" hidden><div class="than hang">${ten.map((n, i) => `<input name="n${i}" value="${e(n)}" maxlength="40" required aria-label="Tên ngăn ${i + 1}" style="flex:1;min-width:150px">`).join("")}<button class="chinh">Lưu tên</button></div></form>
      <input id="tim-ma" type="search" placeholder="Tra cứu theo mã, ví dụ: DA001" aria-label="Tìm theo mã dự án" style="margin-bottom:14px"><div id="chi-sach"></div>
      <div class="tu">${ten.map(ke).join("")}${ke("Chưa xếp ngăn", null)}</div><div id="khong-thay" hidden>${trong(TQ.xong.length ? "Không có dự án đã hoàn thiện nào có mã này." : "Tủ chưa có dự án nào. Mở một dự án, chọn ngăn rồi bấm <b>Đánh dấu hoàn thiện</b>.")}</div>`;
    const o = $("#tim-ma"), s = $$(".sach", t), loc = () => { const q = o.value.trim().toLowerCase(); s.forEach(x => x.hidden = !x.dataset.ma.toLowerCase().includes(q)); $("#khong-thay").hidden = s.some(x => !x.hidden); };
    o.oninput = loc; loc();
    s.forEach(n => n.onclick = () => {
      const d = xep.find(x => x.ma === n.dataset.ma); s.forEach(x => x.classList.toggle("dang", x === n));
      $("#chi-sach").innerHTML = the(e(d.ma), `<div class="than hang"><span>${d.phieu.length} việc. Báo cáo cuối: ${d.bao_cao ? `<a target="_blank" href="${tai(d.ma, d.bao_cao)}">${e(d.bao_cao.split("/").pop())}</a>` : "chưa lập"}</span><label class="hang" style="margin:0">Xếp vào ${chonNgan(d.ngan)}</label><a class="nut chinh" href="#du-an/${encodeURIComponent(d.ma)}">Mở dự án</a></div>`, `Hoàn thiện ${e(d.hoan_thien)}`);
      $("#chi-sach select").onchange = ev => lam(ev.target, async () => { bao((await goi("xep_ngan", { du_an: d.ma, ngan: ev.target.value })).thong_bao); await ve(); });
    });
    $("#ten-ngan").onclick = () => $("#f-ngan").hidden = !$("#f-ngan").hidden;
    $("#f-ngan").onsubmit = ev => { ev.preventDefault(); lam(ev.submitter, async () => { bao((await goi("doi_ten_ngan", { ten: $$("input", ev.target).map(x => x.value) })).thong_bao); await ve(); }); };
  },
  async "so-do"(t) {
    const d = await goi("tai_lieu"), v = { brain: ["Chia việc, theo dõi RFI, tổng hợp báo cáo", "Không kết luận kỹ thuật, không tự tính"], fp: ["Rà soát quy chuẩn, giải pháp, bản vẽ PCCC", "Không làm giá, không sửa BOQ"], qs: ["Bóc tách, chuẩn hóa BOQ, phát sinh", "Không sửa giải pháp kỹ thuật, không bịa đơn giá"], check: ["Kiểm trước khi trình bạn duyệt, xác nhận hoàn thiện trước báo cáo cuối", "Không duyệt thay bạn, không sửa số để cho khớp"] };
    const dem = k => TQ.du_an.flatMap(x => x.phieu).filter(p => p.owner === k && p.trang_thai !== "xong").length;
    t.innerHTML = `<h1>Sơ đồ tổ chức</h1><p class="gt">Bạn giữ mọi quyết định. Mỗi việc chỉ có một Owner.</p><div class="sd"><div class="hop chu"><b>Chủ OPC</b><br>Duyệt L2, quyết định L3</div><div class="vai">`
      + Object.entries(v).map(([k, x]) => `<div class="hop"><h2>${TEN_VAI[k]}</h2><small><code>${k}</code> · ${dem(k)} việc chưa xong</small><p>${x[0]}</p><p style="color:var(--mo)">${x[1]}</p></div>`).join("") + "</div></div><br>"
      + the("Bốn cấp thẩm quyền", bang(["Cấp", "AI được làm gì", "Ví dụ"], [["L0", "Tự làm", "Đọc bản vẽ, thống kê, soạn Draft và RFI"], ["L1", "Làm trên bản copy rồi báo cáo", "Sửa công thức, chạy đếm và đối chiếu"], ["L2", "Đề xuất, chờ bạn duyệt", "Đổi cỡ ống, đổi giải pháp, ghi file chính, nâng bài học"], ["L3", "Không làm", "Chốt giá, gửi báo giá, ký hợp đồng, ký hồ sơ PCCC"]].map(r => `<tr>${r.map(x => `<td>${x}</td>`).join("")}</tr>`)))
      + d.vai.map(x => `<details class="the"><summary class="than">Quy định chi tiết: ${TEN_VAI[x.vai]}</summary><div class="than"><pre>${e(x.noi_dung)}</pre></div></details>`).join("");
  },
  async "van-phong"(t) {
    const net = () => localStorage.getItem("opc-net") ?? "auto";
    t.innerHTML = `<h1>Văn phòng 3D</h1><p class="gt">Vị trí nhân vật lấy từ trạng thái phiếu việc, không phải AI đang chạy trực tiếp. Kéo để xoay quanh nhà, giữ chuột phải rồi kéo để dời góc nhìn ra sân, lăn chuột để phóng to, bấm tên để xem việc. <label style="display:inline-flex;align-items:center;gap:6px">Độ nét <select id="net" style="width:auto">${[["auto", "Như ảnh render khi đứng yên"], ["dong", "Luôn chuyển động"], ["nhe", "Nhẹ, cho máy yếu"]].map(([k, x]) => `<option value="${k}" ${k === net() ? "selected" : ""}>${x}</option>`).join("")}</select></label></p><div class="vp"></div><div id="nv"></div>`;
    $("#net", t).onchange = ev => { localStorage.setItem("opc-net", ev.target.value); ve(); };
    const V = await import("/van-phong.js"), khung = $(".vp", t); let tt = V.trangThai(TQ.du_an), vai = Object.keys(tt).find(k => tt[k].tt === "cho_duyet") ?? "qs", ham = () => {};
    const xem = k => { vai = k; $("#nv").innerHTML = the(TEN_VAI[k], tt[k].viec.length ? bang(COT_VIEC, tt[k].viec.map(p => dongViec(p, p.du_an) + "</tr>")) : trong(`Không có việc nào. <a href="#giao-viec">Giao việc</a>`), `${V.CHU[tt[k].tt]} · <a href="#viec">Duyệt và cập nhật</a>`); };
    try { const v = V.moVanPhong(khung, xem, kieuTrangTri(), net()); ham = v.capNhat; doiTrangTri = v.trangTri; } catch {
      khung.remove(); $("#nv").insertAdjacentHTML("beforebegin", the("Máy này không hiển thị được 3D", `<div class="than hang">${Object.keys(tt).map(k => `<button data-v="${k}">${TEN_VAI[k]}: ${V.CHU[tt[k].tt]}</button>`).join("")}</div>`));
      $$("[data-v]", t).forEach(n => n.onclick = () => xem(n.dataset.v));
    }
    ham(tt); xem(vai);
    const hen = setInterval(async () => {
      if (!$("#nv", t) || !location.hash.startsWith("#van-phong")) return clearInterval(hen);
      if ($("#menu").contains(document.activeElement)) return; // đang gõ tìm dự án
      try { await veMenu(); tt = V.trangThai(TQ.du_an); ham(tt); xem(vai); } catch { /* mất kết nối tạm thời, lần sau thử lại */ }
    }, 20000);
  },
  async viec(t) {
    const ds = TQ.du_an.flatMap(d => d.phieu.map(p => [p, d.ma])), tt = ["cho_duyet", "dang_lam", "moi", "cho_rfi", "xong"]; ds.sort((a, b) => tt.indexOf(a[0].trang_thai) - tt.indexOf(b[0].trang_thai));
    t.innerHTML = `<h1>Việc</h1><p class="gt">Bước 1: Trưởng phòng kiểm tra đến khi hết lỗi. Bước 2: bạn duyệt ở đây. Ý do kiểm tra chéo nêu thì duyệt từng ý ở trang dự án.</p>` + the("Tất cả việc", ds.length ? bang([...COT_VIEC, "Thao tác"], ds.map(([p, m], i) => dongViec(p, m) + `<td data-i="${i}"><div class="hang">${p._khoa ? `<button data-q="tu_choi">Bỏ phiếu này</button>` : p.kiem_cheo && p.trang_thai === "cho_duyet" ? `<a class="nut chinh" href="#du-an/${encodeURIComponent(m)}">Duyệt từng ý</a>` : p.trang_thai === "cho_duyet" ? `${p._cho_kiem ? `<a class="nut chinh" href="#du-an/${encodeURIComponent(m)}">Gửi Trưởng phòng kiểm</a>` : `<button data-q="duyet" class="chinh">Duyệt</button>`}<button data-q="sua_lai">Sửa lại</button><button data-q="tu_choi">Từ chối</button>` : `<select aria-label="Trạng thái ${e(p.id)}">${Object.entries(TT).map(([k, x]) => `<option value="${k}" ${k === p.trang_thai ? "selected" : ""}>${x[0]}</option>`).join("")}</select>${p.phe_duyet?.nguoi && p.phe_duyet.quyet_dinh === "duyet" && p.trang_thai !== "xong" ? `<button data-q="thu_hoi">Thu hồi duyệt</button>` : ""}`}<button data-chep>Chép lệnh cho Claude</button></div></td></tr>`)) : trong(`Chưa có việc. <a href="#giao-viec">Giao việc đầu tiên</a>`), `${ds.length} việc`);
    const cua = n => ds[n.closest("[data-i]").dataset.i], gui = (n, b) => lam(n, async () => { const [p, m] = cua(n); try { bao((await goi("cap_nhat_viec", { du_an: m, tep: p._tep, ...b })).thong_bao); } finally { await ve(); } });
    $$("[data-q]", t).forEach(n => n.onclick = () => { const q = n.dataset.q, g = q === "duyet" ? "" : prompt("Ghi chú cho quyết định này:"); if (g !== null) gui(n, { quyet_dinh: q, ghi_chu: g }); });
    $$("td select", t).forEach(n => n.onchange = () => gui(n, { trang_thai: n.value })); $$("[data-chep]", t).forEach(n => n.onclick = () => chep(lenhClaude(...cua(n))));
  },
  async "giao-viec"(t) {
    t.innerHTML = `<h1>Giao việc</h1><p class="gt">Phiếu lưu trong dự án. Sau đó chép lệnh sang Claude để thực hiện trong gói đang có, không gọi API tính phí.</p>`
      + (TQ.du_an.length ? the("Phiếu việc mới", `<form class="than"><div class="hai"><div><label>Tên việc<input name="tieu_de" required maxlength="160" placeholder="Đối chiếu sprinkler tầng 1 với BOQ"></label><label>Mục tiêu <small>kết quả bạn muốn nhận</small><textarea name="muc_tieu" rows="5"></textarea></label><label>Hạn<input type="date" name="han"></label></div><div><label>Dự án<select name="du_an">${TQ.du_an.map(d => `<option>${e(d.ma)}</option>`).join("")}</select></label><label>Owner<select name="owner">${Object.entries(TEN_VAI).map(([k, x]) => `<option value="${k}" ${k === "qs" ? "selected" : ""}>${x} (${k})</option>`).join("")}</select></label><label>Cấp thẩm quyền<select name="cap"><option value="L0">L0: đọc, thống kê, soạn Draft</option><option value="L1">L1: làm trên bản copy</option><option value="L2">L2: cần bạn duyệt trước</option></select></label><b>Hệ trong phạm vi</b><div class="chon">${HE.map(h => `<label><input type="checkbox" name="he" value="${e(h)}">${e(h)}</label>`).join("")}</div></div></div><button class="chinh">Tạo phiếu và chép lệnh</button></form>`) : the("Chưa có dự án", trong(`<a href="#du-an">Tạo dự án trước</a>`)));
    const f = $("form", t); if (f) f.onsubmit = ev => { ev.preventDefault(); lam(ev.submitter, async () => { const b = Object.fromEntries(new FormData(f)); b.he = new FormData(f).getAll("he"); const r = await goi("giao_viec", b); await chep(lenhClaude({ ...b, id: r.id, _tep: `01_lam_viec/${r.id}.yaml` }, b.du_an), r.thong_bao + " Lệnh đã chép, dán vào Claude."); location.hash = "viec"; }); };
  },
  async "cong-cu"(t) { t.innerHTML = `<h1>Công cụ</h1><p class="gt">Chọn dự án để chạy.</p>` + the("Dự án", TQ.du_an.length ? `<div class="than hang">${TQ.du_an.map(d => `<a class="nut" href="#du-an/${encodeURIComponent(d.ma)}">${e(d.ma)}</a>`).join("")}</div>` : trong(`<a href="#du-an">Tạo dự án trước</a>`)); },
  async "bo-nao"(t) {
    const d = await goi("bo_nao"), nut = Object.fromEntries(d.nut.map(n => [n.id, n])), cot = i => d.nut.filter(n => n.cot === i), bac = id => d.noi.reduce((s, x) => s + (x[0] === id || x[1] === id ? x[2] : 0), 0);
    const ten = n => n.cot ? n.ten : TEN_VAI[n.ten], bai = cot(1), cho = bai.filter(n => n.id.startsWith("dx:")), hoc = bai.filter(n => n.id.startsWith("bh:")), vb = cot(2).sort((a, b) => bac(b.id) - bac(a.id)), dung = vb.filter(n => n.nhan === "DÙNG ĐƯỢC");
    const phu = n => n.cot === 0 ? (k => `${k.filter(x => x[1].startsWith("bh:")).length} đã duyệt, ${k.filter(x => x[1].startsWith("dx:")).length} chờ`)(d.noi.filter(x => x[0] === n.id)) : n.cot === 3 ? `${n.tri_so} trị số, ${n.ra_soat} ý rà soát` : n.nhan;
    const o = n => `<button data-n="${e(n.id)}" class="${n.nhan ? mauNhan(n.nhan) : "goc"}" aria-pressed="false"><b>${e(ten(n))}</b><small>${e(phu(n))}</small></button>`;
    const roi = vb.filter(n => !bac(n.id)), lien = vb.filter(n => bac(n.id));
    t.innerHTML = `<h1>Sơ đồ bộ não thứ hai</h1><p class="gt">Vẽ từ bộ nhớ và sổ tiêu chuẩn đang dùng. Bấm một ô để xem nó nối với gì; bấm lại để bỏ chọn.</p><div class="so">`
      + [["duyet", cho.length, "bài học chờ bạn duyệt"], ["bo-nho", hoc.length, "bài học đã vào bộ nhớ"], ["tieu-chuan", `${dung.length}/${vb.length}`, "văn bản dùng được"], ["tra-cuu", cot(3).reduce((s, n) => s + n.tri_so, 0), "trị số tra cứu"]].map(x => `<a href="#${x[0]}"><b>${x[1]}</b><small>${x[2]}</small></a>`).join("") + "</div>"
      + `<p class="chu-giai">${nhan("Dùng được", "tot")} ${nhan("Chờ duyệt, chưa đối chiếu", "canh")} ${nhan("Hết hiệu lực, quá hạn", "xau")} <span class="cham-chu" style="background:#5aa9f5"></span>Vai trò <span class="cham-chu" style="background:#a895f5"></span>Tri thức theo hệ. Chấm càng to, đường càng đậm thì càng nhiều trị số, ý rà soát dựa vào.</p><div class="hang kieu-nao" role="group" aria-label="Kiểu xem"><button data-kieu="mang">Mạng nơ-ron</button><button data-kieu="cot">Dạng cột</button></div><div class="mang-cuon"><div class="mang"></div></div><div class="kieu-cot"><div class="nao-cuon"><div class="nao"><svg aria-hidden="true"></svg>`
      + [["Vai trò", cot(0).map(o).join("")], ["Bài học", bai.map(o).join("") || "<p>Chưa có bài học nào.</p>"], ["Văn bản căn cứ", lien.map(o).join("")], ["Tri thức theo hệ", cot(3).map(o).join("")]].map(x => `<div><h2>${x[0]}</h2>${x[1]}</div>`).join("") + "</div></div>"
      + (roi.length ? `<details class="the roi"><summary class="than">${roi.length} văn bản có trong sổ, chưa nối với phần nào</summary><div class="than nao">${roi.map(o).join("")}</div></details>` : "") + "</div>"
      + `<section class="the ct" id="ct" aria-live="polite" hidden></section>`;
    const khung = $(".nao", t), svg = $("svg", khung), O = Object.fromEntries($$("[data-n]", t).map(b => [b.dataset.n, b])); let chon = "";
    const net = () => {
      const g = khung.getBoundingClientRect(); svg.setAttribute("width", g.width); svg.setAttribute("height", g.height);
      svg.innerHTML = d.noi.map(([a, b, n], i) => { const p = O[a].getBoundingClientRect(), q = O[b].getBoundingClientRect(), x = p.right - g.left, y = p.top + p.height / 2 - g.top, u = q.left - g.left, v = q.top + q.height / 2 - g.top, m = (x + u) / 2; return `<path data-i="${i}" d="M${x} ${y}C${m} ${y} ${m} ${v} ${u} ${v}" stroke-width="${Math.min(6, 1.2 + n / 7)}"/>`; }).join(""); to();
    };
    // Đi thẳng về hai phía của ô đang chọn, không vòng ngược, để không sáng cả sơ đồ.
    const day = () => { const co = new Set([chon]), canh = new Set(); for (const [tu, den] of [[0, 1], [1, 0]]) { let q = [chon]; while (q.length) { const k = q.pop(); d.noi.forEach((x, i) => { if (x[tu] === k) { canh.add(i); co.add(x[den]); q.push(x[den]); } }); } } return [co, canh]; };
    const to = () => { const [co, canh] = day(); khung.classList.toggle("co-chon", !!chon); for (const k in O) { O[k].classList.toggle("sang", co.has(k)); O[k].setAttribute("aria-pressed", k === chon); } $$("path", svg).forEach((p, i) => p.classList.toggle("sang", canh.has(i))); toMang(co, canh, chon); };
    let toMang = () => {};
    const xem = () => {
      const n = nut[chon]; $("#ct").hidden = !n; if (!n) return;
      const ke = d.noi.filter(x => x[0] === chon || x[1] === chon).map(x => [nut[x[0] === chon ? x[1] : x[0]], x[2]]).sort((a, b) => b[1] - a[1]);
      const di = n.cot === 1 ? (chon.startsWith("dx:") ? ["duyet", "Đọc và duyệt"] : ["bo-nho", "Mở bộ nhớ"]) : [["bo-nho", "Mở bộ nhớ"], 0, ["tieu-chuan", "Mở sổ tiêu chuẩn"], ["tra-cuu", "Mở tra cứu"]][n.cot];
      $("#ct").innerHTML = `<div class="dau"><h2>${e(ten(n))}</h2>${n.nhan ? nhan(n.nhan) : ""}<span><a href="#${di[0]}">${di[1]}</a> <button id="dong-ct" aria-label="Đóng">✕</button></span></div><div class="than">${[n.mo_ta, n.ly_do, n.ra_lai && !String(n.ly_do).includes(n.ra_lai) ? `Hạn rà lại ${n.ra_lai}` : "", n.cot === 3 ? phu(n) : ""].filter(Boolean).map(x => `<p>${e(x)}</p>`).join("")}<p><b>Nối với:</b> ${ke.length ? ke.map(([k, s]) => e(ten(k)) + (n.cot + k.cot === 5 ? ` (${s})` : "")).join(", ") : "chưa có gì"}</p>${n.noi_dung ? `<pre>${e(n.noi_dung.replace(/^##.*\n|```yaml[\s\S]*?```\n?/gm, "").trim())}</pre>` : ""}</div>`;
    };
    $("#ct").onclick = ev => { if (ev.target.id === "dong-ct") { chon = ""; to(); xem(); } };
    const bam = k => { chon = chon === k ? "" : k; to(); xem(); };
    for (const k in O) O[k].onclick = () => bam(k);
    const { veMang } = await import("/nao.js");
    toMang = veMang($(".mang", t), d.nut.map(n => ({ id: n.id, ten: ten(n), phu: phu(n), mau: n.nhan ? mauNhan(n.nhan) : "goc", loai: ["vai", "bai", bac(n.id) ? "vb" : "roi", "he"][n.cot] })), d.noi, bam);
    const kieu = k => { localStorage.setItem("opc-nao", k); $(".mang-cuon", t).hidden = k !== "mang"; $(".kieu-cot", t).hidden = k !== "cot"; $$("[data-kieu]", t).forEach(b => b.setAttribute("aria-pressed", b.dataset.kieu === k)); };
    $$("[data-kieu]", t).forEach(b => b.onclick = () => kieu(b.dataset.kieu)); kieu(localStorage.getItem("opc-nao") === "cot" ? "cot" : "mang");
    xem(); const theo = new ResizeObserver(() => khung.isConnected ? net() : theo.disconnect()); theo.observe(khung);
  },
  async duyet(t) {
    const d = await goi("de_xuat");
    t.innerHTML = `<div class="dau-trang"><div><h1>Phê duyệt bộ nhớ</h1><p class="gt">Bài học được đề xuất vào bộ nhớ vai trò (cấp L2). Hệ thống kiểm tra trước, bạn đọc rồi duyệt. Khi duyệt: ghi vào bộ nhớ và commit trên máy này, không tự đẩy lên GitHub.</p></div><div class="hang"><button id="het">Chọn mọi mục hợp lệ</button><button id="ok" class="chinh" disabled>Duyệt mục đã chọn</button></div></div>`
      + (d.cho.length ? d.cho.map((x, i) => the(`<label style="margin:0;display:flex;align-items:center"><input type="checkbox" data-i="${i}" ${x.loi.length ? "disabled" : ""}>${e(x.tieu_de)}</label>`, `<div class="than">${x.loi.map(l => nhan(l, "xau")).join(" ")}<pre>${e(x.noi_dung)}</pre><p><button data-bo="${i}">Từ chối</button></p></div>`, `${nhan(x.loi.length ? "Chưa đạt kiểm tra" : "Hợp lệ", x.loi.length ? "xau" : "tot")} ${e(x.id)} → ${e(x.vai)}`)).join("") : `<section class="the">${trong("<b>Không có đề xuất nào đang chờ</b><br>AI gửi đề xuất theo mẫu <code>templates/de-xuat-bo-nho.md</code> vào <code>memory/de-xuat/</code>")}</section>`)
      + the("Lịch sử", d.lich_su.length ? bang(["Quyết định", "Bài học", "Đích", "Lúc"], d.lich_su.map(h => `<tr><td>${nhan(h.quyet_dinh)}</td><td><b>${e(h.tieu_de)}</b><br><code>${e(h.id)}</code>${h.ly_do ? "<br>" + e(h.ly_do) : ""}</td><td><code>${e(h.dich)}</code></td><td class="gon">${e(h.luc)}</td></tr>`)) : trong("Chưa có quyết định nào."), `${d.lich_su.length} mục`);
    const o = $$("[data-i]", t), xem = () => $("#ok").disabled = !o.some(x => x.checked); o.forEach(x => x.onchange = xem);
    $("#het").onclick = () => { o.forEach(x => x.checked = !x.disabled); xem(); };
    $("#ok").onclick = ev => lam(ev.target, async () => { const c = o.filter(x => x.checked).map(x => d.cho[x.dataset.i]); bao((await goi("duyet_bo_nho", { tep: c.map(x => x.tep), noi_dung: Object.fromEntries(c.map(x => [x.tep, x.noi_dung])) })).thong_bao); await ve(); });
    $$("[data-bo]", t).forEach(n => n.onclick = () => { const l = prompt("Lý do từ chối:"); if (l) lam(n, async () => { bao((await goi("tu_choi_bo_nho", { tep: d.cho[n.dataset.bo].tep, ly_do: l })).thong_bao); await ve(); }); });
  },
  async "tra-cuu"(t) {
    const d = (await goi("tra_cuu")).dong, he = [...new Set(d.map(x => x.he))];
    t.innerHTML = `<h1>Tra cứu nhanh</h1><p class="gt">Trị số trích từ các bản tiêu chuẩn bạn cung cấp. Mở nguyên văn điều khoản trước khi ghi vào hồ sơ.</p><div class="hang" style="margin-bottom:14px"><input id="tim" placeholder="Tìm: đầu báo khói, sprinkler, 5.2.22..." aria-label="Tìm trị số" style="max-width:360px"><select id="he" aria-label="Hệ" style="max-width:220px"><option value="">Tất cả hệ</option>${he.map(h => `<option>${e(h)}</option>`).join("")}</select></div>`
      + the("Trị số", bang(["Hệ", "Nội dung", "Trị số", "Căn cứ", "Hiệu lực"], d.map(x => `<tr data-he="${e(x.he)}"><td>${e(x.he)}</td><td>${e(x.noi_dung)}${x.dieu_kien ? `<br><small>${e(x.dieu_kien)}</small>` : ""}</td><td class="gia">${e(x.gia_tri)} ${e(x.don_vi)}</td><td>${e(x.dieu_khoan)}<br><small class="gon">${e(x.van_ban)}</small></td><td>${nhan(x.nhan)}</td></tr>`)), `<span id="dem"></span>`);
    const dong = $$("tbody tr", t), khong = s => s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/đ/g, "d"), chu = dong.map(r => khong(r.textContent));
    const loc = () => { const w = khong($("#tim").value).split(/\s+/), h = $("#he").value; let n = 0; dong.forEach((r, i) => { r.hidden = !(w.every(x => chu[i].includes(x)) && (!h || r.dataset.he === h)); n += !r.hidden; }); $("#dem").textContent = `${n}/${dong.length} dòng`; };
    $("#tim").oninput = $("#he").onchange = loc; loc();
  },
  async "tieu-chuan"(t) {
    const d = await goi("tieu_chuan"), tepTc = ds => ds.map(f => `<div><a target="_blank" href="/tep?kho=tieu_chuan&tep=${encodeURIComponent(f)}">${e(f.split("/").pop())}</a></div>`).join("");
    t.innerHTML = `<h1>Tiêu chuẩn</h1><p class="gt">Chỉ mục có nhãn DÙNG ĐƯỢC mới làm căn cứ chính thức. Tải tệp lên thì văn bản chưa đổi sang DÙNG ĐƯỢC ngay: phải có người đọc và đối chiếu hiệu lực trước. Chép lệnh đối chiếu để giao Claude, hoặc gửi thẳng tệp đó vào khung chat Claude.</p><input type="file" id="tep-tc" accept=".pdf,.doc,.docx" multiple hidden>`
      + the("Thư viện trên máy bạn", `<div class="than"><form class="hang"><input name="tv" value="${e(d.thu_vien)}" aria-label="Đường dẫn thư viện" style="max-width:520px"><button>Lưu đường dẫn</button></form>${d.co_thu_vien ? `<p><input id="tim" placeholder="Tìm trong ${d.tep.length} tệp" aria-label="Tìm tệp"></p><div class="chon" id="tv">${d.tep.map(f => `<label><a target="_blank" href="/tep?kho=thu_vien&tep=${encodeURIComponent(f)}">${e(f)}</a></label>`).join("")}</div>` : `<p>${nhan("Chưa thấy thư mục này trên máy", "canh")}</p>`}</div>`)
      + the("Sổ hiệu lực", bang(["Văn bản", "Tình trạng", "Ghi chú", "Hạn rà lại", "Tệp đã tải lên"], d.so.map(x => `<tr><td><b>${e(x.so_hieu)}</b><br><small>${e(x.ten)}</small></td><td>${nhan(x.nhan)}</td><td>${e(x.nhan === "DÙNG ĐƯỢC" ? x.ghi_chu : x.ly_do)}</td><td class="gon">${e(x.ra_lai)}</td><td>${tepTc(x.tep)}<button data-tc="${e(x.so_hieu)}">${x.tep.length ? "Tải thêm" : "Tải lên"}</button>${x.tep.length && x.nhan !== "DÙNG ĐƯỢC" ? ` <button data-doc="${e(x.so_hieu)}">Chép lệnh đối chiếu</button>` : ""}</td></tr>`)), `${d.so.length} văn bản`)
      + the("Văn bản chưa có trong sổ", `<div class="than">${tepTc(d.tep_khac)}<button data-tc="">Tải lên</button></div>`);
    let cho = ""; $$("[data-tc]", t).forEach(b => b.onclick = () => { cho = b.dataset.tc; $("#tep-tc").value = ""; $("#tep-tc").click(); });
    $("#tep-tc").onchange = ev => { const ds = [...ev.target.files]; lam(null, async () => { try { for (const f of ds) bao((await goi(`tai_tieu_chuan?so_hieu=${encodeURIComponent(cho)}&ten=${encodeURIComponent(f.name)}`, f, true)).thong_bao); } finally { await ve(); } }); };
    $$("[data-doc]", t).forEach(b => b.onclick = () => { const x = d.so.find(s => s.so_hieu === b.dataset.doc); chep(`Đối chiếu ${x.so_hieu} với bản gốc: ${x.tep.map(f => `projects/_he-thong/tieu-chuan/${f}`).join("; ")}.\nĐọc my-opc-core/AGENTS.md trước. Kiểm số hiệu, tên, ngày hiệu lực, văn bản thay thế và các điều khoản đang trích trong registry/tra-cuu.csv, nêu số trang. Lập bảng đề xuất sửa registry/tieu-chuan.csv, chờ tôi duyệt rồi mới sửa. Không đọc được thì nói rõ.`); });
    $("form", t).onsubmit = ev => { ev.preventDefault(); lam(ev.submitter, async () => { bao((await goi("luu_cau_hinh", { thu_vien: ev.target.tv.value })).thong_bao); await ve(); }); };
    const i = $("#tim"); if (i) i.oninput = () => $$("#tv label").forEach(l => l.hidden = !l.textContent.toLowerCase().includes(i.value.toLowerCase()));
  },
  async "bo-nho"(t) {
    const [b, l] = [await goi("bo_nho"), await goi("tai_lieu")];
    t.innerHTML = `<h1>Bộ nhớ & tri thức</h1><p class="gt">Bài học đã được bạn duyệt, lưu bằng Markdown. Mở được bằng Obsidian ở thư mục <code>my-opc-core</code>.</p>`
      + b.vai.map(v => the(`${TEN_VAI[v.vai]} <code>${v.vai}</code>`, `<div class="than">${v.xet.map(x => `<p><code>${e(x[0])}</code> ${nhan(x[1])} ${e(x[2])}</p>`).join("")}<pre>${e(v.noi_dung)}</pre></div>`, `${v.xet.length} bài học`)).join("")
      + `<details class="the"><summary class="than">Hiến pháp OPC</summary><div class="than"><pre>${e(l.hien_phap)}</pre></div></details>`;
  }
};
const lenhClaude = (p, ma) => `Làm việc ${p.id} của dự án ${ma}: ${p.tieu_de}\nPhiếu việc: projects/${ma}/${p._tep}\nĐọc my-opc-core/AGENTS.md và phiếu trước khi làm. Kết quả là Draft, lưu trong projects/${ma}/.`;
async function chep(s, ok = "Đã chép lệnh. Dán vào Claude.") { try { await navigator.clipboard.writeText(s); bao(ok); } catch { prompt("Chép dòng này rồi dán vào Claude:", s.replace(/\n/g, " ")); } }

async function chiTiet(t, ma) {
  const d = await goi("chi_tiet?ma=" + encodeURIComponent(ma)), co = (...duoi) => d.tep.map(x => x.tep).filter(x => !/^(_BAK|00_goc|05_kiem_cheo)\//.test(x) && duoi.some(k => x.toLowerCase().endsWith(k)));
  const kl = co(".csv").filter(x => /\/kl-[^/]*$/.test(x)), khac = co(".xlsx", ".csv").filter(x => x.startsWith("01_"));
  const mot = (ten, tieu, ds) => `<label>${tieu}<select name="${ten}">${ds.map(x => `<option>${e(x)}</option>`).join("") || '<option value="">Chưa có tệp phù hợp, tải lên ở trên</option>'}</select></label>`;
  const nhieu = (ten, tieu, ds) => `<b>${tieu}</b><div class="chon">${ds.map(x => `<label><input type="checkbox" name="${ten}" value="${e(x)}">${e(x)}</label>`).join("") || "Chưa có. Chạy Đếm DXF trước."}</div>`;
  const choKiem = d.phieu.filter(p => p.owner !== "qs" && !p._khoa && (p._cho_kiem || (p.phan && p.trang_thai !== "xong"))), laQs = x => /\.(xlsx|csv)$/i.test(x) && (/^0[12]_/.test(x) || /boq|khoi[-_ ]?luong|khối lượng|checklist|(^|[-_ ])(kl|vo|qs)[-_ .]/i.test(x.split("/").pop()));
  const coDeBai = Object.values(d.de_bai).some(Boolean), dsY = [...d.loi_mo, ...d.khong_nhan], choY = d.loi_mo.filter(x => !x.chu_quyet).length;
  const nho = k => localStorage.getItem("opc-gui-" + k);
  const CC = {
    xem_dxf: ["Liệt kê block và layer trong bản vẽ.", mot("dxf", "Bản vẽ DXF", co(".dxf"))],
    dem_dxf: ["Đếm theo bảng <code>02_doi_chieu/anh-xa.csv</code>. Lần đầu chạy sẽ tạo bảng trống để bạn điền.", mot("dxf", "Bản vẽ DXF", co(".dxf")) + `<label>Khu vực/tầng <small>viết đúng như trong BOQ</small><input name="khu_vuc" placeholder="Tầng 1"></label><label>Khung cần đếm <small>x1,y1,x2,y2; để trống là toàn bộ Model</small><input name="khung"></label>`],
    doi_chieu: ["So khối lượng bản vẽ với BOQ, tìm thiếu, lệch và vật tư phụ sót.", nhieu("ban_ve", "Khối lượng bản vẽ, đủ các tầng", kl) + mot("boq", "File BOQ, không có đơn giá", khac)],
    phat_sinh: ["So khối lượng hai phiên bản để lập danh sách phát sinh.", nhieu("cu", "Bản cũ", kl) + nhieu("moi", "Bản mới", kl)],
    ra_soat: ["Kiểm phiếu rà soát kỹ thuật và thông số lệch giữa các tài liệu.", mot("xlsx", "Phiếu rà soát", co(".xlsx").filter(x => x.startsWith("01_")))],
    kiem_excel: ["Dò số gõ đè, công thức lệch, SUM thiếu dòng. Chỉ in vị trí ô, không in giá trị.", mot("xlsx", "File Excel", co(".xlsx").filter(x => x.startsWith("01_")))],
    sao_luu: ["Tạo bản _BAK có kiểm tra khớp. Bắt buộc trước khi sửa file chính.", mot("tep", "Tệp cần sao lưu", d.tep.map(x => x.tep).filter(x => x.startsWith("01_")))],
    kiem_cheo_gui: ["Máy đã chọn sẵn bản mới nhất của hồ sơ thiết kế. Bản gốc không bị đụng tới; BOQ và khối lượng không gửi.", `<details class="de-bai" ${coDeBai ? "" : "open"}><summary><b>Đề bài cho Antigravity</b> ${coDeBai ? nhan("Đã có", "tot") : nhan("Chưa ghi", "canh")}</summary><p>Ghi càng rõ, Antigravity càng ít nêu ý sai hoặc thừa. Không ghi giá, tên khách hàng. Máy nhớ cho lần sau.</p>${[["yeu_cau", "Yêu cầu của chủ đầu tư", "Ví dụ: chỉ làm chữa cháy sprinkler, tận dụng bể nước có sẵn"], ["quy_mo", "Quy mô, công năng công trình", "Diện tích, số tầng, chiều cao, công năng, hạng cháy"], ["pham_vi", "Phạm vi thiết kế, phần không làm", "Hệ nào làm, hệ nào không xét"], ["da_chot", "Điều đã chốt, không thay đổi", "Ví dụ: vị trí trạm bơm, loại đầu phun"]].map(([k, x, g]) => `<label>${x}<textarea name="${k}" rows="2" placeholder="${g}">${e(d.de_bai[k])}</textarea></label>`).join("")}</details><b>Hồ sơ cần kiểm</b><div class="chon">${d.tep.map(x => x.tep).sort((a, b) => d.chon_san.includes(b) - d.chon_san.includes(a)).filter(x => !/^(_BAK|05_kiem_cheo)\//.test(x) && /\.(pdf|dxf|dwg|docx|xlsx|png|jpe?g)$/i.test(x) && !laQs(x)).map(x => `<label><input type="checkbox" name="ho_so" value="${e(x)}" ${d.chon_san.includes(x) ? "checked" : ""}>${e(x)}</label>`).join("") || "Chưa có tệp, tải lên ở trên."}</div>${choKiem.length ? `<b>Phiếu cần kiểm</b> <small>${choKiem.filter(q => q.phan).length > 1 ? "có nhiều hệ, chỉ chọn hệ có hồ sơ trong lượt gửi này" : "giai đoạn sạch lỗi thì tự mở giai đoạn sau"}</small><div class="chon">${choKiem.map(p => `<label><input type="checkbox" name="phieu" value="${e(p.id)}" ${p.phan && !p._thieu_ho_so && choKiem.filter(q => q.phan).length === 1 ? "checked" : ""}>${e(p.id)}: ${e(p.tieu_de)}${p._thieu_ho_so ? ` <small>chưa có hồ sơ mới cho giai đoạn này</small>` : ""}</label>`).join("")}</div>` : ""}${d.co_agy ? "" : `<p>${nhan("Chưa cài Antigravity CLI", "canh")} Bấm đúp <b>cai-antigravity.bat</b> để tự chạy. Bấm nút bên dưới lúc này chỉ gom hồ sơ.</p>`}<label style="font-weight:400"><input type="checkbox" name="uy_quyen" value="co" ${d.co_agy ? (nho("uy_quyen") === "1" ? "checked" : "") : "disabled"}>Cho Trưởng phòng xét trước các ý đổi thiết kế và ghi ý kiến, tôi vẫn chọn từng ý. Tốn thêm một lượt Antigravity</label><label style="font-weight:400"><input type="checkbox" name="xem_du_an" value="co" ${nho("xem_du_an") !== "0" ? "checked" : ""}>Cho Antigravity vào thư mục dự án để xem, chỉ đọc. Tệp giá, khối lượng, hợp đồng nhận ra được sẽ bị chặn</label>${d.vong_loi ? `<label style="font-weight:400"><input type="checkbox" name="toan_bo" value="co">Kiểm lại toàn bộ hồ sơ. Bỏ trống thì chỉ kiểm tệp đã đổi và ý bạn chọn Sửa, đỡ tốn hạn mức</label>` : ""}<details style="margin:8px 0"><summary>Yêu cầu thêm, không bắt buộc</summary><textarea name="ghi_chu" rows="2" aria-label="Yêu cầu thêm"></textarea></details><input type="hidden" name="dong_y" value="co">${d.co_agy ? '<input type="hidden" name="tu_dong" value="co">' : ""}<p>Bấm nút là tôi đồng ý đưa các tệp đã chọn, và bản sửa của chúng, sang Antigravity (dịch vụ của Google) và đã bỏ hết giá, hợp đồng, tên khách hàng, kể cả trong tên tệp.</p>`, d.co_agy ? "Đồng ý, gửi và chạy tự động" : "Đồng ý, gom hồ sơ"],
    kiem_cheo_tu_sua: ["Chỉ sửa các ý bạn đã chọn <b>Sửa</b>, trên bản copy mới trong 04_draft, rồi dừng. Máy không tự gửi kiểm lại; muốn kiểm lại thì bấm Gửi kiểm tra chéo.", d.can_goi_them && d.co_agy ? `<label style="font-weight:400"><input type="checkbox" name="dong_y" value="co" required>${d.can_goi_them} ý chưa có lệnh sửa, cần gọi Antigravity thêm một lượt. Tôi đồng ý đưa bản hồ sơ này sang Antigravity (dịch vụ của Google)</label>` : "<p>Lệnh sửa đã có sẵn, không gọi thêm Antigravity.</p>"],
    kiem_cheo_tu_dong: [`${d.vong_cho ? `<b>${e(d.vong_cho)} đã gửi nhưng chưa có kết quả.</b> ` : ""}Chạy lại Antigravity cho vòng đã gửi mà chưa có kết quả, ví dụ sau khi đăng nhập hoặc hết lỗi mạng.${d.co_agy ? "" : " <b>Máy chưa cài Antigravity CLI: bấm đúp cai-antigravity.bat.</b>"}`, ""],
    kiem_cheo_nhan: ["Đọc <code>phan-hoi.csv</code> của Antigravity, lọc lại rồi giao danh sách sửa cho phòng kỹ thuật. Sau đó bạn chọn Sửa hoặc Không sửa cho từng ý.", ""],
    bao_cao_cuoi: [d.chua_xong.length ? `<b>Chưa lập được. Còn thiếu:</b><br>${d.chua_xong.map(x => "• " + e(x)).join("<br>")}` : "Đủ điều kiện. Ý đã sửa chưa kiểm lại và ý Không sửa được liệt kê trong báo cáo. Báo cáo vẫn là Draft, bạn là người gửi đi.", ""],
    bao_cao_ppt: ["Báo cáo Draft để bạn xem lại, gồm biểu đồ. Tự xuất PDF nếu máy có PowerPoint hoặc LibreOffice.", ""],
    bao_cao_md: ["Báo cáo Draft dạng Markdown, mở được bằng Obsidian.", ""]
  };
  t.innerHTML = `<div class="dau-trang"><h1>${e(ma)}</h1><div class="hang">${d.hoan_thien ? "" : chonNgan(d.ngan)}<button id="danh-dau">${d.hoan_thien ? "Mở lại dự án" : "Đánh dấu hoàn thiện"}</button></div></div><p class="gt">${d.hoan_thien ? nhan(`Đã hoàn thiện ${d.hoan_thien}`, "tot") + " " : ""}Trạng thái: Draft. Tệp ở <code>${e(d.duong_dan)}</code>. Mọi thứ của dự án nằm trọn trong thư mục này: chép nguyên thư mục là đủ khi đổi máy. Thiếu góp ý? <a href="#du-an">Tìm bản khác trên máy</a></p>${d.tong_hop ? `<p>Kết quả Antigravity đã lưu trong dự án: <a href="${tai(ma, d.tong_hop)}"><b>${e(d.tong_hop)}</b></a>. Mở lại không tốn lượt chạy.</p>` : ""}${d.tep_hong.length ? `<p>${nhan("Không đọc được: " + d.tep_hong.join(", "), "xau")}</p>` : ""}`
    + `<div class="tha" id="tha"><p>Kéo thả DXF, BOQ, PDF vào đây, hoặc <button id="chontep">Chọn tệp</button></p><small>Bản gốc vào 00_goc và không bị sửa. DXF và BOQ có thêm bản copy để làm việc. BOQ phải bỏ cột đơn giá trước.</small><input type="file" id="tep" multiple hidden></div><br>`
    + (d.trong ? the("Dự án này đang trống", `<div class="than"><p style="margin-top:0">Chưa có hồ sơ và góp ý nào. Nếu trước đây bạn đã làm dự án này thì đây là bản trống trùng mã, bản cũ nằm ở thư mục khác.</p><button class="chinh" id="tim-cu">Tìm và mở bản có góp ý</button><p id="tim-cu-tin" aria-live="polite"></p></div>`) : "")
    + the("Công cụ", `<div class="cong"><ul>${Object.keys(CC).map((k, i) => `<li><button data-k="${k}" class="${i ? "" : "dang"}">${LENH[k]}</button></li>`).join("")}</ul><div class="than" id="cc"></div></div>`)
    + the("Tiến trình", `<div class="than"><p style="margin-top:0">Làm hồ sơ → <b>Trưởng phòng kiểm</b> → <b>bạn chọn Sửa hoặc Không sửa từng ý</b> → sửa trên bản copy → kiểm lại nếu bạn muốn → <b>báo cáo cuối cùng</b></p>${d.tu_dong.tin ? `<p id="tu-dong">${nhan({ dang_chay: "Antigravity đang kiểm", xong: "Đã xong", loi: "Antigravity gặp lỗi", can_ban: "Chờ bạn chọn" }[d.tu_dong.trang_thai], { dang_chay: "canh", xong: "tot", loi: "xau", can_ban: "canh" }[d.tu_dong.trang_thai])} ${e(d.tu_dong.vong)}: ${e(d.tu_dong.tin)}</p>` : ""}${d.chua_xong.length ? d.chua_xong.slice(0, 8).map(x => `<div>• ${e(x)}</div>`).join("") : "Đã đủ điều kiện lập báo cáo cuối cùng."}<form id="hai-phan" class="hang" style="margin-top:14px"><b>Mở hồ sơ 2 phần:</b><select name="he" aria-label="Hệ" style="width:auto"><option value="chua_chay">Chữa cháy sprinkler (PCCC-15)</option><option value="bao_chay">Báo cháy (PCCC-13)</option><option value="den_su_co">Đèn sự cố, EXIT (PCCC-14)</option></select><button>Tạo 2 phiếu</button><small>Chỉ cho hồ sơ thiết kế. Giai đoạn 1 kiểm sạch lỗi thì giai đoạn 2 tự mở.</small></form></div>`, nhan(d.chua_xong.length ? "Chưa hoàn thiện" : "Đủ điều kiện", d.chua_xong.length ? "canh" : "tot"))
    + (dsY.length ? the("Ý cần xử lý", `<form id="chon-y"><p class="than" style="margin:0">Chọn cho từng ý rồi bấm lưu: <b>Sửa</b> là cho máy sửa trên bản copy, <b>Tôi đã tự sửa</b> là bạn sửa tay xong. Ý chưa chọn thì máy không sửa. Chọn Không sửa phải ghi lý do; Antigravity sẽ không nêu lại ý đó khi không có căn cứ mới. Lỗi bảng tính và trình bày không ảnh hưởng chi phí thì Trưởng phòng đã tự sửa trên bản copy, xem ở bảng dưới.</p><datalist id="ly-do"><option>Tăng chi phí, phương án hiện tại vẫn đạt quy định</option><option>Theo yêu cầu của chủ đầu tư</option><option>Đã chốt, không thay đổi</option><option>Ngoài phạm vi thiết kế</option><option>Antigravity hiểu sai hồ sơ</option></datalist>${bang(["Mã", "Bạn chọn", "Ý kiến kiểm tra", "Đề xuất", "Căn cứ", "Tệp, vị trí"], dsY.map(x => { const kq = x.ket_qua_truoc || x.ket_qua, dtk = x.doi_thiet_ke === "co" || /DUYỆT/.test(kq); return `<tr data-ma="${e(x.ma)}"><td class="gon"><b>${e(x.ma)}</b><br><small>Mức ${e(x.muc_do || "?")}</small></td><td class="chon-y">${[["sua", dtk ? "Sửa, tôi duyệt" : "Sửa"], ["khong_sua", "Không sửa"], ["da_sua", "Tôi đã tự sửa"]].map(([k, n]) => `<label><input type="radio" name="y-${e(x.ma)}" value="${k}" ${x.chu_quyet === k ? "checked" : ""}>${n}</label>`).join("")}<input class="ly" list="ly-do" placeholder="Lý do không sửa" aria-label="Lý do không sửa ${e(x.ma)}" value="${e(x.chu_ly_do)}" ${x.chu_quyet === "khong_sua" ? "" : "hidden"}></td><td>${dtk ? nhan("Đổi thiết kế", "canh") + " " : ""}${x.anh_huong_chi_phi === "tang" ? nhan("Tăng chi phí", "xau") : x.anh_huong_chi_phi === "giam" ? nhan("Giảm chi phí", "tot") : ""}${/CĂN CỨ|THIẾU/.test(kq) ? nhan(kq) : ""}<div>${e(x.hien_trang)}</div><small>Phải là: ${e(x.yeu_cau)}</small>${x.canh_bao ? `<br><small>Lưu ý: ${e(x.canh_bao)}</small>` : ""}${x.fp_tra_loi ? `<br><small>${e(x.fp_tra_loi)}: ${e(x.fp_ghi_chu)}</small>` : ""}</td><td>${e(x.de_xuat)}${x.tp_y_kien ? `<br><small>Trưởng phòng: ${e(x.tp_y_kien)}</small>` : ""}</td><td>${e(x.van_ban)}<br><small>${e(x.dieu_khoan)}</small></td><td>${e(x.tep)}<br><small>${e(x.vi_tri)}</small></td></tr>`; }))}<div class="than hang"><button class="chinh">Lưu lựa chọn</button><button type="button" id="sua-ngay">Sửa các ý đã chọn</button><span id="dem-y"></span></div></form>`, `${e(d.vong_loi)}: ${dsY.length} ý, ${choY} ý chờ bạn chọn`) : "")
    + (d.sua_xong.length ? the("Đã sửa, chưa kiểm lại", bang(["Mã", "Đề xuất", "Đã sửa gì", "Người quyết", ""], d.sua_xong.map(x => `<tr><td class="gon"><b>${e(x.ma)}</b></td><td>${e(x.de_xuat)}</td><td>${e(x.fp_ghi_chu)}</td><td>${e(x.chu_ly_do || "Bạn chọn Sửa")}</td><td><button data-mo-y="${e(x.ma)}">Mở lại</button></td></tr>`)), `${d.sua_xong.length} ý. Bản cũ vẫn giữ nguyên`) : "")
    + the("Việc", d.phieu.length ? bang(COT_VIEC, d.phieu.map(p => dongViec(p, ma) + "</tr>")) : trong("Chưa có việc."), `<a href="#viec">Duyệt và cập nhật</a>`)
    + the("RFI", d.rfi.length ? bang(["Số", "Ngày", "Nội dung", "Trạng thái"], d.rfi.map(r => `<tr><td>${e(r.so)}</td><td>${e(ngay(r.ngay))}</td><td>${e(r.noi_dung)}</td><td>${nhan(r.trang_thai, r.trang_thai === "Đóng" ? "tot" : "canh")}</td></tr>`)) : trong(d.trong ? "Dự án này còn trống nên chưa có RFI. RFI cũ nằm trong bản dự án cũ." : "Chưa có RFI. Ghi vào sheet RFI trong file checklist."), `${d.rfi.filter(r => r.trang_thai !== "Đóng").length} chưa đóng`)
    + (d.rfi_moi.length ? the("RFI đề xuất từ góp ý thiếu thông tin", bang(["Ý", "Hệ", "Vị trí", "Nội dung chưa rõ"], d.rfi_moi.map(r => `<tr><td class="gon">${e(r.ma)}</td><td>${e(r.he)}</td><td>${e(r.vi_tri)}</td><td>${e(r.noi_dung)}</td></tr>`)) + `<div class="than"><button class="chinh" id="lap-rfi">Đưa vào RFI</button> <small>Ghi Draft vào 03_rfi, bạn duyệt trước khi gửi.</small></div>`, "Chưa ghi") : "")
    + the("Nhật ký dự án", d.nhat_ky.length ? bang(["Lúc", "Việc", "Kết quả"], d.nhat_ky.slice(0, 30).map(n => `<tr><td class="gon">${e(n.luc)}</td><td>${e(LENH[n.viec] ?? n.viec)}</td><td>${e(n.chi_tiet)}</td></tr>`)) : trong("Chưa có hoạt động."), d.nhat_ky.length > 30 ? "30 dòng mới nhất, đủ ở nhat-ky.csv" : "nhat-ky.csv")
    + the("Tệp", bang(["Tệp", "KB", "Sửa lúc"], d.tep.map(f => `<tr><td><a target="_blank" href="${tai(ma, f.tep)}">${e(f.tep)}</a></td><td>${f.kb}</td><td>${e(ngay(f.luc))}</td></tr>`)), `${d.tep.length} tệp`);
  if ($("#lap-rfi")) $("#lap-rfi").onclick = ev => lam(ev.target, async () => { bao((await goi("lap_rfi", { du_an: ma })).thong_bao); await ve(); });
  if (!d.hoan_thien) $("select.ngan", t).onchange = ev => lam(ev.target, async () => { bao((await goi("xep_ngan", { du_an: ma, ngan: ev.target.value })).thong_bao); await ve(); });
  if ($("#tim-cu")) $("#tim-cu").onclick = ev => lam(ev.target, async () => {
    const o = $("#tim-cu-tin"); o.textContent = "Đang tìm trên các ổ đĩa, có thể mất tới 3 phút. Giữ nguyên trang này...";
    let r; try { r = await goi("tim_du_an?ma=" + encodeURIComponent(ma)); } catch (x) { o.textContent = ""; throw x; }
    const co = r.kho.filter(k => !k.dang_mo).flatMap(k => k.du_an.filter(x => x.ma.toLowerCase() === ma.toLowerCase()).map(x => ({ ...x, goc: k.goc }))).sort((a, b) => b.vong - a.vong || b.y - a.y)[0];
    if (co?.vong) { bao(`${await moBan(co, d.ngan ?? "")} Có ${co.vong} vòng kiểm, ${co.y} ý chưa xử lý.`); location.hash = "du-an/" + encodeURIComponent(co.ma); return ve(); }
    if (await cuuRac(r, ma, d.ngan ?? "")) return ve();
    o.textContent = r.rac.length ? `Bản cũ nằm trong Thùng rác: ${r.rac.join("; ")}. Mở Recycle Bin, chọn Restore rồi bấm tìm lại.` : co ? `Chỉ thấy bản khác cũng chưa có góp ý ở ${co.goc}.` : r.het_gio ? "Đã hết thời gian mà chưa quét xong mọi ổ đĩa, chưa thấy bản có góp ý." : "Không có bản nào khác trên các ổ đĩa của máy này. Bản cũ có thể ở máy khác hoặc ổ rời chưa cắm.";
  });
  $("#danh-dau").onclick = ev => lam(ev.target, async () => {
    const gui = { du_an: ma, xong: !d.hoan_thien, ngan: $("select.ngan", t)?.value };
    let r = await goi("hoan_thien", gui);
    if (r.con) {
      if (!confirm(`Dự án ${ma} còn:\n${r.con.map(x => "- " + x).join("\n")}\n\nVẫn chuyển sang mục Đã hoàn thiện?`)) return;
      r = await goi("hoan_thien", { ...gui, dong_y: true });
    }
    bao(r.thong_bao); await ve();
  });
  const mo = k => {
    $$("[data-k]", t).forEach(b => b.classList.toggle("dang", b.dataset.k === k));
    $("#cc").innerHTML = `<form><p style="margin-top:0">${CC[k][0]}</p>${CC[k][1]}<button class="chinh">${CC[k][2] ?? "Chạy"}</button></form><div id="kq"></div>`;
    $("#cc form").onsubmit = ev => { ev.preventDefault(); const fd = new FormData(ev.target), b = { du_an: ma, viec: k }; for (const x of new Set(fd.keys())) b[x] = ["ban_ve", "cu", "moi", "ho_so", "phieu"].includes(x) ? fd.getAll(x) : fd.get(x);
      if (k === "kiem_cheo_gui") $$("[name=uy_quyen],[name=xem_du_an]", ev.target).forEach(x => x.disabled || localStorage.setItem("opc-gui-" + x.name, x.checked ? "1" : "0"));
      lam(ev.submitter, async () => { $("#kq").innerHTML = "<p>Đang chạy...</p>"; let r; try { r = await goi("chay", b); } catch (x) { $("#kq").innerHTML = ""; throw x; }
        const cot = r.bang.length ? Object.keys(r.bang[0]) : [], kc = cot.find(c => ["ket_qua", "kiem_phieu", "thay_doi"].includes(c));
        $("#kq").innerHTML = `<br><p>${nhan(r.ma_thoat ? "Có điểm cần xem" : "Đã chạy xong", r.ma_thoat ? "canh" : "tot")} ${r.tep ? `<a target="_blank" href="${tai(ma, r.tep)}">${e(r.tep)}</a>` : ""}</p>${cot.length ? bang(cot.map(c => e(COT[c] ?? c)), r.bang.map(x => `<tr>${cot.map(c => `<td>${c === kc ? nhan(x[c]) : e(x[c])}</td>`).join("")}</tr>`)) + "<br>" : ""}<pre>${e(r.van_ban)}</pre>`; }); };
  };
  $$("[data-k]", t).forEach(b => b.onclick = () => mo(b.dataset.k)); mo(d.vong_cho ? "kiem_cheo_tu_dong" : d.chon_san.length ? "kiem_cheo_gui" : "xem_dxf");
  $$("[data-mo-y]", t).forEach(n => n.onclick = () => lam(n, async () => { bao((await goi("chon_y", { du_an: ma, vong: d.vong_loi, chon: [{ ma: n.dataset.moY, quyet: "" }] })).thong_bao + " Bản copy đã sửa vẫn còn trong 04_draft."); await ve(); }));
  const fy = $("#chon-y");
  if (fy) {
    const cua = r => ({ ma: r.dataset.ma, quyet: $("input:checked", r)?.value ?? "", ly_do: $(".ly", r).value.trim() }), ds = () => $$("tr[data-ma]", fy).map(cua), xua = Object.fromEntries(ds().map(x => [x.ma, JSON.stringify(x)])), doi = () => ds().filter(x => JSON.stringify(x) !== xua[x.ma]);
    const dem = () => { const y = ds(), n = k => y.filter(x => x.quyet === k).length; $("#dem-y").textContent = `Sửa ${n("sua")}, Không sửa ${n("khong_sua")}, chưa chọn ${n("")}${doi().length ? `. Có ${doi().length} ý chưa lưu` : ""}`; };
    // Lựa chọn chưa bấm lưu được ghi nháp vào thư mục dự án, đóng máy hay đổi máy vẫn còn.
    let hen; const nhap = () => goi("luu_nhap", { du_an: ma, vong: d.vong_loi, chon: doi() }).then(() => { if (doi().length) $("#dem-y")?.append(". Đã ghi nháp"); }, x => bao(x.message, true));
    for (const x of d.nhap) {
      const r = $$("tr[data-ma]", fy).find(n => n.dataset.ma === x.ma), n = r && $$("input[type=radio]", r).find(n => n.value === x.quyet);
      if (n) { n.checked = true; const l = $(".ly", r); l.value = x.ly_do; l.hidden = x.quyet !== "khong_sua"; l.required = !l.hidden; }
    }
    fy.oninput = ev => { const r = ev.target.closest("tr"); if (r) { const l = $(".ly", r); l.hidden = cua(r).quyet !== "khong_sua"; l.required = !l.hidden; if (ev.target.type === "radio" && !l.hidden) l.focus(); } dem(); clearTimeout(hen); hen = setTimeout(nhap, 500); }; dem();
    fy.onsubmit = ev => { ev.preventDefault(); const y = doi(); if (!y.length) return bao("Chưa có lựa chọn mới để lưu."); clearTimeout(hen); lam(ev.submitter, async () => { bao((await goi("chon_y", { du_an: ma, vong: d.vong_loi, chon: y })).thong_bao); await ve(); }); };
    $("#sua-ngay").onclick = () => { if (doi().length) return bao("Bấm Lưu lựa chọn trước.", true); mo("kiem_cheo_tu_sua"); $("#cc").scrollIntoView({ block: "center" }); };
  }
  $("#hai-phan").onsubmit = ev => { ev.preventDefault(); lam(ev.submitter, async () => { bao((await goi("mo_ho_so", { du_an: ma, he: ev.target.he.value })).thong_bao); await ve(); }); };
  const nhanTep = ds => lam(null, async () => { try { for (const f of ds) bao((await goi(`tai_len?ma=${encodeURIComponent(ma)}&ten=${encodeURIComponent(f.name)}`, f, true)).thong_bao); } finally { await ve(); } });
  const tha = $("#tha"); $("#chontep").onclick = () => $("#tep").click(); $("#tep").onchange = ev => nhanTep([...ev.target.files]);
  tha.ondragover = ev => { ev.preventDefault(); tha.classList.add("vao"); }; tha.ondragleave = () => tha.classList.remove("vao"); tha.ondrop = ev => { ev.preventDefault(); tha.classList.remove("vao"); nhanTep([...ev.dataTransfer.files]); };
  // Antigravity chạy nền: chỉ vẽ lại trang khi trạng thái đổi để không mất chữ đang gõ.
  clearInterval(henAnti); const day = location.hash, cu = JSON.stringify(d.tu_dong);
  henAnti = setInterval(async () => {
    if (location.hash !== day) return clearInterval(henAnti);
    try { const m = (await goi("chi_tiet?ma=" + encodeURIComponent(ma))).tu_dong; if (JSON.stringify(m) !== cu && location.hash === day) { clearInterval(henAnti); if (m.trang_thai !== "dang_chay") bao(`${m.vong}: ${m.tin}`); await ve(); } } catch { /* mất kết nối tạm thời, lần sau thử lại */ }
  }, 5000);
}
let lan = 0, henAnti;
async function ve() {
  const nay = ++lan, [k, ma] = (location.hash.slice(1) || "tong-quan").split("/"), t = $("#trang");
  try {
    await veMenu(); if (nay !== lan) return;
    $("#menu").classList.remove("mo"); $("#duong").textContent = ma ? "Dự án / " + decodeURIComponent(ma) : MENU.find(m => m?.[0] === k)?.[1] ?? "Tổng quan";
    if (!location.hash) $$("nav a")[0].classList.add("dang");
    await (TRANG[k] ?? TRANG["tong-quan"])(t, ma && decodeURIComponent(ma));
  } catch (x) { t.innerHTML = the("Không tải được trang", trong(e(x.message))); }
}
addEventListener("hashchange", () => { $("#trang").scrollTop = 0; ve(); }); $("#nut-menu").onclick = () => $("#menu").classList.toggle("mo");
addEventListener("dragover", ev => ev.preventDefault()); addEventListener("drop", ev => ev.preventDefault());
ve();
