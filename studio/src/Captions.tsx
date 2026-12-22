import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {CAPTION_Y, NAVY, RED, SAFE_RIGHT, W} from './brand';
import {Caption} from './types';

const strip = (w: string) => w.replace(/[^\p{L}\p{N}$¥%]/gu, '').toUpperCase();

export const CaptionLine: React.FC<{c: Caption; y?: number; hookY?: number; titleY?: number}> = ({c, y, hookY, titleY}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const hook = c.style === 'hook' || c.style === 'title';
  const pop = spring({frame, fps, config: {damping: 14, stiffness: 220, mass: 0.6}, durationInFrames: 6});
  const scale = interpolate(pop, [0, 1], [0.88, 1]);
  const redSet = new Set((c.red ?? []).map(strip));
  const size = c.style === 'title' ? 132 : hook ? 92 : 74;
  const stroke = hook ? 14 : 12;
  const words = c.text.split(/[ \t\n]+/);  // a non-breaking space keeps a phrase ("45 minutes") on one line
  return (
    <AbsoluteFill style={{alignItems: 'center', justifyContent: 'flex-start'}}>
      <div
        style={{
          position: 'absolute',
          top: (c.style === 'title' ? (titleY ?? 860) : hook ? (hookY ?? 720) : (y ?? CAPTION_Y)) - size,
          left: 60,
          width: W - 60 - SAFE_RIGHT,
          textAlign: 'center',
          fontFamily: 'Jost',
          fontWeight: 800,
          fontSize: size,
          lineHeight: 1.12,
          letterSpacing: 0.5,
          transform: `scale(${scale})`,
          ...(c.box ? {backgroundColor: 'rgba(23,38,59,0.6)', borderRadius: 18, padding: '10px 28px', width: 'max-content', left: '50%', translate: '-50% 0', maxWidth: W - 60 - SAFE_RIGHT} : {}),
          transformOrigin: 'center center',
        }}
      >
        {words.map((w, i) => {
          const isRed = redSet.has(strip(w));
          return (
            <React.Fragment key={i}>
            <span
              style={{
                whiteSpace: 'nowrap',
                color: isRed ? RED : '#FFFFFF',
                WebkitTextStroke: `${stroke}px ${isRed ? '#FFFFFF' : NAVY}`,
                paintOrder: 'stroke fill',
                textShadow: '0 4px 18px rgba(17,27,43,0.35)',
              }}
            >
              {w}
            </span>
            {i < words.length - 1 ? ' ' : ''}
            </React.Fragment>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
