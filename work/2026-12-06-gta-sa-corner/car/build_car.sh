#!/usr/bin/env bash
# the car, from its source: cut the passenger door, then the glass and cabin.  Not run by build.sh
# (it copies the committed results); run this when either script changes, then commit car/*.glb.
set -euo pipefail
cd "$(dirname "$0")/.."
BL=${BLENDER_EXE:-/root/.raea/tools/blender/blender}
$BL -b -P car/cut_west_door.py -- car/wedge_source.glb car/
$BL -b -P car/interior.py -- car/car_body_cut.glb car/car_door_w_cut.glb car/
