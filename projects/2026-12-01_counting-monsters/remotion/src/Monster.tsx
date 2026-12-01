import React from "react";

// A googly-eyed monster drawn in SVG. viewBox is 200x220 with the feet at the bottom edge.
// Everything animated is passed in as props so the scene controls all timing.

export type MonsterProps = {
  x: number; // centre x in px
  feetY: number; // y of the feet in px
  size: number; // width in px
  color: string;
  eyes: number; // 1-5 (Blobby uses 2)
  top: "antenna" | "horns" | "tuft" | "ears" | "bobble" | "none";
  dropY?: number; // extra vertical offset (drop-in / jump), px
  rotate?: number; // deg
  scaleX?: number;
  scaleY?: number;
  lookX?: number; // -1..1
  lookY?: number; // -1..1
  blink?: number; // 0 open .. 1 closed
  mouthOpen?: number; // 0 smile .. 1 wide open
  waveArm?: number; // 0 down .. 1 waving (angle supplied by waveAngle)
  waveAngle?: number;
  shadesY?: number | null; // null = no sunglasses; 0 = on the eyes; negative = above
  opacity?: number;
};

const EYES: Record<number, [number, number, number][]> = {
  1: [[100, 82, 34]],
  2: [
    [68, 84, 24],
    [132, 84, 24],
  ],
  3: [
    [58, 92, 19],
    [100, 66, 21],
    [142, 92, 19],
  ],
  4: [
    [62, 66, 17],
    [138, 66, 17],
    [74, 108, 15],
    [126, 108, 15],
  ],
  5: [
    [48, 98, 15],
    [72, 66, 15],
    [100, 52, 16],
    [128, 66, 15],
    [152, 98, 15],
  ],
};

const shade = (hex: string, amt: number) => {
  const n = parseInt(hex.slice(1), 16);
  const c = (v: number) => Math.max(0, Math.min(255, Math.round(v + amt * 255)));
  const r = c((n >> 16) & 255);
  const g = c((n >> 8) & 255);
  const b = c(n & 255);
  return `rgb(${r},${g},${b})`;
};

const INK = "#2B1B3D";

export const Monster: React.FC<MonsterProps> = (p) => {
  const {
    x, feetY, size, color, eyes, top,
    dropY = 0, rotate = 0, scaleX = 1, scaleY = 1, lookX = 0, lookY = 0,
    blink = 0, mouthOpen = 0, waveArm = 0, waveAngle = 0, shadesY = null, opacity = 1,
  } = p;
  const h = size * 1.1;
  const dark = shade(color, -0.18);
  const light = shade(color, 0.22);
  const eyeList = EYES[eyes] ?? EYES[2];
  const rightArm = -20 + waveArm * (-130 + waveAngle);

  return (
    <div
      style={{
        position: "absolute",
        left: x - size / 2,
        top: feetY - h,
        width: size,
        height: h,
        translate: `0px ${dropY}px`,
        rotate: `${rotate}deg`,
        scale: `${scaleX} ${scaleY}`,
        transformOrigin: "50% 100%",
        opacity,
      }}
    >
      <svg viewBox="0 0 200 220" width={size} height={h} style={{ overflow: "visible" }}>
        {/* shadow */}
        <ellipse cx={100} cy={216} rx={80} ry={10} fill="rgba(0,0,0,0.15)" />
        {/* top decoration */}
        {top === "antenna" && (
          <g stroke={dark} strokeWidth={7} strokeLinecap="round" fill={light}>
            <path d="M80,24 Q70,-6 58,-14" fill="none" />
            <path d="M120,24 Q130,-6 142,-14" fill="none" />
            <circle cx={58} cy={-16} r={11} />
            <circle cx={142} cy={-16} r={11} />
          </g>
        )}
        {top === "horns" && (
          <g fill="#FFF6E0" stroke={INK} strokeWidth={4}>
            <path d="M52,40 Q30,0 50,-8 Q58,20 74,30 Z" />
            <path d="M148,40 Q170,0 150,-8 Q142,20 126,30 Z" />
          </g>
        )}
        {top === "tuft" && (
          <g fill={dark}>
            <path d="M80,18 Q86,-18 100,-24 Q96,0 104,14 Q112,-14 128,-12 Q114,6 120,20 Z" />
          </g>
        )}
        {top === "ears" && (
          <g fill={color} stroke={dark} strokeWidth={5}>
            <ellipse cx={34} cy={40} rx={20} ry={30} transform="rotate(-30 34 40)" />
            <ellipse cx={166} cy={40} rx={20} ry={30} transform="rotate(30 166 40)" />
          </g>
        )}
        {top === "bobble" && (
          <g>
            <path d="M100,16 L100,-18" stroke={dark} strokeWidth={7} strokeLinecap="round" />
            <circle cx={100} cy={-24} r={14} fill="#FF5C8A" stroke={INK} strokeWidth={4} />
          </g>
        )}
        {/* arms */}
        <g stroke={dark} strokeWidth={18} strokeLinecap="round" fill="none">
          <path d="M22,128 Q0,140 -8,162" />
          <g transform={`rotate(${rightArm} 178 128)`}>
            <path d="M178,128 Q200,140 208,162" />
          </g>
        </g>
        {/* feet */}
        <ellipse cx={66} cy={208} rx={26} ry={13} fill={dark} />
        <ellipse cx={134} cy={208} rx={26} ry={13} fill={dark} />
        {/* body */}
        <path
          d="M100,12 C162,12 192,64 192,124 C192,184 160,208 100,208 C40,208 8,184 8,124 C8,64 38,12 100,12 Z"
          fill={color}
          stroke={INK}
          strokeWidth={5}
        />
        <ellipse cx={100} cy={168} rx={54} ry={32} fill={light} opacity={0.7} />
        <ellipse cx={62} cy={36} rx={22} ry={10} fill="#fff" opacity={0.35} transform="rotate(-25 62 36)" />
        {/* cheeks */}
        <circle cx={40} cy={140} r={12} fill="#FF7BA9" opacity={0.55} />
        <circle cx={160} cy={140} r={12} fill="#FF7BA9" opacity={0.55} />
        {/* eyes */}
        {eyeList.map(([cx, cy, r], i) => (
          <g key={i} transform={`translate(${cx} ${cy}) scale(1 ${Math.max(0.06, 1 - blink)})`}>
            <circle r={r} fill="#fff" stroke={INK} strokeWidth={4} />
            <circle cx={lookX * r * 0.42} cy={lookY * r * 0.42} r={r * 0.5} fill={INK} />
            <circle cx={lookX * r * 0.42 - r * 0.18} cy={lookY * r * 0.42 - r * 0.2} r={r * 0.16} fill="#fff" />
          </g>
        ))}
        {/* sunglasses */}
        {shadesY !== null && (
          <g transform={`translate(0 ${shadesY})`}>
            <path d="M28,72 L172,72" stroke={INK} strokeWidth={8} />
            <rect x={30} y={66} width={62} height={40} rx={16} fill={INK} />
            <rect x={108} y={66} width={62} height={40} rx={16} fill={INK} />
            <path d="M40,76 L58,76" stroke="#fff" strokeWidth={5} strokeLinecap="round" opacity={0.8} />
            <path d="M118,76 L136,76" stroke="#fff" strokeWidth={5} strokeLinecap="round" opacity={0.8} />
          </g>
        )}
        {/* mouth */}
        {mouthOpen < 0.05 ? (
          <path d="M72,146 Q100,176 128,146" stroke={INK} strokeWidth={6} strokeLinecap="round" fill="none" />
        ) : (
          <g>
            <ellipse cx={100} cy={152} rx={20 + 8 * mouthOpen} ry={6 + 20 * mouthOpen} fill={INK} />
            <ellipse cx={100} cy={158 + 10 * mouthOpen} rx={12} ry={4 + 6 * mouthOpen} fill="#FF6B8B" />
          </g>
        )}
      </svg>
    </div>
  );
};
