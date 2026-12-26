import type {Canh, Timeline} from './kieu';
export const giayCanh = (c: Canh) => {
  const n = c.nguon;
  if (n.loai === 'clip') return Math.max(0.3, ((n.den ?? (n.tu ?? 0) + 3) - (n.tu ?? 0)) / (c.toc_do ?? 1));
  return n.thoi_luong ?? 3;
};
export const giayChuyen = (c: Canh) => (!c.chuyen_vao || c.chuyen_vao.ma === 'cat' ? 0 : c.chuyen_vao.giay ?? 0.4);
export const tongGiay = (t: Timeline) =>
  t.canh.reduce((s, c, i) => s + giayCanh(c) - (i > 0 ? giayChuyen(c) : 0), 0) + (t.ket ? t.ket.giay ?? 2.5 : 0);
