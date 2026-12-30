# Daily video review

This is the archived Python reader. Use [GIA](../../../../gia/guides/Desktop.md) for the active schedule and new readings. The commands below describe the old setup.

Run **reel-analytics** in a terminal on Kevin's desktop, or let its scheduled job run. The first run each Chicago day uses the signed-in Firefox profile named kevin in a background headless browser, collects @realkevbase's owner metrics, and prints the review. It opens no windows and does not use the keyboard, mouse or clipboard, so the desktop stays available. Further runs that day reuse the completed report. The data stays in `~/src/reel/realkevbase_analytics/`, excluded from Git. Open `LATEST.md` for the last review with any successful capture. Check its date and incomplete sections.

| Command | Result |
| --- | --- |
| `reel-analytics` | Collect missing channels for today and review changes |
| `reel-analytics report` | Read the latest run offline |
| `reel-analytics report --date 2026-12-28` | Read a saved day |
| `reel-analytics history` | See attempts and coverage |
| `reel-analytics path` | Print the latest run directory |
| `reel-analytics pull --platform instagram` | Retry one service in a new directory |
| `reel-analytics pull` | Capture all three again, preserving earlier runs |

## Running a pull

Use the signed-in Firefox profile named kevin, with @realkevbase selected on all three sites and English dashboards. The collector runs Firefox headlessly in an isolated temporary copy of that profile's login state. Allow time for the individual post reports and scrolling grids. The desktop, keyboard, mouse and clipboard stay free. Native downloads go to a temporary folder for the run and are moved into the snapshot.

The bridge expects Firefox, geckodriver, Python 3.10+ and Linux. It does not use argenctl, wtype, wlrctl or wl-clipboard. It uses the signed-in pages and moves newly downloaded analytics ZIPs. It does not read browser credentials or use a third-party analytics service. Browser page structure and menu labels can change.

The user crontab runs `reel-analytics` once a day at 08:00 Chicago time. If the computer was off then, a catch-up runs five minutes after boot once the hour is 08:00 or later; the collector skips days already captured, so it collects at most once a day. Output goes to `~/.local/state/reel-analytics.log`.

If a login, verification or account selection is needed, handle it in the normal signed-in Firefox window, then run the command again or wait for the next scheduled run. The collector stops that platform safely and records why. Exit code 1 means incomplete collection. Check `status.json` and retained partial files. If the run was interrupted, retry the missing platform. Use the report command to read saved results without opening the browser.

A channel marked `ok` has an account total, follower count and a post inventory with view counts. Optional fields can still be missing. Check the coverage notes in the report. If Instagram supplies a confirmed 30-day account panel while the requested 90-day panel fails to update, the command records the shorter period and labels it. Unavailable saves stay blank. Use `reel-analytics pull --platform instagram` to request those fields again.

## What to compare

1. Start with completed-day views and subscriber or follower movement. The 90-day range advances, so changes in its totals can include revisions and expired days.
2. Inspect the largest gains in each platform's `changes.csv`. The change column uses the same post URL and the same type of snapshot each time. A new observation has no previous value. Posts missing from a run are never counted as zero. Compare similar publication ages, especially for new batches.
3. Compare watch behavior and shares among similar posts. The cross-post shortlist favors posts that place well even on their weakest channel, breaking ties by the sum of the three ranks. Compare publication dates, since older posts have had more time to accumulate views. Test one creative change at a time, such as whether the reveal drives the plot. Keep the rest similar, then compare at one and seven days.

## Files and definitions

The original December 27 files remain at the data root. Their README and analysis describe that baseline. The current command writes new directories under `snapshots/YYYY-MM-DD/HHMMSS/`. Each has a report, status, per-platform downloads and tables, and a matched-post table when applicable. A same-day retry may link verified channels from an earlier attempt that day.

- YouTube uses the Studio content list for live counts and the combined Advanced mode export for period views, watch hours, percentages, interactions and subscriber gains. Studio can cap that export. A newly published video can lack an analytics row. Dates in the list may differ from Analytics. The daily table can omit a day. The review uses the last seven available rows before the latest reported day for its median.
- Instagram uses exact Reel play counts, profile metadata, a dated account panel and 90-day shares and saves panels. If a Reel is absent from the main grid, previously recorded caption and time may be reused and flagged. Only fresh metrics count. Account followers and profile observations can differ. Raw grid files can contain older posts loaded while finding the cutoff.
- TikTok uses 90 completed dates for Overview and Followers, 60 days for the native Viewers and limited Content reports, live profile counts including today, and individual Studio panels for completion, watch seconds, traffic and attributed follows. A displayed threshold is preserved. Individual readings and native totals can differ.
- A likely cross-post needs a unique title before hashtags on each platform, ignoring whitespace and case, at least ten characters, the same displayed date through yesterday, and durations within one second on YouTube and TikTok. Instagram duration is unavailable. Matching metadata cannot verify identical edits. Rankings use YouTube period views, Instagram snapshot plays and TikTok Studio views.
- IDs and free text are literal strings. Import CSV as text for these columns. Blank means unavailable. Percent fields use percentage points. The daily command focuses on metrics and tables. It does not reproduce yesterday's screenshots, handoff ZIP or individual Instagram follower panels.

Run tests from this directory with `python3 -B -m unittest -v`. The local baseline test compares every matched field against the original export when present. The launcher is linked at `~/.local/bin/reel-analytics`. From the repository root, the equivalent command is `archive/python-corner/tools/analytics/reel-analytics`.
