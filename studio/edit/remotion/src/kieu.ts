// Chuẩn storyboard: xem ../README.md
export type Chu = {kieu: string; noi_dung: string; tu?: number; den?: number};
export type Canh = {
  id: string;
  nguon: {loai: 'clip' | 'anh' | 'nen'; tep?: string; tu?: number; den?: number; thoi_luong?: number};
  chu?: Chu[];
  hieu_ung?: string[];
  chuyen_vao?: {ma: string; giay?: number};
  sfx?: {ma: string; tai?: number; am_luong?: number}[];
  toc_do?: number;
  vua?: 'lap' | 'vua' | 'mo'; // lấp đầy khung (cắt bớt) | vừa đủ (viền đen) | vừa đủ trên nền mờ
  am_thanh_goc?: number; // 0..1, mặc định 1 với clip
  ai?: {diem?: number; ly_do?: string};
  ung_vien?: unknown[];
  khoa?: boolean;
};
export type Timeline = {
  khung?: {rong: number; cao: number; fps: number};
  phong_cach?: string;
  nhac?: {ma?: string; tep?: string; ten?: string; tu?: number; am_luong?: number}; // ma = thư viện; tep = tệp riêng của dự án (âm thanh hoặc video)
  phu_de?: {bat?: boolean; kieu?: string; doan?: {noi_dung: string; tu: number; den: number}[]};
  canh: Canh[];
  ket?: {kieu?: string; noi_dung: string; giay?: number};
};
export type Muc = {loai: string; ma: string; ten: string; thong_so: Record<string, any>; tep?: string | null};
