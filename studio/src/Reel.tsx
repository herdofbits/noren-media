import React, {useEffect, useState} from 'react';
import {
  AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, continueRender, delayRender,
  interpolate, staticFile, useCurrentFrame, useVideoConfig,
} from 'remotion';
import '@fontsource/jost/800.css';
import '@fontsource/jost/500.css';
import '@fontsource/shippori-mincho-b1/800.css';
import {CaptionLine} from './Captions';
import {DEEP_NAVY, GOLD, NAVY, PAPER} from './brand';
import {Clip, ReelProps} from './types';

const useFonts = () => {
  const [handle] = useState(() => delayRender('fonts'));
  useEffect(() => {
    Promise.all([
      document.fonts.load('800 80px Jost'),
      document.fonts.load('500 40px Jost'),
      document.fonts.load('800 80px "Shippori Mincho B1"'),
    ]).then(() => continueRender(handle));
  }, [handle]);
};

const ImageClip: React.FC<{c: Clip}> = ({c}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / (c.dur * fps);
  const [x0, y0] = c.panFrom ?? [0, 0];
  const [x1, y1] = c.panTo ?? [0, 0];
  const z = interpolate(t, [0, 1], [c.zoom ?? 1.05, c.zoomTo ?? c.zoom ?? 1.12]);
  const x = interpolate(t, [0, 1], [x0, x1]);
  const y = interpolate(t, [0, 1], [y0, y1]);
  return (
    <AbsoluteFill style={{overflow: 'hidden', backgroundColor: DEEP_NAVY}}>
      <Img
        src={staticFile(c.src)}
        style={{width: '100%', height: '100%', objectFit: 'cover',
          transform: `translate(${x}px, ${y}px) scale(${z})`}}
      />
    </AbsoluteFill>
  );
};

const VideoClip: React.FC<{c: Clip}> = ({c}) => {
  const {fps} = useVideoConfig();
  return (
    <AbsoluteFill style={{overflow: 'hidden', backgroundColor: DEEP_NAVY}}>
      <OffthreadVideo
        src={staticFile(c.src)}
        trimBefore={Math.round((c.start ?? 0) * fps)}
        volume={(f) => {
          const v = c.volume ?? 1;
          const a = c.fadeIn ?? 0;
          const b = c.fadeOut ?? 0;
          const last = Math.round(c.dur * fps) - 1;
          const inG = a ? Math.min(1, f / a) : 1;
          const outG = b ? Math.min(1, (last - f) / b) : 1;
          return v * Math.max(0, Math.min(inG, outG));
        }}
        style={{width: '100%', height: '100%', objectFit: 'cover',
          objectPosition: `50% ${(c.focusY ?? 0.5) * 100}%`,
          transform: `scale(${c.zoom ?? 1})`}}
      />
    </AbsoluteFill>
  );
};

const EndCardView: React.FC<{text: string; sub?: string}> = ({text, sub}) => (
  <AbsoluteFill style={{backgroundColor: NAVY, alignItems: 'center', justifyContent: 'center'}}>
    <div style={{fontFamily: '"Shippori Mincho B1"', fontWeight: 800, color: PAPER,
      fontSize: 96, textAlign: 'center', padding: '0 120px', lineHeight: 1.15}}>{text}</div>
    <div style={{width: 360, height: 3, backgroundColor: GOLD, margin: '48px 0'}} />
    {sub ? <div style={{fontFamily: 'Jost', fontWeight: 500, color: GOLD, fontSize: 44,
      letterSpacing: 6}}>{sub}</div> : null}
  </AbsoluteFill>
);

export const Reel: React.FC<ReelProps> = ({clips, captions, audio, endCard, captionY, hookY, titleY}) => {
  useFonts();
  const {fps} = useVideoConfig();
  const f = (s: number) => Math.round(s * fps);
  const bodyEnd = Math.max(...clips.map((c) => c.at + c.dur));
  return (
    <AbsoluteFill style={{backgroundColor: DEEP_NAVY}}>
      {clips.map((c, i) => (
        <Sequence key={`c${i}`} from={f(c.at)} durationInFrames={f(c.dur)}>
          {c.type === 'image' ? <ImageClip c={c} /> : <VideoClip c={c} />}
        </Sequence>
      ))}
      {(audio ?? []).map((a, i) => (
        <Sequence key={`a${i}`} from={f(a.at ?? 0)}>
          <Audio src={staticFile(a.src)} trimBefore={f(a.start ?? 0)} volume={a.volume ?? 1} />
        </Sequence>
      ))}
      {captions.map((c, i) => (
        <Sequence key={`t${i}`} from={f(c.start)} durationInFrames={Math.max(1, f(c.end) - f(c.start))}>
          <CaptionLine c={c} y={captionY} hookY={hookY} titleY={titleY} />
        </Sequence>
      ))}
      {endCard ? (
        <Sequence from={f(bodyEnd)} durationInFrames={f(endCard.dur)}>
          <EndCardView text={endCard.text} sub={endCard.sub} />
        </Sequence>
      ) : null}
    </AbsoluteFill>
  );
};
