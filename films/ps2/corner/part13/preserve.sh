set -eu
cd "$(dirname "$0")/.."
v=out/part13/verification
case "$1" in
baseline)
test ! -f "$v/baseline.sha256"
find . -type f ! -path './out/part13/*' ! -path './part13/*' ! -path './media/part13/*' ! -path './media/cast_part13/*' ! -path './audio/part13/*' ! -path './audio/mix_part13.py' ! -path './build_part13.sh' ! -path './REPO_MAP.txt' -print0 | sort -z | xargs -0 sha256sum >"$v/baseline.sha256"
sha256sum part13/PROMPT.md >>"$v/baseline.sha256";;
*) sha256sum -c --quiet "$v/baseline.sha256" && echo "PASS $(wc -l <"$v/baseline.sha256") protected files" | tee "$v/protected-$1.log";;
esac
