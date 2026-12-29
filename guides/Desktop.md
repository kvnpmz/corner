# Read the video numbers

Open a terminal on your usual Linux desktop, in your GIA folder. Run `./gia numbers` once a day. It opens Firefox to collect any missing channels for today, using Chicago time. Running it again the same day reuses each good reading. When all three are complete, it just shows the report.

**Leave the screen, mouse and keyboard alone until it finishes. It replaces the clipboard.** Have the right channel selected in the signed-in Firefox profile on YouTube, Instagram and TikTok, with the dashboards in English. If a site asks you to sign in, choose an account or verify anything, do it in Firefox. Check the account and close any leftover collection windows before trying again.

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

The Linux x64 desktop package brings its own runtime. It uses your existing Wayland desktop with Argen, Firefox with separate developer tools windows, automatic downloads to `~/Downloads`, wtype, wlrctl, wl-copy and wl-paste. It moves new analytics exports into the attempt folder. It uses the signed-in pages through Firefox. Website changes can break the controls. Keep the two private desktop settings in `realkevbase_analytics/desktop.json`. These name the Firefox profile and YouTube channel.

In the shared GIA folder, the batch and desktop commands see the same reports. If you unpacked the private archive elsewhere, its reports stay beside that copy. The archive contains no previous reports. Keep it on this computer. A fresh build of the studio makes the desktop copy with `./gia publish-numbers`.
