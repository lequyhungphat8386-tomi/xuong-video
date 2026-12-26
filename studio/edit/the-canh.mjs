// Lớp dữ liệu chung cho trình edit TOMI (dùng được trong app TOMI và Node).
// Trình edit chỉ làm việc với "thẻ cảnh". Mỗi máy dựng có 1 bộ chuyển đổi:
//  - Tin Chay (máy PIL, kich-ban/tin-chay/*.json: hook/beats/cta)
//  - Edit clip (máy Remotion, timeline trong edit_du_an)
// Nguyên tắc: chuyển qua lại KHÔNG làm mất trường lạ của kịch bản gốc.

const CHUYEN_TIN_CHAY = ['cat', 'mo', 'truot-trai', 'truot-len', 'phong', 'loe'];

/** Kịch bản Tin Chay → danh sách thẻ cảnh */
export function tinChayThanhThe(kb) {
  const the = [];
  if (kb.hook) the.push({id: 'hook', loai: 'mo-dau', loi: kb.hook.say ?? '', chu: kb.hook.screen ?? '', chu_phu: kb.hook.screen2 ?? '', chuyen: 'cat', khoa: !!kb.hook._khoa, gop_y: kb.hook._gop_y ?? ''});
  (kb.beats ?? []).forEach((b, i) => the.push({
    id: `b${i + 1}`, loai: 'canh', loi: b.say ?? '', chu: b.screen ?? '', chu_phu: b.sub ?? '',
    hinh: b.visual === 'broll' ? {loai: 'broll', tu_khoa: b.broll ?? ''} : {loai: b.visual ?? 'anh', tep: b.image ?? b.img ?? ''},
    emoji: b.emoji ?? '', chuyen: b.chuyen ?? 'cat', khoa: !!b._khoa, gop_y: b._gop_y ?? '',
  }));
  if (kb.cta) the.push({id: 'cta', loai: 'ket', loi: kb.cta.say ?? '', chu: kb.cta.screen ?? '', nut: kb.cta.button ?? '', chuyen: kb.cta.chuyen ?? 'cat', khoa: !!kb.cta._khoa, gop_y: kb.cta._gop_y ?? ''});
  return the;
}

// Ghi trường: bỏ qua nếu gốc không có và giá trị là rỗng/mặc định (để kịch bản không bị thêm rác)
const dat = (o, k, v, macDinh = '') => {
  if (k in o || (v !== undefined && v !== '' && v !== macDinh)) o[k] = v;
  return o;
};

/** Thẻ cảnh (đã sửa) + kịch bản gốc → kịch bản Tin Chay mới (giữ trường lạ) */
export function theThanhTinChay(the, goc) {
  const kb = structuredClone(goc);
  const loi = [];
  for (const t of the) {
    if (t.chuyen && !CHUYEN_TIN_CHAY.includes(t.chuyen)) loi.push(`${t.id}: chuyển cảnh "${t.chuyen}" không có`);
    const meta = {...(t.khoa ? {_khoa: true} : {}), ...(t.gop_y ? {_gop_y: t.gop_y} : {})};
    if (t.id === 'hook') { const h = kb.hook = {...kb.hook, ...meta}; dat(h, 'say', t.loi); dat(h, 'screen', t.chu); dat(h, 'screen2', t.chu_phu); }
    else if (t.id === 'cta') { const c = kb.cta = {...kb.cta, ...meta}; dat(c, 'say', t.loi); dat(c, 'screen', t.chu); dat(c, 'button', t.nut); dat(c, 'chuyen', t.chuyen, 'cat'); }
  }
  const beatsGoc = new Map((goc.beats ?? []).map((b, i) => [`b${i + 1}`, b]));
  kb.beats = the.filter((t) => t.loai === 'canh').map((t) => {
    const b = {...(beatsGoc.get(t.id) ?? {})};
    dat(b, 'say', t.loi); dat(b, 'screen', t.chu); dat(b, 'sub', t.chu_phu); dat(b, 'emoji', t.emoji); dat(b, 'chuyen', t.chuyen, 'cat');
    if (t.hinh?.loai === 'broll') Object.assign(b, {visual: 'broll', broll: t.hinh.tu_khoa});
    else if (t.hinh?.tep) Object.assign(b, {visual: t.hinh.loai, image: t.hinh.tep});
    if (t.khoa) b._khoa = true; else delete b._khoa;
    if (t.gop_y) b._gop_y = t.gop_y; else delete b._gop_y;
    return b;
  });
  return {kb, loi};
}

/** Timeline Remotion → thẻ cảnh (chung 1 giao diện) */
export function timelineThanhThe(tl) {
  return (tl.canh ?? []).map((c) => ({
    id: c.id, loai: 'canh', chu: (c.chu ?? []).map((x) => x.noi_dung).join(' / '),
    hinh: c.nguon, chuyen: c.chuyen_vao?.ma ?? 'cat', hieu_ung: c.hieu_ung ?? [], sfx: c.sfx ?? [],
    toc_do: c.toc_do ?? 1, am_luong: c.am_thanh_goc ?? 1, diem_ai: c.ai?.diem, ung_vien: c.ung_vien ?? [], khoa: !!c.khoa,
  }));
}
