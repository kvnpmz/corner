# workspace

Nine vertical short films, the tools that render them, and the skills that drive the tools.

## Films

`films/002` … `films/011`. Each has `final.mp4`, `edit.tsx` (the raea composition) and, from 011
on, `film.json`. Film 011 is the current reference film.

    raea render edit.tsx -o final.mp4 --manifest render.json
    raea check final.mp4 --manifest render.json --words words.json --perception perception.json

`raea` lives in `tools/raea-dist`; `tools/rea-video` analyses a finished video (shots, real
footage, music, sound), `tools/watch-skill` gives a model eyes on an mp4.

## Skills

`.agents/skills/` holds the standalone skills: `delete-comment`, `reverse-engineer-video`,
`tactical-explainer`. Skills that belong to a tool stay in that tool's repo — `TOOL-SKILLS.md`
indexes all 240 of them across 8 tools.

## Tools

`tools/` — `agent-vision-toolkit`, `archify`, `blender-skills-arjun988`, `cli-anything`, `sculta`,
`make-the-film`, `obscura`, `polyfork`, `raea-dist`, `rea-video`, `video-pass`, `watch-skill`.
`video-pass` is profile-driven and ships no profile; its solver modules are not in the tree.
`tools/bin` holds the wrappers that are on `PATH`.

## Goose config

Goose config is user state, not repo content: `~/.config/goose/config.yaml`, `permission.yaml`
and `recipes/` are edited in place and are not mirrored here. goose expands neither `~` nor
`$HOME` in `recipe_path`, so those entries must be absolute. Slash commands load at start only —
restart goose after a change.

The updater is installed at `/bin/goose-update` (container) and `~/bin/goose-update` (host); it
fetches the newest desktop release, reapplies the theme, and refuses to downgrade.

## Comments, decisions, and hacks

    npm run lint:comments

Active source has no prose comments. The lint rule ratchets from `tools/comment_baseline.json`;
adding a comment fails until the baseline is updated deliberately. Rationale and hacks go to
`/tmp/comment-cleanup/` while the repo is alpha; promote them to formal docs when the output is
stable.

The repeatable workflow is `.agents/skills/delete-comment/SKILL.md`.
