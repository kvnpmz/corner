set -eu
cd "$(dirname "$0")/.."
v=out/part14/verification
case "$1" in
baseline)
test ! -f "$v/baseline.sha256"
find . -type f ! -path './out/part14/*' ! -path './part14/*' ! -path './media/part14/*' ! -path './media/cast_part14/*' ! -path './audio/part14/*' ! -path './audio/mix_part14.py' ! -path './build_part14.sh' ! -path './REPO_MAP.txt' -print0 | sort -z | xargs -0 sha256sum >"$v/baseline.sha256"
sha256sum part14/PROMPT.md part14/prompt_v2.md >>"$v/baseline.sha256";;
*) sha256sum -c --quiet "$v/baseline.sha256" && echo "PASS $(wc -l <"$v/baseline.sha256") protected files" | tee "$v/protected-$1.log";;
esac
