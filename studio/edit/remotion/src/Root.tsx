import React from 'react';
import {Composition} from 'remotion';
import {TomiEdit} from './TomiEdit';
import {tongGiay} from './thoi-gian';
import type {Timeline} from './kieu';
import mau from '../vi-du/timeline-mau.json';

export const Root: React.FC = () => (
  <Composition
    id="TomiEdit"
    component={TomiEdit as any}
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
