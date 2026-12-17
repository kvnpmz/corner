set -eu
cd "$(dirname "$0")/.."
v=out/part12/verification
case "$1" in
baseline)
test ! -f "$v/baseline.sha256"
find . -type f ! -path './out/part12/*' ! -path './part12/*' ! -path './media/part12/*' ! -path './media/cast_part12/*' ! -path './audio/part12/*' ! -path './audio/mix_part12.py' ! -path './build_part12.sh' ! -path './REPO_MAP.txt' -print0 | sort -z | xargs -0 sha256sum >"$v/baseline.sha256"
sha256sum part12/PROMPT.md >>"$v/baseline.sha256";;
*) sha256sum -c --quiet "$v/baseline.sha256" && echo "PASS $(wc -l <"$v/baseline.sha256") protected files" | tee "$v/protected-$1.log";;
esac
