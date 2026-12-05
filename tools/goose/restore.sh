#!/bin/sh
D=$(dirname "$0")
G="$HOME/.config/goose"
mkdir -p "$G/recipes"

if [ -f "$G/config.yaml" ]; then
  cp -f "$G/config.yaml" "$G/config.yaml.bak-$(date +%Y%m%d-%H%M%S)-$$" 2>/dev/null
fi
cp -f "$D/config.yaml" "$G/config.yaml" 2>/dev/null
cp -f "$D/permission.yaml" "$G/permission.yaml" 2>/dev/null

for f in "$D"/recipes/*; do
  case "$(basename "$f")" in
    shorts.yaml|shorts-b.yaml) continue ;;
  esac
  cp -af "$f" "$G/recipes/" 2>/dev/null
done

rm -f "$G/recipes/shorts.yaml" "$G/recipes/shorts-b.yaml" "$G/recipes/keep-warm.yaml" "$G/recipes/room-build.yaml"

bad=""
for f in config.yaml permission.yaml; do
  [ -f "$G/$f" ] || bad="$bad $f"
done
if [ -n "$bad" ]; then
  echo "STEP fail restore missing:$bad"
  exit 1
fi
echo "restored: $(ls "$G/recipes" | tr '\n' ' ')"
echo "retired router recipes archived at: /workspace/archive/goose-recipes"
