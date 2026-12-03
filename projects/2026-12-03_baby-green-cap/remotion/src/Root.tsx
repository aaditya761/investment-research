import { Composition } from "remotion";
import { BabyEdit, BabyWide } from "./BabyEdit";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition id="BabyReels" component={BabyEdit} durationInFrames={350} fps={30} width={1080} height={1920} defaultProps={{ platform: "reels" as const }} />
      <Composition id="BabyShorts" component={BabyEdit} durationInFrames={350} fps={30} width={1080} height={1920} defaultProps={{ platform: "shorts" as const }} />
      <Composition id="BabyYouTube" component={BabyWide} durationInFrames={350} fps={30} width={1920} height={1080} />
    </>
  );
};
