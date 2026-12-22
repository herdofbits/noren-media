export type Clip = {
  type?: 'video' | 'image';
  src: string;            // file in public/, e.g. "clips/fuji.mp4"
  at: number;             // seconds on the Reel timeline where the clip starts
  dur: number;            // seconds it stays on screen
  start?: number;         // seconds into the source (video only)
  volume?: number;        // 0 mutes (default 1 for video)
  fadeIn?: number;        // audio fade at the start, in frames (2 = 67 ms) to kill clicks
  fadeOut?: number;       // audio fade at the end, in frames; use 0 or 1 when a word runs into the cut
  zoom?: number;          // static scale, e.g. 1.06 to crop a watermark
  panFrom?: [number, number]; // image Ken Burns: x,y offset at start (px)
  panTo?: [number, number];   // x,y offset at end (px)
  zoomTo?: number;        // image zoom at end
  focusY?: number;        // 0..1 vertical crop focus for landscape sources (0.5 centre)
};
export type Caption = {
  text: string;
  start: number;          // seconds
  end: number;            // seconds
  red?: string[];         // words drawn in red with a white stroke (EPIC, FREE)
  style?: 'caption' | 'hook' | 'title';  // title: on-screen words that aren't speech
  box?: boolean;          // navy box behind the text, for pale backgrounds
};
export type Audio = {src: string; at?: number; start?: number; volume?: number};
export type EndCard = {text: string; sub?: string; dur: number};
export type ReelProps = {
  clips: Clip[];
  captions: Caption[];
  audio?: Audio[];
  endCard?: EndCard;
  captionY?: number;      // centre of caption lines; 1100 for b-roll, about 1450 for talking head
  titleY?: number;        // title card position (default 860)
  hookY?: number;         // hook card position; about 380 above a face, 720 on b-roll
};
