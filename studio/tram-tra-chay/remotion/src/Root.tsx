import React from 'react';
import {Composition} from 'remotion';
import {Behapy, Props} from './Behapy';

export const Root: React.FC = () => (
  <Composition
    id="Behapy"
    component={Behapy as any}
    width={1080}
    height={1920}
    fps={30}
    durationInFrames={300}
    defaultProps={{} as Props}
    calculateMetadata={({props}: {props: Props}) => ({durationInFrames: Math.ceil((props.total || 10) * 30)})}
  />
);
