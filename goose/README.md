# goose

Everything goose-specific in one folder: the updater that carries the theme, the
live config, and the script that installs it.

```
goose/
├── goose-update      newest desktop release, themed and installed
├── config.yaml       extensions/slash commands, copied to ~/.config/goose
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

## Updating

One file. Fetches the newest goose desktop Linux release, applies the theme,
installs it, keeps one rollback.

```bash
goose-update                  # newest release that ships a Linux .deb
goose-update 1.63.0           # pin a version
goose-update --from-deb X     # local .deb, no network
goose-update --theme-only     # re-theme the current install
```

Env: `GOOSE_APP_DIR` (default `~/.local/opt/goose/Goose-linux-x64`),
`GOOSE_KEEP` (default 1), `GOOSE_ALLOW_DOWNGRADE=1`.

Requires `python3`, `curl`, `ar`, `tar` — no root, no dpkg, no build toolchain.
Install it as `$HOME/bin/goose-update` (or `/bin/goose-update`).

There is no source-build path any more. A from-source build was used once to get
1.62.0 with the theme baked in, but it costs a Rust toolchain and ~27 minutes for
output the asar patch produces in under a minute. `goose-build` and
`source-apply.sh` were removed for that reason; the tag lineage is in git history
(`bc5a149`..`ea4fe73`) if a rebuild is ever genuinely needed.

### Two things to know

- **Asset lag.** A release tag can exist before its desktop artifacts upload.
  `v1.62.0` shipped with only `goose-acp-*` tarballs and no `.deb`; `v1.61.1` is
  the newest tag with a full set. The script walks the last 15 releases and picks
  the newest that actually has `goose_<ver>_amd64.deb` (or `arm64`).
- **No downgrades.** If what is installed is newer than that tag — the case for a
  source-built 1.62.0 — the script now says so and exits instead of quietly
  replacing it. `GOOSE_ALLOW_DOWNGRADE=1` overrides.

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

- Picks the newest non-prerelease that actually has a desktop `.deb`.
- Exits early when that version is already installed, or when the install is newer.
- Verifies `resources/bin/goose --version` **and** the theme marker before
  swapping anything.
- Keeps one rollback as `<dir>.old-<version>`; raise with `GOOSE_KEEP=N`.

## cron

```cron
0 9 * * 1 $HOME/bin/goose-update >> $HOME/.local/state/goose-update.log 2>&1
```

No-op (~2 s) when current. It does not restart goose — do that yourself.
