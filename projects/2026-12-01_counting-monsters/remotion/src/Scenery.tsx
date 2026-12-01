import React from "react";
import { AbsoluteFill, random, useCurrentFrame } from "remotion";

const INK = "#2B1B3D";

export const Scenery: React.FC = () => {
  const frame = useCurrentFrame();
  const sunBlink = frame % 110 > 104 ? 0.1 : 1;
  return (
    <AbsoluteFill style={{ background: "linear-gradient(#7DD3FC 0%, #BAE6FD 45%, #FEF9C3 75%)" }}>
      {/* smiling sun */}
      <div style={{ position: "absolute", left: 800, top: 70, width: 220, height: 220 }}>
        <svg viewBox="-110 -110 220 220" width={220} height={220} style={{ overflow: "visible" }}>
          <g transform={`rotate(${frame * 0.6})`}>
            {Array.from({ length: 12 }).map((_, i) => (
              <path key={i} d="M0,-100 L10,-78 L-10,-78 Z" fill="#FBBF24" transform={`rotate(${i * 30})`} />
            ))}
          </g>
          <circle r={70} fill="#FDE047" stroke="#F59E0B" strokeWidth={5} />
          <g transform={`scale(1 ${sunBlink})`}>
            <circle cx={-22} cy={-12} r={7} fill={INK} />
            <circle cx={22} cy={-12} r={7} fill={INK} />
          </g>
          <path d="M-26,16 Q0,40 26,16" stroke={INK} strokeWidth={6} fill="none" strokeLinecap="round" />
          <circle cx={-40} cy={12} r={9} fill="#FB923C" opacity={0.5} />
          <circle cx={40} cy={12} r={9} fill="#FB923C" opacity={0.5} />
        </svg>
      </div>
      {/* clouds */}
      {[
        { y: 120, s: 1, speed: 0.6, off: 0 },
        { y: 330, s: 0.7, speed: 0.9, off: 600 },
        { y: 560, s: 0.85, speed: 0.45, off: 300 },
      ].map((c, i) => {
        const x = ((c.off + frame * c.speed) % 1500) - 300;
        return (
          <div key={i} style={{ position: "absolute", left: x, top: c.y, scale: `${c.s}` }}>
            <svg width={260} height={120} viewBox="0 0 260 120">
              <g fill="#fff">
                <circle cx={70} cy={70} r={45} />
                <circle cx={130} cy={50} r={55} />
                <circle cx={190} cy={72} r={42} />
                <rect x={70} y={70} width={120} height={45} rx={22} />
              </g>
            </svg>
          </div>
        );
      })}
      {/* hills */}
      <svg
        viewBox="0 0 1080 1920"
        width={1080}
        height={1920}
        style={{ position: "absolute", inset: 0 }}
      >
        <path d="M0,1010 Q270,880 560,990 T1080,960 L1080,1920 L0,1920 Z" fill="#86EFAC" />
        <path d="M0,1250 Q300,1120 640,1240 T1080,1200 L1080,1920 L0,1920 Z" fill="#4ADE80" opacity={0.85} />
        {Array.from({ length: 14 }).map((_, i) => {
          const fx = 40 + random(`fx${i}`) * 1000;
          const fy = 1100 + random(`fy${i}`) * 760;
          const col = ["#F472B6", "#FDE047", "#FFFFFF", "#C084FC"][i % 4];
          const sway = Math.sin(frame / 12 + i) * 6;
          return (
            <g key={i} transform={`translate(${fx} ${fy}) rotate(${sway})`}>
              <path d="M0,0 L0,28" stroke="#15803D" strokeWidth={5} />
              {[0, 72, 144, 216, 288].map((a) => (
                <circle key={a} cx={0} cy={-9} r={8} fill={col} transform={`rotate(${a})`} />
              ))}
              <circle r={6} fill="#F59E0B" />
            </g>
          );
        })}
      </svg>
    </AbsoluteFill>
  );
};

export const Confetti: React.FC<{ from: number }> = ({ from }) => {
  const frame = useCurrentFrame();
  const f = frame - from;
  if (f < 0) return null;
  const colors = ["#F472B6", "#FACC15", "#38BDF8", "#4ADE80", "#FB923C", "#A78BFA"];
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      {Array.from({ length: 90 }).map((_, i) => {
        const x0 = random(`cx${i}`) * 1080;
        const vy = 9 + random(`cv${i}`) * 9;
        const delay = random(`cd${i}`) * 14;
        const t = Math.max(0, f - delay);
        const y = -60 + t * vy;
        const x = x0 + Math.sin(t / 8 + i) * 40;
        const rot = t * (6 + random(`cr${i}`) * 10);
        const w = 18 + random(`cw${i}`) * 14;
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: x,
              top: y,
              width: w,
              height: w * 0.5,
              background: colors[i % colors.length],
              borderRadius: i % 3 === 0 ? "50%" : 4,
              rotate: `${rot}deg`,
            }}
          />
        );
      })}
    </AbsoluteFill>
  );
};
