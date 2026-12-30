# Read the video numbers

Run `./gia numbers` on your Linux PC or let the scheduled job run. Headless Firefox collects the missing channels for the current Chicago day. Each good reading is reused. Once all three are complete, the next run shows the saved review.

You can keep working. The collector uses a temporary copy of the signed-in profile, with a private download folder. It leaves the keyboard, mouse, clipboard and normal browser window alone. Choose the right account on YouTube, Instagram and TikTok and use English dashboards. For a sign-in, account choice or security check, use your normal Firefox window, then retry.

Read `realkevbase_analytics/LATEST.md` for the last review with at least one good reading. Check the date and look for incomplete sections. If a run was interrupted, `status.json` and the partial downloads stay in that attempt’s folder. An incomplete collection returns 1. A blank or dash means the service did not supply a value.

## What to run

| In the same folder | What happens |
|---|---|
| `./gia numbers history` | List saved attempts and coverage offline |
| `./gia numbers report` | Read the last attempt offline |
| `./gia numbers report --date 2026-12-28` | Read one day offline |
| `./gia numbers path` | Print the last folder, or add `--date YYYY-MM-DD` |
| `./gia numbers reindex` | Rebuild the private database from the saved files |
| `./gia numbers pull --platform instagram` | Try Instagram again in a new folder on the desktop |
| `./gia numbers pull` | Collect all three again, keeping earlier runs |

For a single retry use `youtube`, `instagram` or `tiktok`. A channel passes with an account total, a follower or subscriber count and a list of posts with view counts. Individual fields can still be missing. Each attempt goes under `realkevbase_analytics/snapshots/YYYY-MM-DD/HHMMSS`. A link there can lead back to a good reading from earlier the same day. The first export, on 27 December, stays at the top level.

## Read the figures

Start with completed days and changes in followers. Totals for a moving window can change because an old day just dropped out. Look at `changes.csv` in each channel folder for the biggest gains. It compares the same post address and the same kind of count. The first sighting has no change. A missing post has no reading.

* **YouTube** supplies live counts from Studio and the other readings from its Advanced export. A new post can be missing from the export. Display dates can differ. The daily comparison takes the seven available rows before the last reported day.
* **Instagram** supplies Reel plays, profile details, an account period and 90-day shares and saves. If the 90-day account panel does not update and the 30-day panel is confirmed, the report says 30 days. Missing saves stay blank. A post absent from the main grid can keep an earlier caption and time, marked as reused. All counts come from this reading. The grid can include older posts, and profile and account totals can differ.
* **TikTok** uses 90 completed dates for Overview and Followers, 60 for Viewers and the shorter Content export, and live profile counts including today. The individual Studio panels cover completion, watch time, traffic and new followers. Totals can differ from the panels. A displayed threshold stays a threshold.

A likely match across sites has a unique caption before the hashtags, at least ten characters, ignoring case and spacing. It has the same displayed date through yesterday. YouTube and TikTok lengths must agree within one second. Instagram lacks that duration. Check for different edits yourself. The shortlist compares YouTube period views, Instagram snapshot plays and TikTok Studio views. It orders each film by its weakest placing across the three sites, breaking ties by the lowest sum of ranks.

Compare shares and viewing time on posts of a similar age. Change one thing in the next pair of films. Look again after one day and after seven. Import IDs and free text as text in a spreadsheet. Percent columns are already in percentage points.

## Where it runs

The Linux x64 desktop package includes its runtime. Install Firefox and geckodriver on the host and make both available to the scheduled job. Keep the Firefox profile name and YouTube channel in the private `realkevbase_analytics/desktop.json`. GIA looks up the name in `~/.mozilla/firefox/profiles.ini`. If necessary set `REEL_ANALYTICS_PROFILE` to the absolute profile directory. GIA checks for the profile and cookie store. Only a visit to the site can confirm the sign-in is still valid. Site changes can break the controls.

In the shared GIA folder, the batch and desktop commands see the same reports. If you unpacked the private archive elsewhere, its reports stay beside that copy. The archive contains no previous reports. Keep it on this computer. A fresh build of the studio makes the desktop copy with `./gia publish-numbers`.

## Set up the host PC

Use the shared checkout on the PC. The examples assume the workspace is at `~/src/reel`. Adjust that path if necessary. In Docker, bootstrap builds the self-contained collector. On the host, point the existing shortcut at `gia/scripts/reel-analytics` in this checkout. The wrapper supplies the `numbers` argument. Save any old shortcut before replacing it. A launcher can also run `~/src/reel/gia/gia numbers` directly with the full path to your home folder.

```sh
mkdir -p "$HOME/.local/bin" "$HOME/.local/state"
touch "$HOME/.local/state/reel-analytics.log"
chmod 600 "$HOME/.local/state/reel-analytics.log"
ln -s "$HOME/src/reel/gia/scripts/reel-analytics" "$HOME/.local/bin/reel-analytics"
"$HOME/.local/bin/reel-analytics" history
```

The history check is offline. In the host user's crontab, keep just one daily entry and one boot entry for this collector. If both already use that shortcut with these times, updating the shortcut is enough. With a cron that supports `CRON_TZ`, set the following for the collector. Keep other jobs in their own time zone. On a host set to Chicago time you can omit the time zone setting.

```cron
CRON_TZ=America/Chicago
0 8 * * * "$HOME/.local/bin/reel-analytics" >> "$HOME/.local/state/reel-analytics.log" 2>&1
@reboot sleep 300 && "$HOME/.local/bin/reel-analytics" --catch-up >> "$HOME/.local/state/reel-analytics.log" 2>&1
```

The daily job runs at 08:00 Chicago time. The boot job waits five minutes and only collects at or after 08:00. The daily command skips completed channels. Restrict the log to your account because it contains your review.
