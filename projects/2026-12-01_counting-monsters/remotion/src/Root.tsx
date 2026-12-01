import { Composition } from "remotion";
import { CountingMonsters } from "./CountingMonsters";
import TL from "./timeline.json";
import TL_HI from "./timeline_hi.json";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="CountingMonsters"
        component={CountingMonsters}
        durationInFrames={TL.durationInFrames}
        fps={TL.fps}
        width={1080}
        height={1920}
        defaultProps={{ lang: "en" as const }}
      />
      <Composition
        id="CountingMonstersHindi"
        component={CountingMonsters}
        durationInFrames={TL_HI.durationInFrames}
        fps={TL_HI.fps}
        width={1080}
        height={1920}
        defaultProps={{ lang: "hi" as const }}
      />
    </>
  );
};
