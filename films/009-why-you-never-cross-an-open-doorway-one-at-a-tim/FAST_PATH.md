# FAST_PATH — 009-why-you-never-cross-an-open-doorway-one-at-a-tim

Working dir: `/workspace/films/009-why-you-never-cross-an-open-doorway-one-at-a-tim`
R: `/workspace/tools/raea-dist/raea/bin/raea`

Follow `SPEC.md`. Only `episode.json` is content; the scene engine is frozen.

## 0. Verify

```bash
cd /workspace/films/009-why-you-never-cross-an-open-doorway-one-at-a-tim
python3 scripts/preflight.py .
$R --version | head -2
```

Expected: preflight PASS, raea 0.1.14.

## 1. Stills

```bash
python3 scripts/render_stage.py stills .
```

View `stills/contact_six.png` with `read_image`. Fix only named issues; cap at three groups.

## 2. Workprint

```bash
python3 scripts/render_stage.py workprint .
```

View `workprint/contact_sheet.png` with `read_image`. Fix only named issues; cap at three groups.
Use `workprint/workprint_v1.mp4` for the full look and sound pass.

## 3. Master

```bash
python3 scripts/render_stage.py master .
```

## 4. Verify

```bash
python3 scripts/verify.py .
```

## 5. Reports

- `FINAL_REPORT.md`: <=6 lines.
- `WORK_LOG.md`: exact commands, exit codes, timings, what changed.
- `STOP_REPORT.md`: only if blocked, with exact evidence.
