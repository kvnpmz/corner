#!/bin/sh
# Deploy goose-thinking-proxy into the CONTAINER LAYER (not /workspace).
#
# Why: /workspace is a host bind mount and is NOT captured by `docker commit`.
# Everything here must land under /root, /etc or /usr/local so a committed
# image carries it.
#
# Idempotent. Run after editing the repo, or after any rebuild.
set -eu

HERE=$(cd "$(dirname "$0")" && pwd)
DEST="$HOME/.config/goose/thinking-proxy"
PROVIDERS="$HOME/.config/goose/custom_providers"
STAMP=$(date +%Y%m%d-%H%M%S)

[ "$(id -u)" = "0" ] || { echo "run as root" >&2; exit 1; }
[ -f "$HERE/proxy.py" ] || { echo "proxy.py missing next to this script" >&2; exit 1; }

echo "==> deploying code to $DEST"
mkdir -p "$DEST" "$PROVIDERS"
cp "$HERE/proxy.py" "$HERE/session_effort.py" "$HERE/config.json" "$HERE/ensure.sh" "$DEST/"
chmod +x "$DEST/ensure.sh"
[ -f "$DEST/config.json" ] || cp "$HERE/config.json" "$DEST/config.json"

echo "==> installing goose-effort"
rm -f /usr/local/bin/goose-effort
install -m 755 "$HERE/goose-effort" /usr/local/bin/goose-effort

PORT=$(python3 -c "import json;print(json.load(open('$DEST/config.json'))['port'])")

echo "==> pointing providers at 127.0.0.1:$PORT"
python3 - "$PROVIDERS" "$STAMP" "$PORT" <<'PY'
import json, os, shutil, sys

providers_dir, stamp, port = sys.argv[1], sys.argv[2], sys.argv[3]

cc_path = os.path.join(providers_dir, "custom_commandcode.json")
if os.path.exists(cc_path):
    doc = json.load(open(cc_path))
    shutil.copy(cc_path, cc_path + ".bak-proxy-" + stamp)
    doc["base_url"] = "http://127.0.0.1:%s/cc/provider/v1" % port
    for m in doc.get("models", []):
        if m["name"].startswith("deepseek/"):
            m["reasoning"] = True
            m.pop("request_params", None)
            m["reasoning_options"] = [
                {"type": "toggle"},
                {"type": "effort", "values": ["low", "medium", "high", "max"]},
            ]
    json.dump(doc, open(cc_path, "w"), indent=2)
    print("   commandcode ->", doc["base_url"])
else:
    print("   commandcode: skipped (not found)")

oc_path = os.path.join(providers_dir, "opencode_go_cfg.json")
oc_src = {
    "name": "opencode_go_cfg",
    "engine": "openai",
    "display_name": "OpenCode Go (effort in UI)",
    "description": "OpenCode Go with the thinking-effort dropdown wired up",
    "api_key_env": "OPENCODE_API_KEY",
    "base_url": "http://127.0.0.1:%s/oc/zen/go/v1" % port,
    "session_id_header_override": "x-opencode-session",
    "supports_streaming": True,
    "requires_auth": True,
    "preserves_thinking": True,
    "models": [
        {"name": "deepseek-v4.1-flash", "context_limit": 1000000, "reasoning": True,
         "reasoning_options": [
             {"type": "toggle"},
             {"type": "effort", "values": ["low", "medium", "high", "max"]},
         ]},
        {"name": "hy4-flash", "context_limit": 1000000, "reasoning": True,
         "reasoning_options": [
             {"type": "toggle"},
             {"type": "effort", "values": ["low", "medium", "high", "max"]},
         ]},
    ],
}
if os.path.exists(oc_path):
    shutil.copy(oc_path, oc_path + ".bak-proxy-" + stamp)
json.dump(oc_src, open(oc_path, "w"), indent=2)
print("   opencode   ->", oc_src["base_url"])
PY

echo "==> installing runit service"
mkdir -p /etc/sv/goose-thinking-proxy
install -m 755 "$HERE/runit-run.sh" /etc/sv/goose-thinking-proxy/run
mkdir -p /etc/service
ln -sfn /etc/sv/goose-thinking-proxy /etc/service/goose-thinking-proxy

echo "==> hooking rc.local (survives same-container restart)"
cat > /etc/rc.local <<EOF
#!/bin/sh
# Run by runit in stage 2 (see /etc/runit/2).
# Keeps the thinking-effort proxy alive across container restarts.
# Lives on the container layer, NOT /workspace, so an image commit captures it.

[ -x $DEST/ensure.sh ] && $DEST/ensure.sh
EOF
chmod +x /etc/rc.local
echo "   written ($DEST/ensure.sh)"

echo "==> starting"
"$DEST/ensure.sh" || true
if command -v sv >/dev/null 2>&1; then
    SVDIR=/etc/service sv status goose-thinking-proxy 2>/dev/null || true
fi

code=$(curl -s -m 5 -o /dev/null -w '%{http_code}' "http://127.0.0.1:$PORT/health" || echo 000)
echo "==> health: http $code"
[ "$code" = "200" ] || { echo "proxy did not come up" >&2; exit 1; }

echo
echo "Deployed to the container layer. Restart the Goose app, then use the dropdown."
