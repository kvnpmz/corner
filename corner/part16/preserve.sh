set -eu
cd "$(dirname "$0")/.."
v=out/part16/verification
case "$1" in
baseline)
test ! -f "$v/baseline.sha256"
find . -type f ! -path './out/part16/*' ! -path './part16/*' ! -path './media/part16/*' ! -path './media/cast_part16/*' ! -path './audio/part16/*' ! -path './audio/mix_part16.py' ! -path './build_part16.sh' ! -path './REPO_MAP.txt' -print0 | sort -z | xargs -0 sha256sum >"$v/baseline.sha256"
for p in part16/PROMPT.md part16/prompt_v2.md; do test ! -f "$p" || sha256sum "$p"; done >>"$v/baseline.sha256";;
*) sha256sum -c --quiet "$v/baseline.sha256" && echo "PASS $(wc -l <"$v/baseline.sha256") protected files" | tee "$v/protected-$1.log";;
esac
