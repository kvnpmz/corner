# goose-update

One file. Fetches the newest goose desktop Linux release, applies the theme, installs it.

```bash
goose-update                  # newest release that ships a Linux .deb
goose-update 1.63.0           # pin a version
goose-update --from-deb X     # local .deb, no network
goose-update --theme-only     # re-theme the current install
```

Env: `GOOSE_APP_DIR` (default `~/.local/opt/goose/Goose-linux-x64`), `GOOSE_KEEP` (default 1).

Requires `python3`, `curl`, `ar`, `tar` — no root, no dpkg, no build toolchain.

## Source builds

For a checkout rather than a `.deb`, bake the same theme in before `pnpm make`:

```bash
git clone --depth 1 --branch v1.63.0 https://github.com/aaif-goose/goose
./source-apply.sh goose
cd goose/ui/desktop && pnpm install
pnpm run make --targets=@electron-forge/maker-zip
```

`source-apply.sh` copies the four Nerd Font cuts from the system install into
`ui/desktop/src/styles/fonts/`, drops the remote Cash Sans faces, appends the
marked block (22px root, GooseUI/GooseMono, `#231F1D`/`#FF9100`, compact nav) to
`src/styles/main.css`, and rewrites `--font-sans`/`--font-mono` in
`src/theme/theme-tokens.ts`. Idempotent; nothing else in the tree is touched.

## Theme it applies

- `html{font-size:22px}` — rem-based Tailwind utilities scale up
- `GooseUI` / `GooseMono` from the **system-installed** Ubuntu Sans Nerd Font,
  discovered at run time (globs `/usr/share/fonts`, `~/.local/share/fonts`, `~/.fonts`)
  and emitted as `local(...)` + `url(file://...)` per weight
- `--color-background-primary: #231F1D`, `--color-text-primary: #FF9100`
  (`!important` — the app sets these as inline styles on `<html>`)
- sidebar nav rows pinned to fixed px so they ignore the 22px root:
  `font-size:13px`, `gap:8px`, `padding:7px 13px`, 15px icons

CSS is appended to the renderer stylesheet inside `app.asar` (marker:
`goose theme kit`); the `--font-sans` / `--font-mono` tokens are rewritten in the
theme-token bundle. Both are located by content, not filename, so version bumps
and content-hashed asset names don't matter.

## Behaviour

- Walks the last 15 releases and picks the newest non-prerelease that actually
  has `goose_<ver>_amd64.deb` (or `arm64`) — a tag whose desktop artifacts
  haven't uploaded yet is skipped rather than failing.
- Exits early if that version is already installed.
- Verifies `resources/bin/goose --version` **and** the theme marker before
  swapping anything.
- Keeps one rollback as `<dir>.old-<version>`; raises with `GOOSE_KEEP=N`.

## cron

```cron
0 9 * * 1 $HOME/bin/goose-update >> $HOME/.local/state/goose-update.log 2>&1
```

No-op (~2 s) when current. It does not restart goose — do that yourself.
