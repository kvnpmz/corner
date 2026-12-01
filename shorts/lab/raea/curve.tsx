// 3-second raea shot for the curveball idea: floor, ball, a mark on the floor,
// a caption. This is the shape a raea composition takes inside /shs.
import {
  AbsoluteFill, Composition, Easing, interpolate, registerRoot,
  useCurrentFrame, useVideoConfig,
} from "raea";
import { Camera3d } from "raea/camera";
import { AmbientLight, DirectionalLight } from "raea/light";
import { Cuboid, Cylinder, Mesh3d, Sphere } from "raea/mesh";
import { StandardMaterial } from "raea/pbr";
import { Transform } from "raea/transform";

function Shot() {
  const f = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const t = f / fps;
  const z = interpolate(f, [0, durationInFrames - 1], [2.4, 1.9], {
    easing: Easing.out(Easing.cubic),
    extrapolateLeft: "clamp", extrapolateRight: "clamp",
  });
  const drop = interpolate(t, [0, 2.6], [0.42, 0.09], {
    easing: Easing.in(Easing.quad),
    extrapolateLeft: "clamp", extrapolateRight: "clamp",
  });
  return (
    <AbsoluteFill style={{ background: "#1e242c" }}>
      <Camera3d
        transform={Transform.fromXyz(0.6, 0.22, z).lookingAt([0.05, 0.16, 0])}
        projection={{ Perspective: { fov: (30 * Math.PI) / 180 } }}
      />
      <AmbientLight brightness={70} />
      <DirectionalLight
        transform={Transform.fromXyz(1.6, 2.2, 1.2).lookingAt([0, 0, 0])}
        illuminance={22000}
        shadow_maps_enabled
      />
      {/* floor */}
      <Mesh3d transform={Transform.fromXyz(0, -0.02, 0)}>
        <Cuboid half_size={[6, 0.02, 6]} />
        <StandardMaterial base_color="#8d9198" perceptual_roughness={0.92} />
      </Mesh3d>
      {/* the mark the ball is heading for */}
      <Mesh3d transform={Transform.fromXyz(0, 0.001, 0)}>
        <Cylinder radius={0.34} half_height={0.0015} />
        <StandardMaterial base_color="#b03a2e" perceptual_roughness={0.7} />
      </Mesh3d>
      {/* the ball */}
      <Mesh3d transform={Transform.fromXyz(0, drop, 0)}>
        <Sphere radius={0.075} />
        <StandardMaterial base_color="#f6f3ec" perceptual_roughness={0.3} />
      </Mesh3d>
      <div style={{
        position: "absolute", left: 54, bottom: 190, width: 980,
        fontFamily: "Inter", fontWeight: 700, fontSize: 54, lineHeight: 1.18,
        color: "#f2f6ff",
      }}>
        The ball drops because it spins.
      </div>
      <div style={{
        position: "absolute", left: 54, top: 60, fontFamily: "Inter",
        fontWeight: 600, fontSize: 26, letterSpacing: 4, color: "#8b99b4",
      }}>
        SHORT #03
      </div>
    </AbsoluteFill>
  );
}

registerRoot(() => (
  <Composition id="curve" component={Shot} width={1080} height={1920} fps={30} durationInFrames={90} />
));
