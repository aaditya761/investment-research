import React from "react";
import {
  AbsoluteFill,
  Easing,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { Audio } from "@remotion/media";
import { loadFont } from "@remotion/fonts";
import TL from "./timeline.json";
import { Monster, MonsterProps } from "./Monster";
import { Confetti, Scenery } from "./Scenery";

// Fredoka (SIL Open Font License), bundled locally so renders work offline.
const fontFamily = "Fredoka";
loadFont({ family: fontFamily, url: staticFile("fonts/Fredoka.ttf"), weight: "300 700" });
const INK = "#2B1B3D";
const BLOBBY = "#A78BFA";
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

const SLOTS = [
  { x: 230, feetY: 1150, size: 250, top: "antenna" },
  { x: 540, feetY: 1150, size: 250, top: "horns" },
  { x: 850, feetY: 1150, size: 250, top: "tuft" },
  { x: 350, feetY: 1560, size: 270, top: "ears" },
  { x: 730, feetY: 1560, size: 270, top: "bobble" },
] as const;

// How long each character's line lasts (frames), for mouth movement.
const TALK: Record<string, number> = { intro: 47, hi: 14, achoo: 22, cool: 21, tada: 17, me: 32 };
const voiceAt = (id: string) => TL.voice.find((v) => v.id === id)!.at;
const talking = (f: number, id: string) => {
  const at = voiceAt(id);
  return f >= at && f < at + TALK[id] ? 0.35 + 0.65 * Math.abs(Math.sin((f - at) * 0.9)) : 0;
};
const startOf = (i: number) => TL.countStart + i * TL.countStep;
const bump = (f: number, at: number, len: number, height: number) =>
  f >= at && f < at + len ? -height * Math.sin((Math.PI * (f - at)) / len) : 0;

const useMonsterState = (i: number, f: number, fps: number): MonsterProps | null => {
  const slot = SLOTS[i];
  const m = TL.monsters[i];
  const s = startOf(i);
  if (f < s) return null;
  const land = s + 12;
  const g = s + m.gagAt;
  const sp = spring({ frame: f - land, fps, config: { damping: 7, stiffness: 170 } });
  const falling = f < land;

  let dropY = falling ? interpolate(f, [s, land], [-1500, 0], { ...clamp, easing: Easing.in(Easing.quad) }) : 0;
  let rotate = 0;
  let scaleX = falling ? 0.88 : interpolate(sp, [0, 1], [1.32, 1]);
  let scaleY = falling ? 1.16 : interpolate(sp, [0, 1], [0.6, 1]) * (1 + 0.025 * Math.sin(f / 9 + i));
  let lookX = 0.35 * Math.sin(f / 37 + i * 2);
  let lookY = -0.25;
  let blink = (f + i * 23) % 97 < 5 ? 1 : 0;
  let mouthOpen = 0;
  let waveArm = 0;
  let waveAngle = 0;
  let shadesY: number | null = null;
  let extraScale = 1;

  // Others look at the monster that just arrived.
  for (let j = 0; j < SLOTS.length; j++) {
    if (j !== i && f >= startOf(j) && f < startOf(j) + 40) {
      lookX = Math.sign(SLOTS[j].x - slot.x) * 0.85;
      lookY = Math.sign(SLOTS[j].feetY - slot.feetY) * 0.6;
    }
  }

  // ---- gags
  if (m.gag === "wave" && f >= g && f < g + 44) {
    waveArm = interpolate(f, [g, g + 6, g + 38, g + 44], [0, 1, 1, 0], clamp);
    waveAngle = 25 * Math.sin((f - g) * 0.55);
  }
  if (m.gag === "sneeze") {
    rotate = interpolate(f, [g, g + 6, g + 10, g + 24], [0, 12, -20, 0], clamp);
    if (f >= g && f < g + 10) blink = 0.85;
  }
  if (i === 0) {
    // tumble from monster 2's sneeze
    const sg = startOf(1) + TL.monsters[1].gagAt;
    rotate += interpolate(f, [sg + 8, sg + 34], [0, -360], { ...clamp, easing: Easing.inOut(Easing.cubic) });
    dropY += f >= sg + 8 && f < sg + 34 ? -170 * Math.sin((Math.PI * (f - sg - 8)) / 26) : 0;
  }
  if (m.gag === "shades") {
    if (f >= g) {
      const ss = spring({ frame: f - g, fps, config: { damping: 9, stiffness: 200 } });
      shadesY = interpolate(ss, [0, 1], [-260, 0]);
    }
  }
  if (m.gag === "hiccup") {
    for (const k of [0, 16, 32]) dropY += bump(f, g + k, 10, 70);
    if ([0, 16, 32].some((k) => f >= g + k && f < g + k + 4)) blink = 0.9;
  }
  if (m.gag === "grow") {
    const gs = spring({ frame: f - g, fps, config: { damping: 6, stiffness: 140 } });
    extraScale = f < g ? 0.45 : interpolate(gs, [0, 1], [0.45, 1]);
  }

  // ---- speaking lines
  const line = { 0: "hi", 1: "achoo", 2: "cool", 4: "tada" }[i as 0 | 1 | 2 | 4];
  if (line) mouthOpen = Math.max(mouthOpen, talking(f, line));

  // ---- recap: jump when counted
  const beat = TL.recap.beats[i];
  dropY += bump(f, beat, 12, 110);
  if (f >= beat && f < beat + 12) mouthOpen = 0.7;

  // ---- twist: everyone stares at Blobby, then gasps at "six"
  if (f >= TL.twist.blobbyEnter + 6 && f < TL.ending.from) {
    lookX = Math.sign(540 - slot.x) * 0.7;
    lookY = 0.9;
  }
  if (f >= TL.twist.six && f < TL.ending.from) {
    mouthOpen = 0.9;
    rotate += 3 * Math.sin(f * 1.7);
  }

  // ---- ending: dance + wave
  if (f >= TL.ending.from) {
    const e = f - TL.ending.from;
    dropY += -Math.abs(Math.sin((Math.PI * (e + i * 3)) / 15)) * 70;
    waveArm = 1;
    waveAngle = 28 * Math.sin(e * 0.5 + i);
    mouthOpen = 0.6 + 0.3 * Math.sin(e * 0.4);
    lookX = 0;
    lookY = -0.2;
  }

  return {
    x: slot.x, feetY: slot.feetY, size: slot.size, color: m.color, eyes: m.n, top: slot.top,
    dropY, rotate, scaleX: scaleX * extraScale, scaleY: scaleY * extraScale,
    lookX, lookY, blink, mouthOpen, waveArm, waveAngle, shadesY,
  };
};

const MonsterSlot: React.FC<{ i: number }> = ({ i }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const st = useMonsterState(i, f, fps);
  return st ? <Monster {...st} /> : null;
};

const Blobby: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const { hook, twist, ending } = TL;
  const blink = f % 89 < 5 ? 1 : 0;
  if (f < twist.from) {
    if (f > hook.blobbyLeave + 20) return null;
    const sp = spring({ frame: f - hook.blobbyLand, fps, config: { damping: 7, stiffness: 170 } });
    const falling = f < hook.blobbyLand;
    const dropY = falling
      ? interpolate(f, [0, hook.blobbyLand], [-1600, 0], { ...clamp, easing: Easing.in(Easing.quad) })
      : interpolate(f, [hook.blobbyLeave, hook.blobbyLeave + 18], [0, -1900], { ...clamp, easing: Easing.in(Easing.cubic) });
    return (
      <Monster
        x={540} feetY={1560} size={440} color={BLOBBY} eyes={2} top="antenna"
        dropY={dropY}
        rotate={interpolate(f, [hook.blobbyLeave, hook.blobbyLeave + 18], [0, 160], clamp)}
        scaleX={falling ? 0.88 : interpolate(sp, [0, 1], [1.3, 1])}
        scaleY={falling ? 1.16 : interpolate(sp, [0, 1], [0.6, 1])}
        lookX={0} lookY={0.1} blink={blink}
        mouthOpen={talking(f, "intro")}
        waveArm={f > 14 && f < hook.blobbyLeave ? 1 : 0}
        waveAngle={25 * Math.sin(f * 0.5)}
      />
    );
  }
  // Twist: Blobby photobombs from the bottom of the frame.
  const rise = spring({ frame: f - twist.blobbyEnter, fps, config: { damping: 9, stiffness: 160 } });
  if (f < twist.blobbyEnter) return null;
  const ended = f >= ending.from;
  const e = f - ending.from;
  return (
    <Monster
      x={540} feetY={2080} size={460} color={BLOBBY} eyes={2} top="antenna"
      dropY={interpolate(rise, [0, 1], [560, 0]) + (ended ? -Math.abs(Math.sin((Math.PI * e) / 15)) * 50 : 0)}
      rotate={ended ? 0 : 4 * Math.sin(f * 0.3)}
      lookX={ended ? 0 : -0.2} lookY={-0.6} blink={blink}
      mouthOpen={ended ? 0.7 : Math.max(talking(f, "me"), f >= twist.six ? 0.5 : 0)}
      waveArm={1} waveAngle={28 * Math.sin(f * 0.5)}
    />
  );
};

// ------------------------------------------------------------------ text
type TopState =
  | { kind: "title"; lines: string[]; color: string; start: number }
  | { kind: "number"; n: string; word: string; color: string; start: number; shake?: boolean };

const topState = (f: number): TopState => {
  if (f < startOf(0) + 14) return { kind: "title", lines: ["Let's", "COUNT!"], color: "#FB7185", start: 4 };
  for (let i = TL.monsters.length - 1; i >= 0; i--) {
    const s = startOf(i) + 14;
    if (f >= s && f < TL.recap.from) {
      const m = TL.monsters[i];
      return { kind: "number", n: String(m.n), word: m.word, color: m.color, start: s };
    }
  }
  if (f < TL.recap.beats[0]) return { kind: "title", lines: ["Count", "again!"], color: "#38BDF8", start: TL.recap.from };
  if (f < TL.twist.six) {
    let k = 0;
    TL.recap.beats.forEach((b, i) => { if (f >= b) k = i; });
    const m = TL.monsters[k];
    return { kind: "number", n: String(m.n), word: m.word, color: m.color, start: TL.recap.beats[k] };
  }
  if (f < TL.ending.from) return { kind: "number", n: "6?!", word: "SIX!", color: BLOBBY, start: TL.twist.six, shake: true };
  if (f < TL.ending.from + 40) return { kind: "title", lines: ["YAY!"], color: "#FACC15", start: TL.ending.from };
  return { kind: "title", lines: ["Bye", "bye!"], color: "#F472B6", start: TL.ending.from + 40 };
};

const outlined = (color: string, stroke: number): React.CSSProperties => ({
  color,
  WebkitTextStroke: `${stroke}px ${INK}`,
  paintOrder: "stroke fill",
  textShadow: `0 ${stroke}px 0 rgba(43,27,61,0.35)`,
  fontFamily,
  fontWeight: 700,
  lineHeight: 0.95,
  textAlign: "center",
});

const TopText: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const st = topState(f);
  const pop = spring({ frame: f - st.start, fps, config: { damping: 8, stiffness: 180 } });
  const wobble = 5 * Math.sin(f / 10);
  const shake = st.kind === "number" && st.shake ? 10 * Math.sin(f * 1.9) : 0;
  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        right: 0,
        top: st.kind === "number" ? 150 : 230,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        scale: `${interpolate(pop, [0, 1], [0.2, 1])}`,
        rotate: `${wobble + shake}deg`,
      }}
    >
      {st.kind === "number" ? (
        <>
          <div style={{ ...outlined(st.color, 18), fontSize: 400 }}>{st.n}</div>
          <div style={{ ...outlined("#FFFFFF", 12), fontSize: 130, marginTop: 6, letterSpacing: 18 }}>{st.word}</div>
        </>
      ) : (
        st.lines.map((l) => (
          <div key={l} style={{ ...outlined(st.color, 16), fontSize: 210 }}>{l}</div>
        ))
      )}
    </div>
  );
};

const Bubble: React.FC<{ text: string; x: number; y: number; from: number; to: number; color?: string; size?: number; floatUp?: boolean }> = ({
  text, x, y, from, to, color = "#FFFFFF", size = 70, floatUp = false,
}) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (f < from || f >= to) return null;
  const pop = spring({ frame: f - from, fps, config: { damping: 8, stiffness: 220 } });
  const out = interpolate(f, [to - 5, to], [1, 0], clamp);
  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        translate: `-50% ${floatUp ? -(f - from) * 4 : 0}px`,
        scale: `${pop * out}`,
        background: color,
        border: `6px solid ${INK}`,
        borderRadius: 40,
        padding: "10px 30px",
        fontFamily,
        fontWeight: 700,
        fontSize: size,
        color: INK,
        whiteSpace: "nowrap",
        boxShadow: "0 8px 0 rgba(43,27,61,0.25)",
      }}
    >
      {text}
    </div>
  );
};

const Badges: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  return (
    <>
      {TL.recap.beats.map((b, i) => {
        if (f < b) return null;
        const s = SLOTS[i];
        const pop = spring({ frame: f - b, fps, config: { damping: 8, stiffness: 220 } });
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: s.x - 55,
              top: s.feetY - s.size * 1.1 - 118,
              width: 110,
              height: 110,
              borderRadius: "50%",
              background: TL.monsters[i].color,
              border: `7px solid ${INK}`,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              fontFamily,
              fontWeight: 700,
              fontSize: 76,
              color: "#fff",
              WebkitTextStroke: `5px ${INK}`,
              paintOrder: "stroke fill",
              scale: `${pop}`,
            }}
          >
            {i + 1}
          </div>
        );
      })}
    </>
  );
};

const SneezeSpray: React.FC = () => {
  const f = useCurrentFrame();
  const g = startOf(1) + TL.monsters[1].gagAt + 6;
  if (f < g || f > g + 18) return null;
  const p = (f - g) / 18;
  return (
    <>
      {Array.from({ length: 12 }).map((_, k) => (
        <div
          key={k}
          style={{
            position: "absolute",
            left: 470 - p * (220 + k * 18),
            top: 1050 + Math.sin(k * 1.7) * 40 * p,
            width: 22 - k,
            height: 22 - k,
            borderRadius: "50%",
            background: "#BAE6FD",
            border: `3px solid ${INK}`,
            opacity: 1 - p,
          }}
        />
      ))}
    </>
  );
};

export const CountingMonsters: React.FC = () => {
  const m = (i: number) => startOf(i) + TL.monsters[i].gagAt;
  const hic = m(3);
  return (
    <AbsoluteFill style={{ backgroundColor: "#BAE6FD", overflow: "hidden" }}>
      <Audio src={staticFile("soundtrack.wav")} />
      <Scenery />
      <TopText />
      {/* back row first so the front row overlaps it */}
      <MonsterSlot i={0} />
      <MonsterSlot i={1} />
      <MonsterSlot i={2} />
      <MonsterSlot i={3} />
      <MonsterSlot i={4} />
      <Badges />
      <SneezeSpray />
      <Blobby />
      <Bubble text="Hi!" x={230} y={755} from={voiceAt("hi")} to={voiceAt("hi") + 34} />
      <Bubble text="ACHOO!" x={500} y={740} from={voiceAt("achoo") + 4} to={voiceAt("achoo") + 40} color="#FED7AA" size={90} />
      <Bubble text="So cool!" x={850} y={755} from={voiceAt("cool")} to={voiceAt("cool") + 36} />
      <Bubble text="hic!" x={350} y={1170} from={hic} to={hic + 14} size={54} floatUp />
      <Bubble text="hic!" x={390} y={1170} from={hic + 16} to={hic + 30} size={54} floatUp />
      <Bubble text="hic!" x={330} y={1170} from={hic + 32} to={hic + 46} size={54} floatUp />
      <Bubble text="Ta-da!" x={730} y={1170} from={voiceAt("tada")} to={voiceAt("tada") + 26} color="#FEF08A" />
      <Bubble text="What about ME?!" x={540} y={1430} from={voiceAt("me")} to={TL.twist.six} color="#EDE9FE" size={76} />
      <Confetti from={TL.ending.from} />
    </AbsoluteFill>
  );
};
