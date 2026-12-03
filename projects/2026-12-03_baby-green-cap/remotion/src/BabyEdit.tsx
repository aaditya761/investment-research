import React from "react";
import {
  AbsoluteFill,
  Img,
  interpolate,
  random,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { Audio } from "@remotion/media";
import { loadFont } from "@remotion/fonts";
import META from "./babyMeta.json";

loadFont({ family: "Baloo 2", url: staticFile("fonts/Baloo2.ttf"), weight: "400 800" });
const FONT = "'Baloo 2', 'Noto Color Emoji', sans-serif";
const INK = "#3A2A1E";
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

// Timing (frames @30fps) — keep in sync with music.py
const T = { hook: 4, hook2: 16, wait: 92, laugh: 258, cta: 300 };

// ------------------------------------------------------------------ background
const Nursery: React.FC = () => {
  const f = useCurrentFrame();
  const flags = ["#8A9A3B", "#F6E7C8", "#F4B8A3", "#B9D3A0", "#F6E7C8", "#8A9A3B", "#F4B8A3", "#B9D3A0", "#F6E7C8"];
  return (
    <AbsoluteFill style={{ background: "linear-gradient(#FFF6E9 0%, #F3EEDC 55%, #E9E4CC 100%)" }}>
      {/* soft wall pattern: little dots */}
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, opacity: 0.35 }}>
        {Array.from({ length: 60 }).map((_, i) => (
          <circle key={i} cx={(i % 6) * 190 + ((Math.floor(i / 6) % 2) * 95) + 40} cy={Math.floor(i / 6) * 150 + 60} r={7} fill="#D9C9A3" />
        ))}
      </svg>
      {/* bunting */}
      <svg width={1080} height={260} style={{ position: "absolute", top: 120 }}>
        <path d="M-20,30 Q540,140 1100,30" stroke="#A08B6A" strokeWidth={4} fill="none" />
        {flags.map((c, i) => {
          const x = 30 + i * 118;
          const y = 30 + 110 * 4 * ((x + 20) / 1120) * (1 - (x + 20) / 1120) * 0.97;
          const sway = Math.sin(f / 14 + i) * 4;
          return (
            <path key={i} d={`M${x - 42},${y} L${x + 42},${y} L${x},${y + 95} Z`} fill={c}
              stroke="#A08B6A" strokeWidth={2} transform={`rotate(${sway} ${x} ${y})`} />
          );
        })}
      </svg>
      {/* fairy-light bokeh */}
      {Array.from({ length: 18 }).map((_, i) => {
        const x = random(`bx${i}`) * 1080;
        const y = 330 + random(`by${i}`) * 900;
        const r = 18 + random(`br${i}`) * 34;
        const tw = 0.25 + 0.25 * (1 + Math.sin(f / 9 + i * 1.7)) / 2;
        return (
          <div key={i} style={{
            position: "absolute", left: x - r, top: y - r, width: r * 2, height: r * 2, borderRadius: "50%",
            background: "radial-gradient(circle, rgba(255,226,150,0.95) 0%, rgba(255,226,150,0) 70%)", opacity: tw,
          }} />
        );
      })}
      {/* wooden floor */}
      <div style={{ position: "absolute", left: 0, right: 0, top: 1500, bottom: 0, background: "linear-gradient(#D8B48A, #C49A6C)" }}>
        {Array.from({ length: 7 }).map((_, i) => (
          <div key={i} style={{ position: "absolute", left: 0, right: 0, top: 40 + i * 85, height: 3, background: "rgba(120,80,40,0.18)" }} />
        ))}
      </div>
      {/* soft rug */}
      <div style={{ position: "absolute", left: 40, width: 1000, top: 1560, height: 230, borderRadius: "50%", background: "#F7EFE2", boxShadow: "0 10px 0 rgba(0,0,0,0.06)" }} />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ basket
// Baby layer placement: the stabilized cut-out is scaled up and moved so the hand gap (y~1035 in the
// layer) lands just under the blanket rim. Y_screen = BABY.ty + BABY.s * y_layer.
const BABY = { s: 1.16, ty: -24 };
const BASKET = { cx: 540, rimY: 1210, w: 820, bottom: 1690 };
const CLIP_Y = BASKET.rimY + 70;   // nothing of the baby layer shows below the rim

const BasketBack: React.FC = () => (
  <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
    <ellipse cx={BASKET.cx} cy={BASKET.rimY + 30} rx={BASKET.w / 2 - 20} ry={70} fill="#6B4A2B" />
  </svg>
);

const BasketFront: React.FC = () => {
  const { cx, rimY, w, bottom } = BASKET;
  const L = cx - w / 2, R = cx + w / 2;
  const body = `M${L + 10},${rimY + 40} L${R - 10},${rimY + 40} L${R - 70},${bottom - 30} Q${cx},${bottom + 30} ${L + 70},${bottom - 30} Z`;
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
      <defs>
        <pattern id="weave" width="60" height="44" patternUnits="userSpaceOnUse">
          <rect width="60" height="44" fill="#C8955C" />
          <path d="M0,11 Q15,0 30,11 T60,11" stroke="#A9733E" strokeWidth="9" fill="none" />
          <path d="M0,33 Q15,44 30,33 T60,33" stroke="#B7804A" strokeWidth="9" fill="none" />
          <path d="M30,0 L30,44" stroke="#8E5E31" strokeWidth="3" opacity="0.5" />
        </pattern>
        <linearGradient id="shade" x1="0" x2="1">
          <stop offset="0" stopColor="#000" stopOpacity="0.25" />
          <stop offset="0.35" stopColor="#000" stopOpacity="0" />
          <stop offset="0.7" stopColor="#000" stopOpacity="0" />
          <stop offset="1" stopColor="#000" stopOpacity="0.28" />
        </linearGradient>
      </defs>
      <ellipse cx={cx} cy={bottom + 5} rx={w / 2 - 40} ry={40} fill="rgba(60,40,20,0.25)" />
      <path d={body} fill="url(#weave)" stroke="#7A4F27" strokeWidth={6} />
      <path d={body} fill="url(#shade)" />
      {/* fluffy blanket rim (hides where the hand was) */}
      <g fill="#FBF6EE" stroke="#E6DCCB" strokeWidth={3}>
        {Array.from({ length: 13 }).map((_, i) => {
          const x = L + 20 + i * ((w - 40) / 12);
          const dome = -38 * Math.sin((Math.PI * i) / 12);
          return <circle key={i} cx={x} cy={rimY + 55 + dome} r={58 + (i % 2) * 10} />;
        })}
      </g>
      <g fill="#FBF6EE">
        <rect x={L + 20} y={rimY + 60} width={w - 40} height={60} rx={30} />
      </g>
      {/* little knit heart tag */}
      <path d={`M${cx},${bottom - 120} c-30,-30 -60,0 -30,30 l30,30 l30,-30 c30,-30 0,-60 -30,-30 z`} fill="#8A9A3B" stroke="#6E7B2C" strokeWidth={4} />
    </svg>
  );
};

// ------------------------------------------------------------------ baby
const Baby: React.FC = () => {
  const f = useCurrentFrame();
  const n = Math.min(f + 1, META.frames);
  return (
    <div style={{ position: "absolute", inset: 0, clipPath: `inset(0px 0px ${1920 - CLIP_Y}px 0px)` }}>
      <Img
        src={staticFile(`baby/${String(n).padStart(4, "0")}.png`)}
        style={{
          position: "absolute", left: 0, top: 0, width: 1080, height: 1920,
          translate: `${540 - 540 * BABY.s}px ${BABY.ty}px`, scale: `${BABY.s}`, transformOrigin: "0px 0px",
          filter: "drop-shadow(0 18px 18px rgba(80,50,20,0.25))",
        }}
      />
    </div>
  );
};

const Hearts: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      {Array.from({ length: 10 }).map((_, i) => {
        const start = 20 + i * 32;
        const p = (f - start) / 110;
        if (p < 0 || p > 1) return null;
        const x = 140 + random(`hx${i}`) * 800;
        const y = 1250 - p * 900;
        const s = 0.6 + random(`hs${i}`) * 0.7;
        return (
          <svg key={i} width={70} height={64} viewBox="0 0 70 64" style={{
            position: "absolute", left: x + Math.sin(p * 8 + i) * 30, top: y, scale: `${s}`,
            opacity: interpolate(p, [0, 0.15, 0.8, 1], [0, 0.9, 0.9, 0]),
          }}>
            <path d="M35,60 L8,32 C-6,16 10,-6 35,14 C60,-6 76,16 62,32 Z" fill={i % 2 ? "#F4A6A0" : "#9DB36B"} />
          </svg>
        );
      })}
    </AbsoluteFill>
  );
};

const Sparkles: React.FC = () => {
  const f = useCurrentFrame();
  const e = f - T.laugh;
  if (e < 0) return null;
  const pts = [[230, 380], [850, 420], [190, 760], [900, 780], [540, 230], [310, 560], [780, 300]];
  return (
    <AbsoluteFill>
      {pts.map(([x, y], i) => {
        const s = Math.max(0, Math.sin((e - i * 3) / 7));
        return (
          <svg key={i} width={90} height={90} viewBox="-45 -45 90 90" style={{ position: "absolute", left: x - 45, top: y - 45, scale: `${s}`, rotate: `${e * 3}deg` }}>
            <path d="M0,-40 C5,-8 8,-5 40,0 C8,5 5,8 0,40 C-5,8 -8,5 -40,0 C-8,-5 -5,-8 0,-40 Z" fill="#FFD66B" stroke="#E8A93A" strokeWidth={3} />
          </svg>
        );
      })}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ light & mood
// Warm window light from the top-left + soft vignette: makes the whole scene feel cosy and filmic.
const Mood: React.FC = () => {
  const f = useCurrentFrame();
  const breathe = 0.85 + 0.15 * Math.sin(f / 40);
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <AbsoluteFill style={{
        background: "radial-gradient(ellipse 70% 45% at 12% 8%, rgba(255,228,170,0.55) 0%, rgba(255,228,170,0) 70%)",
        opacity: breathe, mixBlendMode: "screen",
      }} />
      <AbsoluteFill style={{
        background: "linear-gradient(118deg, rgba(255,240,200,0) 30%, rgba(255,240,200,0.16) 38%, rgba(255,240,200,0) 46%, rgba(255,240,200,0) 52%, rgba(255,240,200,0.12) 58%, rgba(255,240,200,0) 66%)",
        mixBlendMode: "screen",
      }} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 85% 75% at 50% 45%, rgba(0,0,0,0) 60%, rgba(70,45,25,0.28) 100%)" }} />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ text
type Platform = "reels" | "shorts" | "youtube";

const Caption: React.FC<{ from: number; to?: number; y: number; cx?: number; size?: number; children: React.ReactNode; bg?: string; color?: string; rotate?: number; wrap?: boolean }> = ({
  from, to = 99999, y, cx = 540, size = 92, children, bg = "#FFFFFF", color = INK, rotate = -2, wrap = false,
}) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (f < from || f >= to) return null;
  const pop = spring({ frame: f - from, fps, config: { damping: 9, stiffness: 200 } });
  const out = interpolate(f, [to - 6, to], [1, 0], clamp);
  return (
    <div style={{ position: "absolute", left: cx - 600, width: 1200, top: y, display: "flex", justifyContent: "center" }}>
      <div style={{
        fontFamily: FONT, fontWeight: 800, fontSize: size, lineHeight: 1.08, color, textAlign: "center",
        background: bg, padding: "14px 34px 6px", borderRadius: 36, border: `6px solid ${INK}`,
        boxShadow: `0 10px 0 ${INK}`, scale: `${interpolate(pop, [0, 1], [0.3, 1]) * out}`, rotate: `${rotate}deg`,
        maxWidth: 1000, whiteSpace: wrap ? "normal" : "nowrap",
      }}>
        {children}
      </div>
    </div>
  );
};

const ctaText = (p: Platform) => (p === "reels" ? "Follow for daily cuteness 💚" : "Subscribe for more 🔔💚");

// The picture itself (no captions): nursery, basket, baby, hearts, sparkles, light.
const Scene: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  // gentle push-in through the clip + a punch-in on the big laugh
  const punch = spring({ frame: f - T.laugh, fps, config: { damping: 12, stiffness: 120 } });
  const zoom = interpolate(f, [0, T.laugh], [1.0, 1.06], clamp) + 0.12 * (f >= T.laugh ? punch : 0);
  return (
    <AbsoluteFill style={{ backgroundColor: "#F3EEDC", overflow: "hidden", width: 1080, height: 1920 }}>
      <Nursery />
      <Hearts />
      <AbsoluteFill style={{ scale: `${zoom}`, transformOrigin: "540px 760px" }}>
        <BasketBack />
        <Baby />
        <BasketFront />
      </AbsoluteFill>
      <Sparkles />
      <Mood />
    </AbsoluteFill>
  );
};

// 9:16 — Instagram Reels / YouTube Shorts
export const BabyEdit: React.FC<{ platform: Platform }> = ({ platform }) => (
  <AbsoluteFill style={{ backgroundColor: "#F3EEDC", overflow: "hidden" }}>
    <Audio src={staticFile("music.wav")} />
    <Scene />
    <Caption from={T.hook} to={84} y={110} size={60} rotate={-3}>Matching cap + sweater 🧶💚</Caption>
    <Caption from={T.hook2} to={84} y={1400} size={92} bg="#9DB36B" color="#FFFFFF" rotate={2}>= cuteness overload 🥹</Caption>
    <Caption from={T.wait} to={250} y={1410} size={78} rotate={-2}>Wait for the smile... 😍</Caption>
    <Caption from={T.laugh} y={1400} size={96} bg="#F4A6A0" color="#FFFFFF" rotate={2}>THAT LAUGH 😭💚</Caption>
    <Caption from={T.cta} y={110} size={66} rotate={-2}>Rate this smile 1-10 👇</Caption>
    <Caption from={T.cta + 12} y={1590} size={54} bg="#9DB36B" color="#FFFFFF" rotate={-1}>{ctaText(platform)}</Caption>
  </AbsoluteFill>
);

// 16:9 — regular YouTube. The 9:16 scene sits in the centre; a blurred, enlarged copy fills the sides,
// and the captions move into the side columns.
const WS = 1080 / 1920;            // scene scale to fit 1080 px height
const COL = (1920 - 1080 * WS) / 2; // side column width (~656)
export const BabyWide: React.FC = () => {
  const L = COL / 2, R = 1920 - COL / 2;
  return (
    <AbsoluteFill style={{ backgroundColor: "#F3EEDC", overflow: "hidden" }}>
      <Audio src={staticFile("music.wav")} />
      <div style={{ position: "absolute", left: (1920 - 1080 * 1.78) / 2, top: (1080 - 1920 * 1.78) / 2 + 300, width: 1080, height: 1920,
        scale: "1.78", transformOrigin: "50% 50%", filter: "blur(28px) brightness(1.04) saturate(0.95)" }}>
        <Scene />
      </div>
      <AbsoluteFill style={{ background: "rgba(255,246,233,0.25)" }} />
      <div style={{ position: "absolute", left: COL, top: 0, width: 1080, height: 1920, scale: `${WS}`, transformOrigin: "0 0",
        boxShadow: "0 0 80px rgba(80,50,20,0.35)" }}>
        <Scene />
      </div>
      <Caption cx={L} from={T.hook} to={84} y={250} size={70} rotate={-3} wrap>Matching cap<br />+ sweater 🧶💚</Caption>
      <Caption cx={R} from={T.hook2} to={84} y={560} size={76} bg="#9DB36B" color="#FFFFFF" rotate={2} wrap>= cuteness<br />overload 🥹</Caption>
      <Caption cx={R} from={T.wait} to={250} y={420} size={76} rotate={-2} wrap>Wait for<br />the smile... 😍</Caption>
      <Caption cx={L} from={T.laugh} y={380} size={100} bg="#F4A6A0" color="#FFFFFF" rotate={2} wrap>THAT<br />LAUGH 😭💚</Caption>
      <Caption cx={R} from={T.cta} y={300} size={68} rotate={-2} wrap>Rate this smile<br />1-10 👇</Caption>
      <Caption cx={R} from={T.cta + 12} y={620} size={52} bg="#9DB36B" color="#FFFFFF" rotate={-1} wrap>Subscribe for<br />more 🔔💚</Caption>
    </AbsoluteFill>
  );
};
