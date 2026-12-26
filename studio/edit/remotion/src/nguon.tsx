// Ngữ cảnh dùng chung cho máy dựng (GitHub Actions) và khung xem trước trong app TOMI.
// File trong thư mục này được CHÉP NGUYÊN sang app TOMI (app/src/xuong/remotion/). Sửa ở đây thì chép lại.
import {createContext, useContext} from 'react';
import {staticFile} from 'remotion';
import type {Muc} from './kieu';

// tep trong timeline ("tho/c01.mp4", "music/x.mp3") → đường dẫn thật. Máy dựng: public/; app: link ký sẵn Supabase.
export const NguonCtx = createContext<(tep: string) => string>((tep) => staticFile(tep));
export const useNguon = () => useContext(NguonCtx);
// Thư viện edit (bảng edit_thu_vien / thu-vien.json)
export const ThuVienCtx = createContext<Muc[]>([]);
export const useThuVien = () => {
  const ds = useContext(ThuVienCtx);
  return {
    tim: (loai: string, ma?: string) => (ma ? ds.find((m) => m.loai === loai && m.ma === ma) : undefined),
    thongSo: (loai: string, ma?: string): Record<string, any> => (ma ? ds.find((m) => m.loai === loai && m.ma === ma)?.thong_so ?? {} : {}),
  };
};
