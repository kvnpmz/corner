#!/bin/sh
D=$(dirname "$0")
G="$HOME/.config/goose"
mkdir -p "$G/recipes"

if [ -f "$G/config.yaml" ]; then
  cp -f "$G/config.yaml" "$G/config.yaml.bak-$(date +%Y%m%d-%H%M%S)-$$" 2>/dev/null
fi
cp -f "$D/config.yaml" "$G/config.yaml" 2>/dev/null
sed -i -e "s#recipe_path: \$HOME/#recipe_path: $HOME/#" \
       -e "s#recipe_path: ~/#recipe_path: $HOME/#" "$G/config.yaml" 2>/dev/null || true
cp -f "$D/permission.yaml" "$G/permission.yaml" 2>/dev/null

rm -f "$G/recipes/shorts.yaml" "$G/recipes/shorts-b.yaml" \
      "$G/recipes/keep-warm.yaml" "$G/recipes/room-build.yaml"

bad=""
for f in config.yaml permission.yaml; do
  [ -f "$G/$f" ] || bad="$bad $f"
done
if [ -n "$bad" ]; then
  echo "STEP fail restore missing:$bad"
  exit 1
fi

for c in agt rev; do
  p=$(awk -v c="$c" '$1=="-" && $2=="command:" && $3==c {f=1} f&&/recipe_path:/ {print $2; exit}' "$G/config.yaml")
  if [ "${p%%/*}" = "~" ]; then p="$HOME/${p#*/}"; fi
  [ -n "$p" ] && [ -f "$p" ] || echo "warn: /$c recipe missing: $p"
done

echo "restored: $(ls "$G/recipes" | tr '\n' ' ')"
echo "recipes live in $G/recipes; tools in $D"
