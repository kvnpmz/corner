# goose

Everything goose-specific in one folder: the update/build tooling, the live
config, plus the tooling that keeps the theme in place.

```
goose/
├── goose-update      patch a packaged app.asar (fonts, colours, nav, 22px root)
├── goose-build       clone → theme → build backend → package, one command
├── source-apply.sh   bake the theme into a checkout (used by goose-build)
├── config.yaml       extends/slash commands, copied to ~/.config/goose
├── permission.yaml   tool permissions
└── restore.sh        install config + permissions into ~/.config/goose
```

Recipes are user config, not repo files: `/agt` and `/rev` live in
`~/.config/goose/recipes/` (`agent-pair.yaml` + `pair/`, `review-loop.yaml` +
`review-critic.yaml` + `contract.py`). Copies of what shipped here previously are
in `archive/goose-recipes/repo-copies/`.

The repo config writes `$HOME/…` for recipe paths; goose's Rust core expands
neither `~` nor `$HOME` there (`PathBuf::from("$HOME/x").exists()` is false, so
the command is silently dropped). `restore.sh` substitutes the real home dir when
installing, so the checkout stays portable and the installed config is absolute.

`restore.sh` backs up the existing install config, copies `config.yaml` and
`permission.yaml`, removes retired recipe copies (`shorts.yaml`, `keep-warm.yaml`,
`room-build.yaml`) left in the install, and warns if a slash command's recipe is
missing. It never overwrites recipes.

```bash
sh goose/restore.sh && pkill -x Goose; sleep 1; setsid goose >/dev/null 2>&1 &
```

Slash commands load at start only, so a restart is required after a restore.
The retired `/shs`, `/kwm` and `/room-build` recipes live in
`archive/goose-recipes/`.

---

## Theme tooling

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

One command — clones, themes, builds the backend, packages:

```bash
./goose-build                 # newest release
./goose-build 1.63.0          # pinned
./goose-build --no-cli        # skip the Rust backend (UI only, won't run)
./goose-build --no-build      # clone + theme only
```

Checkout lands in `~/.cache/goose-build/goose-<version>` (`GOOSE_BUILD_DIR`
overrides), so a second run reuses it and cargo's `target/` cache. Cold backend
build is ~25 min; warm UI-only rebuild is ~1 min.

Or run the steps by hand:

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
