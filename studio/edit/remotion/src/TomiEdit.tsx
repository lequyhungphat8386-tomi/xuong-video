import React from 'react';
import {AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, Video, getRemotionEnvironment, useVideoConfig} from 'remotion';
import {TransitionSeries, linearTiming, type TransitionPresentation} from '@remotion/transitions';
import {fade} from '@remotion/transitions/fade';
import {slide} from '@remotion/transitions/slide';
import {wipe} from '@remotion/transitions/wipe';
import {flip} from '@remotion/transitions/flip';
import {clockWipe} from '@remotion/transitions/clock-wipe';
import {iris} from '@remotion/transitions/iris';
import type {Canh, Timeline} from './kieu';
import {giayCanh, giayChuyen} from './thoi-gian';
import {LopChu} from './Chu';
import {HieuUng, Nen} from './HieuUng';
import {useThuVien, useNguon} from './nguon';

const fontCss = (f: (t: string) => string) => `
@font-face{font-family:TomiSans;font-weight:500;src:url(${f('fonts/BeVietnamPro-Medium.ttf')})}
@font-face{font-family:TomiSans;font-weight:600;src:url(${f('fonts/BeVietnamPro-SemiBold.ttf')})}
@font-face{font-family:TomiSans;font-weight:800;src:url(${f('fonts/BeVietnamPro-ExtraBold.ttf')})}
@font-face{font-family:TomiTieuDe;src:url(${f('fonts/Oswald-VF.ttf')})}
@font-face{font-family:TomiSerif;src:url(${f('fonts/PlayfairDisplay-Italic.ttf')})}`;

export const trinhChieu = (ma: string, w: number, h: number): TransitionPresentation<any> => {
  switch (ma) {
    case 'truot_trai': return slide({direction: 'from-right'});
    case 'truot_len': return slide({direction: 'from-bottom'});
    case 'quet': return wipe({direction: 'from-left'});
    case 'lat': return flip();
    case 'dong_ho': return clockWipe({width: w, height: h});
    case 'mong_mat': return iris({width: w, height: h});
    default: return fade(); // mo_dan + các kiểu tự viết (zoom_dam, nhay_trang, nhoe, glitch) tạm dùng mờ dần
  }
};

const NoiDungCanh: React.FC<{c: Canh; nen?: string}> = ({c, nen}) => {
  const {fps} = useVideoConfig();
  const {thongSo, tim} = useThuVien();
  const nguon = useNguon();
  const n = c.nguon;
  const hu = c.hieu_ung ?? [];
  const src = n.tep ? nguon(n.tep) : '';
  // xem trước trong trình duyệt: <Video>; khi xuất: <OffthreadVideo> (chính xác từng khung)
  const V = getRemotionEnvironment().isRendering ? OffthreadVideo : Video;
  let hinh: React.ReactNode = null;
  if (n.loai === 'clip' && src) {
    const video = (style: React.CSSProperties, am: number) => (
      <V src={src} startFrom={Math.round((n.tu ?? 0) * fps)} endAt={n.den ? Math.round(n.den * fps) : undefined}
        playbackRate={c.toc_do ?? 1} volume={am} {...(getRemotionEnvironment().isRendering ? {} : {onError: () => undefined})} style={{width: '100%', height: '100%', ...style}} />
    );
    const vua = c.vua ?? (hu.includes('nen_mo') ? 'mo' : 'lap');
    hinh = vua === 'vua' ? video({objectFit: 'contain'}, c.am_thanh_goc ?? 1) : vua === 'mo' ? (
      <AbsoluteFill>
        {video({objectFit: 'cover', filter: `blur(${thongSo('hieu_ung', 'nen_mo').blur ?? 40}px) brightness(.7)`, transform: 'scale(1.15)'}, 0)}
        <AbsoluteFill>{video({objectFit: 'contain'}, c.am_thanh_goc ?? 1)}</AbsoluteFill>
      </AbsoluteFill>
    ) : video({objectFit: 'cover'}, c.am_thanh_goc ?? 1);
  } else if (n.loai === 'anh' && src) {
    const vua = c.vua ?? (hu.includes('khung_bo_goc') ? 'vua' : 'lap');
    const anh = (fit: 'cover' | 'contain', st: React.CSSProperties = {}) => <Img src={src} style={{width: '100%', height: '100%', objectFit: fit, ...st}} />;
    hinh = vua === 'mo'
      ? <AbsoluteFill>{anh('cover', {filter: 'blur(40px) brightness(.7)', transform: 'scale(1.15)'})}<AbsoluteFill>{anh('contain')}</AbsoluteFill></AbsoluteFill>
      : anh(vua === 'vua' ? 'contain' : 'cover');
  }
  return (
    <AbsoluteFill>
      <Nen ma={nen} />
      {hinh && <HieuUng ds={hu}>{hinh}</HieuUng>}
      {(c.chu ?? []).map((ch, i) => (
        <Sequence key={i} from={Math.round((ch.tu ?? 0) * fps)} durationInFrames={ch.den ? Math.max(1, Math.round((ch.den - (ch.tu ?? 0)) * fps)) : undefined} layout="none">
          <LopChu c={ch} />
        </Sequence>
      ))}
      {(c.sfx ?? []).map((s, i) => {
        const m = tim('sfx', s.ma);
        const u = m?.tep ? nguon(m.tep) : '';
        return u ? (
          <Sequence key={'s' + i} from={Math.round((s.tai ?? 0) * fps)} layout="none">
            <Audio src={u} volume={s.am_luong ?? 0.6} />
          </Sequence>
        ) : null;
      })}
    </AbsoluteFill>
  );
};

export const TomiEdit: React.FC<{timeline: Timeline}> = ({timeline: t}) => {
  const {fps, width, height} = useVideoConfig();
  const {thongSo, tim} = useThuVien();
  const nguon = useNguon();
  const pc = thongSo('phong_cach', t.phong_cach);
  const nhacTep = t.nhac?.tep || (t.nhac?.ma ? tim('nhac', t.nhac.ma)?.tep : undefined);
  const f = (g: number) => Math.max(1, Math.round(g * fps));
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <style>{fontCss(nguon)}</style>
      <TransitionSeries>
        {t.canh.flatMap((c, i) => {
          const out: React.ReactNode[] = [];
          if (i > 0 && giayChuyen(c) > 0)
            out.push(<TransitionSeries.Transition key={'t' + c.id} presentation={trinhChieu(c.chuyen_vao!.ma, width, height)} timing={linearTiming({durationInFrames: f(giayChuyen(c))})} />);
          out.push(
            <TransitionSeries.Sequence key={c.id} durationInFrames={f(giayCanh(c))}>
              <NoiDungCanh c={c} nen={pc.nen} />
            </TransitionSeries.Sequence>,
          );
          return out;
        })}
        {t.ket && (
          <TransitionSeries.Sequence durationInFrames={f(t.ket.giay ?? 2.5)}>
            <AbsoluteFill><Nen ma={pc.nen ?? 'nen_luoi_toi'} /><LopChu c={{kieu: t.ket.kieu ?? 'cta_cuoi', noi_dung: t.ket.noi_dung}} /></AbsoluteFill>
          </TransitionSeries.Sequence>
        )}
      </TransitionSeries>
      {t.phu_de?.bat !== false && (t.phu_de?.doan ?? []).map((d, i) => (
        <Sequence key={'p' + i} from={f(d.tu)} durationInFrames={f(d.den - d.tu)} layout="none">
          <LopChu c={{kieu: t.phu_de?.kieu ?? pc.phu_de ?? 'phu_de_karaoke', noi_dung: d.noi_dung}} />
        </Sequence>
      ))}
      {nhacTep && nguon(nhacTep) && <Audio src={nguon(nhacTep)} loop startFrom={Math.round((t.nhac?.tu ?? 0) * fps)} volume={t.nhac?.am_luong ?? pc.am_luong_nhac ?? 0.12} />}
    </AbsoluteFill>
  );
};
