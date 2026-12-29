set -eu
cd "$GIA_ROOT"
umask 077
name=gia-numbers-linux-x64
for dir in .exports .build .build/desktop scripts guides realkevbase_analytics; do
    if [ -L "$dir" ]; then
        echo "Cannot publish through a linked path $dir" >&2
        exit 1
    fi
done
mkdir -p .exports .build/desktop
for file in gia .env gia.toml guides/Desktop.md scripts/calendar.js scripts/instagram.js scripts/panels.js scripts/tiktok.js; do
    if [ -L "$file" ] || [ ! -f "$file" ]; then
        echo "Cannot publish a missing or linked $file" >&2
        exit 1
    fi
done
runtime_signature() (
    cd "$1"
    test -z "$(find . -type l -print -quit)" || exit 1
    find . -type f ! -path ./.gia-runtime -print0 | LC_ALL=C sort -z | xargs -0 -r sha256sum | sha256sum
)
if [ -L .exports/desktop ] || { [ -e .exports/desktop ] && {
    [ -L .exports/desktop/.gia-runtime ] || [ ! -f .exports/desktop/.gia-runtime ] ||
    [ "$(runtime_signature .exports/desktop)" != "$(cat .exports/desktop/.gia-runtime)" ]
}; }; then
    echo "Move the changed .exports/desktop folder before publishing" >&2
    exit 1
fi
scratch=$(mktemp -d "$GIA_ROOT/.exports/.publish.XXXXXXXXXX")
kit=$scratch/$name
trap 'if [ -d "$scratch/previous" ] && [ ! -e .exports/desktop ]; then mv -T "$scratch/previous" .exports/desktop; fi; rm -r -- "$scratch"' EXIT
trap 'exit 1' HUP INT TERM
mkdir -p "$kit/scripts" "$kit/.exports" "$kit/realkevbase_analytics"
printf '*\n' >"$kit/realkevbase_analytics/.gitignore"
route=realkevbase_analytics/desktop.json
if [ -e "$route" ] || [ -L "$route" ]; then
    if [ -L "$route" ] || [ ! -f "$route" ] || [ "$(stat -c %h "$route")" != 1 ] ||
        ! tr -d '\000' < "$route" | cmp -s "$route" - ||
        ! LC_ALL=C grep -zEq '^[[:space:]]*\{[[:space:]]*"youtube_channel"[[:space:]]*:[[:space:]]*"UC[A-Za-z0-9_-]{22}"[[:space:]]*,[[:space:]]*"firefox_profile"[[:space:]]*:[[:space:]]*"[a-zA-Z0-9][a-zA-Z0-9 _.-]{0,95}"[[:space:]]*\}[[:space:]]*$' "$route"; then
        echo "Check the two private desktop settings before publishing" >&2
        exit 1
    fi
    install -m 600 "$route" "$kit/$route"
fi
install -m 700 gia "$kit/"
install -m 600 .env "$kit/"
awk '/^\[/ { on=($0=="[series]") } on && /^(name[ \t]*=|\[series\])/ { print }' gia.toml >"$kit/gia.toml"
install -m 600 scripts/calendar.js scripts/instagram.js scripts/panels.js scripts/tiktok.js "$kit/scripts/"
install -m 600 guides/Desktop.md "$kit/README.md"
intermediate="$GIA_ROOT/.build/desktop/obj/"
build="$GIA_ROOT/.build/desktop/bin/"
dotnet restore app/Gia.csproj --configfile NuGet.Config --runtime linux-x64 --disable-parallel -p:SelfContained=true -p:PlatformTarget=AnyCPU "-p:BaseIntermediateOutputPath=$intermediate" "-p:BaseOutputPath=$build"
dotnet publish app/Gia.csproj -c Release -m:1 --runtime linux-x64 --self-contained true --no-restore -p:PlatformTarget=AnyCPU "-p:BaseIntermediateOutputPath=$intermediate" "-p:BaseOutputPath=$build" -p:DebugType=None -p:DebugSymbols=false -o "$kit/.exports/desktop"
test -x "$kit/.exports/desktop/Gia"
runtime_signature "$kit/.exports/desktop" >"$kit/.exports/desktop/.gia-runtime"
tar -czf "$scratch/package" -C "$scratch" "$name"
mv -T "$scratch/package" ".exports/$name.tar.gz"
if [ -d .exports/desktop ]; then mv -T .exports/desktop "$scratch/previous"; fi
mv -T "$kit/.exports/desktop" .exports/desktop
printf 'The GIA folder can now run ./gia numbers without .NET installed.\nPrivate desktop package saved in .exports/%s.tar.gz\n' "$name"
