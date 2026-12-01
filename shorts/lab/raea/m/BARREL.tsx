// does a shelf model load and sit on the floor?
import {
  AbsoluteFill, Composition, registerRoot, staticFile, useCurrentFrame,
} from "raea";
import { Camera3d } from "raea/camera";
import { AmbientLight, DirectionalLight } from "raea/light";
import { Cuboid, Mesh3d } from "raea/mesh";
import { Model } from "raea/3d";
import { StandardMaterial } from "raea/pbr";
import { Transform } from "raea/transform";
import { Grade, ToneMapping } from "raea";

function Shot() {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: "#232a33" }}>
      <Camera3d
        transform={Transform.fromXyz(1.4, 1.1, 2.4).lookingAt([0, 0.85, 0])}
        projection={{ Perspective: { fov: (32 * Math.PI) / 180 } }}
      />
      <AmbientLight brightness={90} />
      <DirectionalLight
        transform={Transform.fromXyz(2, 3, 2).lookingAt([0, 0, 0])}
        illuminance={20000}
        shadow_maps_enabled
      />
      <Mesh3d transform={Transform.fromXyz(0, -0.02, 0)}>
        <Cuboid half_size={[5, 0.02, 5]} />
        <StandardMaterial base_color="#7f858c" perceptual_roughness={0.9} />
      </Mesh3d>
      <Model src={staticFile("barrel.glb")} scale={0.8} />
      <ToneMapping mode="tony" exposure={1.0} />
      <Grade vignette={0.25} saturation={0.95} />
    </AbsoluteFill>
  );
}

registerRoot(() => (
  <Composition id="chair" component={Shot} width={720} height={1280} fps={30} durationInFrames={30} />
));
