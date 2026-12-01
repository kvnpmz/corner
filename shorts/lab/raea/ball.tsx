// raea smoke test: a lit sphere on a floor, slow push-in, 2 s.
import {
  AbsoluteFill, Composition, Easing, interpolate, registerRoot,
  useCurrentFrame, useVideoConfig,
} from "raea";
import { Camera3d } from "raea/camera";
import { AmbientLight, DirectionalLight } from "raea/light";
import { Cuboid, Mesh3d, Sphere } from "raea/mesh";
import { StandardMaterial } from "raea/pbr";
import { Transform } from "raea/transform";

function Shot() {
  const f = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const t = f / fps;
  const z = interpolate(f, [0, durationInFrames - 1], [1.1, 0.85], {
    easing: Easing.out(Easing.cubic),
    extrapolateLeft: "clamp", extrapolateRight: "clamp",
  });
  return (
    <AbsoluteFill style={{ background: "#20262e" }}>
      <Camera3d
        transform={Transform.fromXyz(0.18 * Math.sin(t), 0.12, z).lookingAt([0, 0.075, 0])}
        projection={{ Perspective: { fov: (34 * Math.PI) / 180 } }}
      />
      <AmbientLight brightness={90} />
      <DirectionalLight
        transform={Transform.fromXyz(0.9, 1.4, 0.8).lookingAt([0, 0, 0])}
        illuminance={26000}
        shadow_maps_enabled
      />
      <Mesh3d transform={Transform.fromXyz(0, 0.075, 0)}>
        <Sphere radius={0.075} />
        <StandardMaterial base_color="#f6f3ec" perceptual_roughness={0.32} />
      </Mesh3d>
      <Mesh3d transform={Transform.fromXyz(0, -0.01, 0)}>
        <Cuboid half_size={[3, 0.01, 3]} />
        <StandardMaterial base_color="#9aa1a9" perceptual_roughness={0.85} />
      </Mesh3d>
      <div style={{
        position: "absolute", left: 40, bottom: 90, fontFamily: "Inter",
        fontWeight: 700, fontSize: 42, color: "#f2f6ff",
      }}>
        raea test
      </div>
    </AbsoluteFill>
  );
}

registerRoot(() => (
  <Composition id="ball" component={Shot} width={540} height={960} fps={30} durationInFrames={60} />
));
