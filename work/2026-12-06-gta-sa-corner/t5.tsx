import { AbsoluteFill, Composition, registerRoot, staticFile } from "raea";
import { Model, ToneMapping, Shadows } from "raea/3d";
import { AmbientLight, DirectionalLight } from "raea/light";
import { Transform } from "raea/transform";
import { Camera3d } from "raea/camera";
import { Surface } from "./src/textures";

const CAM: [number, number, number] = [-3.25, 1.6, -70.6];
const LOOK: [number, number, number] = [-3.05, 1.16, -88.0];

function A() {
  return (
    <AbsoluteFill style={{ background: "#6FA8D0" }}>
      <Camera3d transform={Transform.fromXyz(...CAM).lookingAt(LOOK)}
        projection={{ Perspective: { fov: 2 * Math.atan(12 / 24) } }} />
      <ToneMapping mode="none" />
      <AmbientLight color="#8A7A6A" brightness={479} />
      <DirectionalLight color="#FFC07A" transform={Transform.fromXyz(12, 24, -60).lookingAt([-3, 1.2, -76])}
        illuminance={7300} shadow_maps_enabled />
      <Shadows distance={70} firstCascade={6} mapSize={4096} filter="hardware" />
      <Model src={staticFile("set.glb")}>
        <Surface name="stucco_lit" material="stucco_lit" />
        <Surface name="stucco_warm" material="stucco_warm" />
        <Surface name="stucco_green" material="stucco_green" />
        <Surface name="stucco_pink" material="stucco_pink" />
        <Surface name="brick" material="brick" />
        <Surface name="asphalt" material="asphalt" />
        <Surface name="pavement" material="pavement" />
        <Surface name="kerb" material="kerb" />
        <Surface name="clapboard" material="clapboard" />
        <Surface name="corrugated" material="corrugated" />
        <Surface name="dirt" material="dirt" />
        <Surface name="roadline" material="roadline" />
        <Surface name="window_upper" material="window_upper" />
        <Surface name="window_shop" material="window_shop" />
        <Surface name="door" material="door" />
        <Surface name="signband" material="signband" />
        <Surface name="awning" material="awning" />
        <Surface name="metal" material="metal" />
        <Surface name="bark" material="bark" />
        
        <Surface name="shrub" material="shrub" />
        <Surface name="grass" material="grass" />
      </Model>
    </AbsoluteFill>
  );
}

registerRoot(() => <Composition id="a" component={A} width={540} height={960} fps={30} durationInFrames={1} />);
