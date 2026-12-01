import { Composition } from "remotion";
import { CountingMonsters } from "./CountingMonsters";
import TL from "./timeline.json";

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="CountingMonsters"
      component={CountingMonsters}
      durationInFrames={TL.durationInFrames}
      fps={TL.fps}
      width={1080}
      height={1920}
    />
  );
};
