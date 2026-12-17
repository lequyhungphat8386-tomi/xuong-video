import tv from '../../thu-vien.json';
import type {Muc} from './kieu';
const ds = (tv as any).muc as Muc[];
export const tim = (loai: string, ma?: string) => (ma ? ds.find((m) => m.loai === loai && m.ma === ma) : undefined);
export const thongSo = (loai: string, ma?: string): Record<string, any> => tim(loai, ma)?.thong_so ?? {};
