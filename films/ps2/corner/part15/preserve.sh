set -eu
cd "$(dirname "$0")/.."
v=out/part15/verification
case "$1" in
baseline)
test ! -f "$v/baseline.sha256"
find . -type f ! -path './out/part15/*' ! -path './part15/*' ! -path './media/part15/*' ! -path './media/cast_part15/*' ! -path './audio/part15/*' ! -path './audio/mix_part15.py' ! -path './build_part15.sh' ! -path './REPO_MAP.txt' -print0 | sort -z | xargs -0 sha256sum >"$v/baseline.sha256"
for p in part15/PROMPT.md part15/prompt_v2.md; do test ! -f "$p" || sha256sum "$p"; done >>"$v/baseline.sha256";;
*) sha256sum -c --quiet "$v/baseline.sha256" && echo "PASS $(wc -l <"$v/baseline.sha256") protected files" | tee "$v/protected-$1.log";;
esac
