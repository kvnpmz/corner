// Measurement only: the character alone, flat white on black, through the frame's own camera.
// The mask's bounding box is what CAM.md measures the framing against.
import { AbsoluteFill, Composition, registerRoot } from "raea";
import { Entity } from "raea/3d";
import { StandardMaterial } from "raea/pbr";
import { Mesh3d } from "raea/mesh";
import { Quat, Transform } from "raea/transform";
import { Camera3d } from "raea/camera";
import { ToneMapping } from "raea/3d";
import { CHAR_PARTS } from "./character";
import { CAM, CHARACTER, cameraTarget } from "./scene";

function Mask() {
  const [cx, , cz] = CHARACTER.pos;
  return (
    <AbsoluteFill style={{ background: "#000000" }}>
      <Camera3d transform={Transform.fromXyz(...CAM.pos).lookingAt(cameraTarget())} projection={{ Perspective: { fov: (CAM.fovDeg * Math.PI) / 180 } }} />
      <ToneMapping mode="none" />
      <Entity transform={Transform.fromXyz(cx, 0, cz).withRotation(Quat.fromEuler("XYZ", 0, (CHARACTER.bodyYawDeg * Math.PI) / 180, 0))}>
        {CHAR_PARTS.map((p) => (
          <Mesh3d key={p.name} name={`m-${p.name}`} transform={Transform.fromXyz(0, 0, 0)} shape={p.solid} allowOverlap>
            <StandardMaterial base_color="#FFFFFF" unlit />
          </Mesh3d>
        ))}
      </Entity>
    </AbsoluteFill>
  );
}

registerRoot(() => <Composition id="mask" component={Mask} width={800} height={600} fps={30} durationInFrames={1} />);
