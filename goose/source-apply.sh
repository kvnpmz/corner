#!/usr/bin/env bash
# Bake the goose theme into a source checkout, so `pnpm make` ships it already
# themed: UbuntuSans Nerd Font (as GooseUI / GooseMono), 22px root,
# #231F1D / #FF9100, compact sidebar nav rows.
#
#   source-apply.sh [path/to/goose-repo]
#
# Fonts are copied from the system install, so no payload ships with this repo.
# Idempotent: the marked block is rewritten in place.
set -euo pipefail

KIT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="${1:-$PWD}"
DESKTOP="$REPO/ui/desktop"
CSS="$DESKTOP/src/styles/main.css"
TOKENS="$DESKTOP/src/theme/theme-tokens.ts"
FONTS="$DESKTOP/src/styles/fonts"

[ -f "$CSS" ] || { echo "not a goose checkout: $REPO (missing $CSS)" >&2; exit 1; }
[ -f "$TOKENS" ] || { echo "missing $TOKENS" >&2; exit 1; }

mkdir -p "$FONTS"

copy_font() {
  local name="$1" out="$2"
  for dir in /usr/share/fonts/nerd-fonts /usr/share/fonts /usr/local/share/fonts \
             "$HOME/.local/share/fonts" "$HOME/.fonts"; do
    [ -d "$dir" ] || continue
    local hit
    hit="$(find "$dir" -name "$name" -print -quit 2>/dev/null || true)"
    if [ -n "$hit" ]; then
      cp -f "$hit" "$FONTS/$out"
      echo "font: $out <- $hit"
      return 0
    fi
  done
  echo "missing font: $name (looked in /usr/share/fonts/nerd-fonts and friends)" >&2
  return 1
}

copy_font UbuntuSansNerdFont-Regular.ttf     UbuntuSansNF-Regular.ttf
copy_font UbuntuSansNerdFont-Bold.ttf        UbuntuSansNF-Bold.ttf
copy_font UbuntuSansMonoNerdFont-Regular.ttf UbuntuSansMonoNF-Regular.ttf
copy_font UbuntuSansMonoNerdFont-Bold.ttf    UbuntuSansMonoNF-Bold.ttf

python3 - "$CSS" "$TOKENS" <<'PY'
import re, sys

css_path, tokens_path = sys.argv[1:3]
START = '/* --- goose theme kit --- */'
END = '/* --- end goose theme kit --- */'

block = f"""{START}
@font-face{{font-family:GooseUI;font-weight:400;src:url('./fonts/UbuntuSansNF-Regular.ttf') format('truetype')}}
@font-face{{font-family:GooseUI;font-weight:700;src:url('./fonts/UbuntuSansNF-Bold.ttf') format('truetype')}}
@font-face{{font-family:GooseMono;font-weight:400;src:url('./fonts/UbuntuSansMonoNF-Regular.ttf') format('truetype')}}
@font-face{{font-family:GooseMono;font-weight:700;src:url('./fonts/UbuntuSansMonoNF-Bold.ttf') format('truetype')}}
html,:host{{font-size:22px}}
html,body{{font-family:GooseUI,sans-serif!important}}
code,pre,kbd,samp,.font-mono{{font-family:GooseMono,monospace!important}}
button.no-drag.rounded-full{{font-size:13px;line-height:1.2;gap:8px;padding:7px 13px}}
button.no-drag.rounded-full>svg{{width:15px;height:15px;flex-shrink:0}}
html, :root {{
  --color-background-primary: #231F1D !important;
  --color-text-primary: #FF9100 !important;
}}
{END}
"""

css = open(css_path).read()
css = re.sub(re.escape(START) + r'.*?' + re.escape(END) + r'\n?', '', css, flags=re.S)
css = re.sub(r"@font-face\s*\{\s*font-family:\s*'Cash Sans';.*?\}\s*\n", '', css, flags=re.S)
css = css.rstrip() + '\n\n' + block
open(css_path, 'w').write(css)

ts = open(tokens_path).read()
old = """  '--font-sans': "'Cash Sans', sans-serif",
  '--font-mono': 'monospace',"""
new = """  '--font-sans': "'UbuntuSans Nerd Font', sans-serif",
  '--font-mono': "'UbuntuSansMono Nerd Font', monospace","""
if old in ts:
    ts = ts.replace(old, new, 1)
else:
    ts = re.sub(r"--font-sans':\s*\"'Cash Sans', sans-serif\"",
                "--font-sans': \"'UbuntuSans Nerd Font', sans-serif\"", ts, count=1)
open(tokens_path, 'w').write(ts)
print('patched', css_path)
print('patched', tokens_path)
PY

echo "theme baked into $DESKTOP"
echo "next: cd $DESKTOP && pnpm install && pnpm run make --targets=@electron-forge/maker-zip"
