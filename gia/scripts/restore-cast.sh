#!/bin/sh
set -eu
source_library=$1
mkdir -p library/cast library/cast_sh2

move_existing_asset() {
    old=$1
    target=$2
    [ -f "$old" ] || return 0
    if [ ! -e "$target" ]; then
        mkdir -p "${target%/*}"
        mv "$old" "$target"
    elif cmp -s "$old" "$target"; then
        rm "$old"
    else
        echo "Conflicting assets in $old and $target. Preserve both and resolve the difference before building." >&2
        exit 1
    fi
}

archive_rig=../archive/gia/cast_sh2/marv_legacy.glb
move_existing_asset library/cast_sh2/marv.glb "$archive_rig"
move_existing_asset library/legacy/cast_sh2/marv_legacy.glb "$archive_rig"
move_existing_asset library/cast/renzo.npz library/cast/marv.npz
if [ ! -e library/cast/marv.npz ] && [ -f "$source_library/cast/renzo.npz" ]; then
    cp --update=none "$source_library/cast/renzo.npz" library/cast/marv.npz
fi
for asset in "$source_library"/cast/*; do
    [ -f "$asset" ] || continue
    case "${asset##*/}" in renzo.npz|marv.npz) continue ;; esac
    cp --update=none "$asset" library/cast/
done
for actor in gus destiny; do
    asset=$source_library/cast_sh2/$actor.glb
    if [ -f "$asset" ]; then cp --update=none "$asset" library/cast_sh2/; fi
done
