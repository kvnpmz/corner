#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
BL=${BLENDER_EXE:-/workspace/tools/blender/current/blender}
$BL -b -P car/cut_west_door.py -- car/wedge_source.glb car/
$BL -b -P car/interior.py -- car/car_body_cut.glb car/car_door_w_cut.glb car/
