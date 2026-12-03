import { Composition } from "remotion";
import { BabyEdit } from "./BabyEdit";

export const RemotionRoot: React.FC = () => {
  return (
    <Composition id="BabyEdit" component={BabyEdit} durationInFrames={350} fps={30} width={1080} height={1920} />
  );
};
