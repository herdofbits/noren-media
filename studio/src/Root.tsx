import React from 'react';
import {Composition} from 'remotion';
import {Reel} from './Reel';
import {FPS, H, W} from './brand';
import {ReelProps} from './types';

const defaults: ReelProps = {clips: [], captions: []};

export const Root: React.FC = () => (
  <Composition
    id="Reel"
    component={Reel}
    width={W}
    height={H}
    fps={FPS}
    durationInFrames={30}
    defaultProps={defaults}
    calculateMetadata={({props}) => {
      const body = props.clips.length ? Math.max(...props.clips.map((c) => c.at + c.dur)) : 1;
      const total = body + (props.endCard?.dur ?? 0);
      return {durationInFrames: Math.max(1, Math.round(total * FPS))};
    }}
  />
);
