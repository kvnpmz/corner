import { Composition, registerRoot } from "raea";
import { Studio } from "./studio";
registerRoot(() => (
  <Composition id="pose" component={() => <Studio glb="hero_stand_booth.glb" az={180} seat={false} />}
    width={720} height={1280} fps={30} durationInFrames={1} />
));
