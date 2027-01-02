import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {useThuVien} from './nguon';

// Bọc nội dung cảnh bằng các hiệu ứng chuyển động/nhấn mạnh trong thư viện
export const HieuUng: React.FC<{ds: string[]; children: React.ReactNode}> = ({ds, children}) => {
  const f = useCurrentFrame();
  const {fps, durationInFrames: n} = useVideoConfig();
  const {thongSo} = useThuVien();
  let scale = 1, x = 0, y = 0;
  for (const ma of ds) {
    const ts = thongSo('hieu_ung', ma);
    if (ma === 'ken_burns_vao' || ma === 'ken_burns_ra') scale *= Number(interpolate(f, [0, n], [ts.tu ?? 1, ts.den ?? 1.12], {extrapolateRight: 'clamp'}));
    if (ma === 'lia_ngang') x += interpolate(f, [0, n], [-60, 60]);
    if (ma === 'zoom_nhip') scale *= f % Math.round(fps / 2) < 3 ? ts.muc ?? 1.05 : 1;
    if (ma === 'rung' && f < (ts.giay ?? 0.3) * fps) { x += Math.sin(f * 7) * (ts.bien_do_px ?? 12); y += Math.cos(f * 9) * (ts.bien_do_px ?? 12); }
  }
  const chop = ds.includes('chop') && f < 2;
  const loc = ds.includes('loc_mau_am') ? 'saturate(1.12) sepia(.12)' : ds.includes('loc_mau_lanh') ? 'saturate(.95) hue-rotate(-8deg) brightness(1.03)' : 'none';
  const khung = ds.includes('khung_bo_goc');
  const kts = thongSo('hieu_ung', 'khung_bo_goc');
  return (
    <AbsoluteFill style={{filter: loc}}>
      <AbsoluteFill
        style={{
          transform: `translate(${x}px,${y}px) scale(${scale})`,
          ...(khung ? {inset: kts.le ?? 60, top: '24%', bottom: '30%', borderRadius: kts.bo_goc ?? 28, overflow: 'hidden', boxShadow: `0 20px 60px rgba(0,0,0,${kts.bong ?? 0.35})`} : {}),
        }}
      >
        {children}
      </AbsoluteFill>
      {chop && <AbsoluteFill style={{background: '#fff'}} />}
    </AbsoluteFill>
  );
};

export const Nen: React.FC<{ma?: string}> = ({ma}) => {
  const {thongSo} = useThuVien();
  if (ma !== 'nen_luoi_toi') return <AbsoluteFill style={{background: '#000'}} />;
  const ts = thongSo('hieu_ung', 'nen_luoi_toi');
  const o = ts.o_px ?? 48, a = ts.do_mo ?? 0.08;
  return (
    <AbsoluteFill
      style={{
        background: ts.mau ?? '#0b0b0f',
        backgroundImage: `linear-gradient(rgba(255,255,255,${a}) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,${a}) 1px,transparent 1px)`,
        backgroundSize: `${o}px ${o}px`,
      }}
    />
  );
};
