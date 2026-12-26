import React from 'react';
import {Composition} from 'remotion';
import {TomiEdit} from './TomiEdit';
import {tongGiay} from './thoi-gian';
import type {Timeline} from './kieu';
import mau from '../vi-du/timeline-mau.json';
import tv from '../../thu-vien.json';
import {ThuVienCtx} from './nguon';
import type {Muc} from './kieu';

const CoThuVien: React.FC<{timeline: Timeline}> = (p) => (
  <ThuVienCtx.Provider value={(tv as any).muc as Muc[]}>
    <TomiEdit {...p} />
  </ThuVienCtx.Provider>
);

export const Root: React.FC = () => (
  <Composition
    id="TomiEdit"
    component={CoThuVien as any}
    width={1080}
    height={1920}
    fps={30}
    durationInFrames={300}
    defaultProps={{timeline: mau as unknown as Timeline}}
    calculateMetadata={({props}) => {
      const t = (props as any).timeline as Timeline;
      const k = t.khung ?? {rong: 1080, cao: 1920, fps: 30};
      return {width: k.rong, height: k.cao, fps: k.fps, durationInFrames: Math.max(1, Math.round(tongGiay(t) * k.fps))};
    }}
  />
);
