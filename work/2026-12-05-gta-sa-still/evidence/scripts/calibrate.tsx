// calibration only (not a deliverable): one-sided planes of known normal in the final lighting
// setup, so albedos are solved from measured response.
import { AbsoluteFill, Composition, registerRoot } from "raea";
import { Plane3d } from "raea/3d";
import { StandardMaterial } from "raea/pbr";
import { Cuboid, Mesh3d } from "raea/mesh";
import { AmbientLight, DirectionalLight } from "raea/light";
import { Transform } from "raea/transform";
import { Camera3d } from "raea/camera";
import { Shadows, ToneMapping } from "raea/3d";

const GREY = "#808080";

function P({ at, normal, name }: { at: [number, number, number]; normal: [number, number, number]; name: string }) {
  return (
    <Mesh3d name={name} transform={Transform.fromXyz(...at)}>
      <Plane3d normal={normal} half_size={[0.5, 0.5]} />
      <StandardMaterial base_color={GREY} perceptual_roughness={1} metallic={0} reflectance={0} />
    </Mesh3d>
  );
}

function Calib() {
  return (
    <AbsoluteFill style={{ background: "#5C8FC4" }}>
      <Camera3d transform={Transform.fromXyz(0, 1.6, 7).lookingAt([0, 1.0, 0])} projection={{ Perspective: { fov: (50 * Math.PI) / 180 } }} />
      <ToneMapping mode="none" />
      <AmbientLight brightness={2000} />
      <DirectionalLight transform={Transform.fromXyz(-4.31, 4.52, 5.13).lookingAt([0, 0, 0])} illuminance={9600} shadow_maps_enabled />
      <Shadows distance={40} firstCascade={6} mapSize={4096} filter="hardware" />

      <P at={[-2.6, 1.0, 0]} normal={[0, 1, 0]} name="n_up" />
      <P at={[-1.3, 1.0, 0]} normal={[-1, 0, 0]} name="n_negx_lit" />
      <P at={[0, 1.0, 0]} normal={[0, 0, 1]} name="n_posz_lit" />
      <P at={[1.3, 1.0, 0]} normal={[1, 0, 0]} name="n_posx_shade" />
      <P at={[2.6, 1.0, 0]} normal={[0, 0, -1]} name="n_negz_shade" />

      <Mesh3d name="caster" transform={Transform.fromXyz(-1.0, 2.7, 0)}>
        <Cuboid half_size={[0.4, 0.4, 0.4]} />
        <StandardMaterial base_color="#808080" perceptual_roughness={1} reflectance={0} />
      </Mesh3d>
      <Mesh3d name="bed" transform={Transform.fromXyz(-1.8, 0.02, -0.2)}>
        <Cuboid half_size={[1.6, 0.02, 1.6]} />
        <StandardMaterial base_color={GREY} perceptual_roughness={1} reflectance={0} />
      </Mesh3d>
    </AbsoluteFill>
  );
}

registerRoot(() => <Composition id="calib" component={Calib} width={800} height={600} fps={30} durationInFrames={1} />);
