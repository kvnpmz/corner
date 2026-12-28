---
name: delete-comment
description: Audit code comments in this repository, classify each one, remove or relocate it, and update the comment ratchet.
---

# Delete Comment

Repeatable code-comment cleanup workflow.

## Scope

Use `tools/lint_no_comments.py` to determine what to review. Its `targets()` function selects files by `SOURCE_SUFFIXES`, skips symlinks and applies the exclusions in `is_pruned_dir()` (`PRUNE_DIRS` and `PRUNE_PREFIXES`). The linter skips files identified by `generated()` and filters out directives matched by `ALLOWED`, such as shebangs and `# noqa`.

## Scratch notes

During alpha, keep rationale and hacks in uncommitted `/tmp/comment-cleanup/`:

- `decisions.md` — non-obvious decisions.
- `issues.md` — known hacks and follow-up work.

Create the dir/files if missing. Do not create `docs/adr/` or `docs/issues/` unless explicitly asked. Promote to formal docs only after output is stable.

## Workflow

1. From the workspace root, run `python3 tools/lint_no_comments.py --print`. It lists all flagged comments, including those in untracked files. Exit code 1 means at least one file exceeds its baseline count.
2. For each comment, read surrounding code; assign exactly one category:
   - **Tautology** (repeats code): delete.
   - **Stale** (refers to nonexistent code/implementation): delete.
   - **Excuse** (rationalizes a hack): delete; append hack, reproduction, fix, acceptance criteria to `/tmp/comment-cleanup/issues.md`.
   - **Decision Record** (non-obvious decision): append rationale and original `file:line` to `/tmp/comment-cleanup/decisions.md`; delete.
3. If code needs a comment to be understood, refactor first: rename symbol, extract function, tighten type, or add test. Never reintroduce prose in source.
4. Re-run `--print`. A complete cleanup should leave no flagged comments.
5. If `tools/comment_baseline.json` already contains `{}`, leave it unchanged. Otherwise, once `--print` lists no flagged comments, run `python3 tools/lint_no_comments.py --update-baseline` and commit the reduced baseline.
6. Run `npm run lint:comments`, Python compile checks, and JS syntax checks for touched files.

## Report

Short report: comments audited; deletions by category; scratch decisions appended; scratch issues appended; comment lines removed; remaining directive-only comments.

Never add explanatory comments to source to work around the rule. Rationale → `decisions.md`; hacks → `issues.md`.
