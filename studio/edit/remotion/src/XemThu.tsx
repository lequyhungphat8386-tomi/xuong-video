// Khung xem trước nhỏ cho 1 hiệu ứng / chuyển cảnh trong thư viện (2 cảnh mẫu tự vẽ, không cần tệp).
import React from 'react';
import {AbsoluteFill, useVideoConfig} from 'remotion';
import {TransitionSeries, linearTiming} from '@remotion/transitions';
import {HieuUng} from './HieuUng';
import {trinhChieu} from './TomiEdit';
import {LopChu} from './Chu';

const MAU_CHU: Record<string, string> = {moc_gio: '8:00|Mở hàng', the_buoc: 'BƯỚC 1/3|Chuẩn bị', dem_so: '+1', chip_tu_khoa: 'MẸO|Giữ *nóng*', nguon_tin: 'Nguồn: VnExpress', cta_cuoi: 'Theo dõi để xem tiếp', lower_third: 'Anh Phát\nChủ quán'};

const CanhMau: React.FC<{so: 1 | 2}> = ({so}) => (
  <AbsoluteFill style={{background: so === 1 ? 'linear-gradient(160deg,#ff8a4c,#c2185b)' : 'linear-gradient(160deg,#2bb3ff,#4b3cc9)', alignItems: 'center', justifyContent: 'center'}}>
    <div style={{width: '46%', aspectRatio: '1', borderRadius: '50%', background: 'rgba(255,255,255,.22)', display: 'grid', placeItems: 'center', fontFamily: 'sans-serif', fontWeight: 800, fontSize: 120, color: '#fff'}}>{so === 1 ? 'A' : 'B'}</div>
    <div style={{position: 'absolute', left: 0, right: 0, bottom: '12%', height: 26, background: 'rgba(0,0,0,.25)'}} />
  </AbsoluteFill>
);

export const XemThu: React.FC<{loai: string; ma: string}> = ({loai, ma}) => {
  const {width, height} = useVideoConfig();
  if (loai === 'kieu_chu') return <AbsoluteFill><CanhMau so={2} /><LopChu c={{kieu: ma, noi_dung: MAU_CHU[ma] ?? 'Chữ *mẫu* TOMI'}} /></AbsoluteFill>;
  if (loai === 'hieu_ung') return <HieuUng ds={[ma]}><CanhMau so={1} /></HieuUng>;
  return (
    <TransitionSeries>
      <TransitionSeries.Sequence durationInFrames={40}><CanhMau so={1} /></TransitionSeries.Sequence>
      {ma !== 'cat' && <TransitionSeries.Transition presentation={trinhChieu(ma, width, height)} timing={linearTiming({durationInFrames: 18})} />}
      <TransitionSeries.Sequence durationInFrames={40}><CanhMau so={2} /></TransitionSeries.Sequence>
    </TransitionSeries>
  );
};
