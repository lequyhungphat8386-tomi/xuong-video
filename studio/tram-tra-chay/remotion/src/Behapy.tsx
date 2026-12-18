import React from 'react';
import {AbsoluteFill, Audio, Img, Loop, OffthreadVideo, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {loadFont} from '@remotion/fonts';

const FPS = 30;
const GREEN = '#1e5c34';
const GREEN_D = '#103a20';
const CREAM = '#faf6ec';
const SAFE_X = 110;
const FONT = 'Be Vietnam Pro';
loadFont({family: FONT, url: staticFile('fonts/BeVietnamPro-ExtraBold.ttf'), weight: '800'});
loadFont({family: FONT, url: staticFile('fonts/BeVietnamPro-Bold.ttf'), weight: '700'});
loadFont({family: FONT, url: staticFile('fonts/BeVietnamPro-Medium.ttf'), weight: '500'});

type Word = {t0: number; t1: number; w: string};
export type Props = {
  ten: string; total: number; vdur: number; voice: string; music: string | null; musicVol: number;
  bgs: {t0: number; t1: number; src: string; dur: number; k: number}[];
  scenes: {a: number; b: number; chu: string; so?: string; nguon?: string; ds: {chu: string; t: number}[];
    tron?: {chu: string; t: number; src: string; anh: boolean}[]}[];
  subs: {t0: number; t1: number; words: Word[]}[];
  sfx: {t: number; src: string; v: number}[];
  logo: string; phone: string; web: string;
};

const f = (s: number) => Math.round(s * FPS);
const XF = 8; // khung hình chồng mờ giữa 2 cảnh

const Bg: React.FC<{src: string; len: number; dur: number}> = ({src, len, dur}) => {
  const fr = useCurrentFrame();
  const op = interpolate(fr, [0, XF], [0, 1], {extrapolateRight: 'clamp'});
  const z = interpolate(fr, [0, len], [1.0, 1.07]);
  const clipF = Math.max(1, Math.floor(dur * FPS) - 2);
  return (
    <AbsoluteFill style={{opacity: op}}>
      <Loop durationInFrames={clipF}>
        <AbsoluteFill style={{transform: `scale(${z})`}}>
          <OffthreadVideo src={staticFile(src)} muted
            style={{width: '100%', height: '100%', objectFit: 'cover', filter: 'saturate(1.18) brightness(1.03) contrast(1.04)'}} />
        </AbsoluteFill>
      </Loop>
    </AbsoluteFill>
  );
};

const Shade: React.FC = () => (
  <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.45) 0%, rgba(0,0,0,0) 32%, rgba(0,0,0,0) 58%, rgba(0,0,0,0.55) 100%)'}} />
);

const Headline: React.FC<{text: string; so?: string}> = ({text, so}) => {
  const fr = useCurrentFrame();
  const {fps} = useVideoConfig();
  const sp = spring({frame: fr, fps, config: {damping: 14, stiffness: 140}});
  const sp2 = spring({frame: fr - 9, fps, config: {damping: 12, stiffness: 120}});
  const lines = text.split('\n');
  const big = Math.max(...lines.map((l) => l.length)) <= 14;
  return (
    <div style={{position: 'absolute', top: 300, left: SAFE_X - 20, right: SAFE_X - 20, textAlign: 'center',
      transform: `translateY(${(1 - sp) * 40}px) scale(${0.92 + 0.08 * sp})`, opacity: sp}}>
      {lines.map((l, i) => (
        <div key={i} style={{fontFamily: FONT, fontWeight: 800, fontSize: big ? 92 : 76, lineHeight: 1.12, color: 'white',
          textShadow: '0 4px 18px rgba(0,0,0,0.55), 0 2px 4px rgba(0,0,0,0.5)', letterSpacing: 0.5}}>{l}</div>
      ))}
      {so ? (
        <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 168, color: 'white', marginTop: 20,
          transform: `scale(${0.6 + 0.4 * sp2})`, opacity: sp2, textShadow: '0 6px 24px rgba(0,0,0,0.5)'}}>{so}</div>
      ) : null}
    </div>
  );
};

const Item: React.FC<{text: string; y: number}> = ({text, y}) => {
  const fr = useCurrentFrame();
  const {fps} = useVideoConfig();
  const sp = spring({frame: fr, fps, config: {damping: 15, stiffness: 160}});
  return (
    <div style={{position: 'absolute', left: SAFE_X, top: y, transform: `translateX(${(1 - sp) * -60}px)`, opacity: sp,
      display: 'flex', alignItems: 'center', background: 'rgba(255,255,255,0.94)', borderRadius: 18, height: 112,
      paddingRight: 44, boxShadow: '0 10px 30px rgba(0,0,0,0.18)', overflow: 'hidden'}}>
      <div style={{width: 16, height: '100%', background: GREEN}} />
      <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 60, color: GREEN_D, marginLeft: 36}}>{text}</div>
    </div>
  );
};

// Ô tròn thành phần (TR-K29): bật lên đúng lúc đọc tên, xếp lưới 2 cột như video mẫu
const Circle: React.FC<{src: string; anh: boolean; chu: string; j: number; n: number}> = ({src, anh, chu, j, n}) => {
  const fr = useCurrentFrame();
  const {fps} = useVideoConfig();
  const sp = spring({frame: fr, fps, config: {damping: 11, stiffness: 150}});
  const D = 300;
  const col = j % 2, row = Math.floor(j / 2);
  const lone = n % 2 === 1 && j === n - 1;
  const x = lone ? 540 - D / 2 : (col === 0 ? 540 - D - 30 : 540 + 30);
  const y = 470 + row * (D + 95);
  const media = anh ? <Img src={staticFile(src)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
    : <OffthreadVideo src={staticFile(src)} muted style={{width: '100%', height: '100%', objectFit: 'cover'}} />;
  return (
    <div style={{position: 'absolute', left: x, top: y, width: D, transform: `scale(${sp})`, opacity: Math.min(1, sp * 1.5)}}>
      <div style={{width: D, height: D, borderRadius: '50%', overflow: 'hidden', border: '9px solid #fff',
        boxShadow: '0 14px 40px rgba(0,0,0,0.35)', boxSizing: 'border-box'}}>{media}</div>
      <div style={{marginTop: 14, textAlign: 'center', fontFamily: FONT, fontWeight: 800, fontSize: 50, color: '#fff',
        textShadow: '0 3px 12px rgba(0,0,0,0.7)'}}>{chu}</div>
    </div>
  );
};

const Source: React.FC<{text: string}> = ({text}) => {
  const fr = useCurrentFrame();
  const op = interpolate(fr, [6, 18], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <div style={{position: 'absolute', left: SAFE_X, top: 1236, opacity: op, background: 'rgba(0,0,0,0.55)', borderRadius: 30,
      padding: '8px 20px', fontFamily: FONT, fontWeight: 500, fontSize: 30, color: 'rgba(255,255,255,0.95)'}}>{text}</div>
  );
};

const Subtitle: React.FC<{words: Word[]; t0: number}> = ({words, t0}) => {
  const fr = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = t0 + fr / fps;
  const sp = spring({frame: fr, fps, config: {damping: 16, stiffness: 220}});
  return (
    <div style={{position: 'absolute', top: 1310, left: SAFE_X + 20, right: SAFE_X + 20, textAlign: 'center',
      transform: `scale(${0.94 + 0.06 * sp})`, opacity: Math.min(1, sp * 1.5)}}>
      {words.map((w, i) => {
        const on = t >= w.t0 - 0.03;
        return (
          <span key={i} style={{fontFamily: FONT, fontWeight: 800, fontSize: 58, lineHeight: 1.25,
            color: on && t <= w.t1 + 0.05 ? '#ffe25c' : 'white',
            WebkitTextStroke: '10px rgba(10,40,20,0.95)', paintOrder: 'stroke fill', marginRight: 14,
            display: 'inline-block'}}>{w.w}</span>
        );
      })}
    </div>
  );
};

const EndCard: React.FC<{logo: string; phone: string; web: string}> = ({logo, phone, web}) => {
  const fr = useCurrentFrame();
  const {fps} = useVideoConfig();
  const sp = spring({frame: fr, fps, config: {damping: 15, stiffness: 120}});
  return (
    <div style={{position: 'absolute', left: 90, right: 90, top: 470, height: 820, borderRadius: 48, background: 'rgba(250,246,236,0.93)',
      transform: `translateY(${(1 - sp) * 60}px) scale(${0.95 + 0.05 * sp})`, opacity: sp, display: 'flex', flexDirection: 'column',
      alignItems: 'center', justifyContent: 'center', boxShadow: '0 20px 60px rgba(0,0,0,0.25)'}}>
      <Img src={staticFile(logo)} style={{width: 560}} />
      <div style={{fontFamily: FONT, fontWeight: 700, fontSize: 44, color: GREEN, marginTop: 50}}>Gọi / Zalo</div>
      <div style={{marginTop: 20, background: GREEN, borderRadius: 60, padding: '18px 70px', fontFamily: FONT, fontWeight: 800,
        fontSize: 84, color: 'white'}}>{phone}</div>
      <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 52, color: GREEN_D, marginTop: 40}}>{web}</div>
    </div>
  );
};

export const Behapy: React.FC<Props> = (p) => {
  const fr = useCurrentFrame();
  const total = f(p.total);
  const musicVol = (x: number) =>
    p.musicVol * interpolate(x, [0, 18, total - 36, total], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{backgroundColor: CREAM}}>
      {p.bgs.map((b, i) => {
        const from = Math.max(0, f(b.t0) - (i ? XF : 0));
        const len = f(b.t1) - from + 1;
        return (
          <Sequence key={'bg' + i} from={from} durationInFrames={len}>
            <Bg src={b.src} len={len} dur={b.dur} />
          </Sequence>
        );
      })}
      <Shade />
      <Img src={staticFile(p.logo)} style={{position: 'absolute', left: SAFE_X, top: 150, width: 250}} />
      {p.scenes.map((s, k) => {
        const from = f(s.a);
        const end = Math.min(f(s.b), f(p.vdur));
        if (end <= from) return null;
        return (
          <Sequence key={'sc' + k} from={from} durationInFrames={end - from}>
            {s.chu ? <Headline text={s.chu} so={s.so} /> : null}
            {s.ds.map((it, j) => (
              <Sequence key={j} from={f(it.t)}>
                <Item text={it.chu} y={560 + j * 132} />
              </Sequence>
            ))}
            {(s.tron || []).map((it, j) => (
              <Sequence key={'t' + j} from={f(it.t)}>
                <Circle src={it.src} anh={it.anh} chu={it.chu} j={j} n={(s.tron || []).length} />
              </Sequence>
            ))}
            {s.nguon ? <Source text={s.nguon} /> : null}
          </Sequence>
        );
      })}
      {p.subs.map((s, i) => {
        const from = f(s.t0);
        const nxt = i + 1 < p.subs.length ? f(p.subs[i + 1].t0) : f(s.t1) + 6;
        return (
          <Sequence key={'sub' + i} from={from} durationInFrames={Math.max(1, Math.min(nxt, f(s.t1) + 8) - from)}>
            <Subtitle words={s.words} t0={s.t0} />
          </Sequence>
        );
      })}
      <Sequence from={f(p.vdur)}>
        <EndCard logo={p.logo} phone={p.phone} web={p.web} />
      </Sequence>
      <Audio src={staticFile(p.voice)} />
      {p.music ? <Audio src={staticFile(p.music)} loop volume={musicVol} /> : null}
      {p.sfx.map((s, i) => (
        <Sequence key={'fx' + i} from={f(s.t)}>
          <Audio src={staticFile(s.src)} volume={s.v} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
