import React from 'react';
import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {useThuVien} from './nguon';
import type {Chu} from './kieu';

const FONT = 'TomiSans, sans-serif';
const vien = '0 0 2px #000, 0 3px 10px rgba(0,0,0,.65)';
const net: React.CSSProperties = {WebkitTextStroke: '6px rgba(0,0,0,.85)', paintOrder: 'stroke fill'};

// "Từ *khóa* nhấn" → từ trong dấu * được tô màu nhấn
const toTu = (s: string, nhan: string) =>
  s.split(/(\*[^*]+\*)/g).map((p, i) =>
    p.startsWith('*') ? <span key={i} style={{color: nhan}}>{p.slice(1, -1)}</span> : <span key={i}>{p}</span>,
  );

export const LopChu: React.FC<{c: Chu}> = ({c}) => {
  const f = useCurrentFrame();
  const {fps, width, height} = useVideoConfig();
  const ts = useThuVien().thongSo('kieu_chu', c.kieu);
  const vao = spring({frame: f, fps, config: {damping: 14, stiffness: 160}});
  const nhan = ts.mau_nhan ?? '#ff7a1a';
  const co = ts.co ?? 54;
  const goc: React.CSSProperties = {position: 'absolute', left: 0, right: 0, textAlign: 'center', fontFamily: FONT, fontWeight: 800, color: ts.mau ?? '#fff', padding: '0 70px', lineHeight: 1.2};
  switch (c.kieu) {
    case 'tieu_de_hero': {
      const [d1, d2] = c.noi_dung.split('\n');
      return (
        <div style={{...goc, top: height * 0.3, fontSize: co, fontFamily: 'TomiTieuDe, sans-serif', textTransform: 'uppercase', transform: `scale(${interpolate(vao, [0, 1], [0.6, 1])})`, opacity: vao, textShadow: vien}}>
          <div>{d1}</div>
          {d2 && <div style={{color: nhan}}>{d2}</div>}
        </div>
      );
    }
    case 'the_buoc': {
      const [chip, ...con] = c.noi_dung.split('|');
      return (
        <div style={{...goc, top: height * 0.16, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 18, opacity: vao, transform: `translateY(${(1 - vao) * 30}px)`}}>
          <span style={{background: ts.nen ?? '#ff4d2e', borderRadius: 10, padding: '6px 16px', fontSize: co}}>{chip.trim()}</span>
          <span style={{fontSize: co * 1.5, fontFamily: 'TomiSerif, serif', fontWeight: 400}}>{con.join('|').trim()}</span>
        </div>
      );
    }
    case 'moc_gio': { // "8:00|Đi mua hoa"
      const [gio, ...hd] = c.noi_dung.split('|');
      return (
        <div style={{...goc, ...net, top: height * 0.14, textShadow: vien, opacity: vao}}>
          <div style={{fontSize: co, lineHeight: 1}}>{gio.trim()}</div>
          {hd.length > 0 && <div style={{fontSize: ts.co_phu ?? 36, fontWeight: 600, marginTop: 8}}>{hd.join('|').trim()}</div>}
        </div>
      );
    }
    case 'dem_so':
      return <div style={{position: 'absolute', left: '50%', top: '48%', fontFamily: FONT, fontWeight: 800, fontSize: co, color: '#fff', textShadow: vien, transform: `translateY(${(1 - vao) * 20}px)`, opacity: vao}}>{c.noi_dung}</div>;
    case 'chip_tu_khoa':
      return (
        <div style={{...goc, top: height * 0.72, opacity: vao, transform: `translateX(${(1 - vao) * -60}px)`}}>
          <span style={{background: ts.nen ?? '#fff', color: ts.mau ?? '#111', borderRadius: 999, padding: '10px 26px', fontSize: co}}>{c.noi_dung}</span>
        </div>
      );
    case 'meo_ghi_chu':
      return (
        <div style={{...goc, top: height * 0.74, opacity: vao}}>
          <div style={{display: 'inline-block', background: 'rgba(255,255,255,.92)', color: '#222', borderRadius: 16, padding: '14px 22px', fontSize: co, fontWeight: 600, textAlign: 'left'}}>💡 {c.noi_dung}</div>
        </div>
      );
    case 'nguon_tin':
      return <div style={{...goc, bottom: 60, fontSize: co, fontWeight: 500, opacity: ts.do_mo ?? 0.8, textShadow: vien}}>{c.noi_dung}</div>;
    case 'lower_third':
      return (
        <div style={{position: 'absolute', left: 60, top: height * 0.62, fontFamily: FONT, color: '#fff', transform: `translateX(${(1 - vao) * -400}px)`}}>
          <div style={{background: nhan, padding: '8px 18px', fontSize: co, fontWeight: 800, display: 'inline-block'}}>{c.noi_dung.split('|')[0]}</div>
          <div style={{background: 'rgba(0,0,0,.7)', padding: '6px 18px', fontSize: co * 0.75}}>{c.noi_dung.split('|')[1] ?? ''}</div>
        </div>
      );
    case 'cta_cuoi':
      return (
        <div style={{...goc, top: height * 0.42, fontSize: co, transform: `scale(${interpolate(vao, [0, 1], [0.8, 1])})`, textShadow: vien}}>
          {toTu(c.noi_dung, nhan)}
        </div>
      );
    default: // phu_de_karaoke, phu_de_tu_khoa
      return (
        <div style={{...goc, ...net, top: height * 0.74, width, fontSize: co, textShadow: vien, opacity: Math.min(1, f / 3)}}>
          {toTu(c.noi_dung, nhan)}
        </div>
      );
  }
};
