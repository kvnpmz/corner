# Benchmarks for The Corner

These are optional comparisons for [maintenance](../MAINTENANCE.md) and for a change you want to measure. A film doesn't need them. Work from `/workspace/archive/python-corner/corner`. The numbers come from [Part 15](BASELINE.md), and a passing measurement never approves a movie.

The `AUDIT` files beside this page look back at batches of finished films. [Auditing a batch](../AUDITING.md) says how they are made, and [the film crew baseline](CREW-BASELINE.md) how much of each film since Part 26 had to be programmed.

[Resource coordination](RESOURCE-FOLLOWUP.md) compares early AAC checks, mesh workers and shared local speech recognition on disposable copies.

## Check the Part 15 lighting change

```sh
corner ratchet 15
study=../archive/corner/part15/out/part15
rg '^158,' "$study/iterations/chandelier/candidate/master.csv" "$study/candidate/master.csv"
```

The fourth column is motion. The [first check](../../../../archive/corner/part15/out/part15/iterations/chandelier/candidate/checks.json) flagged a large change. The longer bulb decay brought frame 158 from **25.243889 to 17.848437** and cleared the flag. Compare [before](../../../../archive/corner/part15/out/part15/iterations/chandelier/candidate/sequence-storm.jpg) and [after](../../../../archive/corner/part15/out/part15/candidate/sequence-storm.jpg) over frames 146–181. Lower motion across a whole film is not a goal.

## Choose a control for the change

Frame numbers are zero-based and ranges below include both endpoints. Find equivalent actions on the next board using the [Part 15 shot IDs](../../../../archive/corner/part15/part15/shots.json) as a guide. Compare the **same shot in two versions** of that episode.

| Test | Part 15 control | Evidence to keep on the new cut |
|---|---|---|
| Light and texture | [Storm](../../../../archive/corner/part15/out/part15/candidate/sequence-storm.jpg) 146–181, [V6 table motion](../../../../test/v5_direct_720p/REPORT_V6.md) | Begin, peak, end, both cut boundaries and playback. Check for shimmer and stepping before accepting speed gains. |
| Contact and performance | [Faucet](../../../../archive/corner/part15/out/part15/candidate/sequence-faucet.jpg) 1043–1106, [again](../../../../archive/corner/part15/out/part15/candidate/sequence-again.jpg) 1107–1139, [cast audit](../../../../archive/corner/part15/out/part15/verification/channel/cast.json) | Mark approach, hold and release. Record world-space clearance, worst frame and two views, plus a nearby unaffected pose. |
| Sound and timing | Opening 0–59, [clicks](../../../../archive/corner/part15/part15/preflight.py) 1395 and 1456, [reply](../../../../archive/corner/part15/out/part15/candidate/sequence-answer.jpg) 1669–1739 | Check isolated and continuous playback, sample offsets, three sync windows, captions and monitoring limits. |
| Cost | [Table study](../../../../test/v5_direct_720p/REPORT_V6.md), first 300 frames | Hold machine, frames, resolution, AA, encoder and warm-up fixed. Alternate A/B order and report median and range over repeated runs. Keep image, motion and audio comparisons beside timings. |

## Optional comparison for a specific change

Use the active episode number in place of `N`. Keep camera, timing, assets and settings fixed except for the variable under test. Use the `fast` preset at CRF 15. Record the inputs and what would count as a regression in the review notes.

1. Before changing a checked candidate, run `corner evidence N --archive-iteration before-contact` to save the movie in `episodes/partN/versions/`. Run `corner evidence N --snapshot before-contact` to save the board, checks and report under `episodes/partN/checks/evidence/`. Use a fresh label each time. Keep failed attempts separately.
2. After checking the new cut, run `corner evidence N --compare episodes/partN/versions/before-contact.mp4 --json` for changed frame ranges, shot IDs and audio differences. Use `corner review N --changes --compare episodes/partN/versions/before-contact.mp4 --sheet` to inspect samples. Check the board, blocking and camera alignment manually after a recut.
3. Run `corner ratchet N --json` to compare the candidate with a released film. It uses the nearest earlier one whose record verifies and says which it chose. `--against M` picks another. Review the full edit, motion and sound. Record useful results in `episodes/partN/checks/review-notes.txt`. The normal verification and approval are separate.

The candidate check rejects inconsistent hashes, settings or clocks. Picture flags, failed engine checks, loudness outside −16.5 to −13.8 LUFS, peak above −1 dBTP, lag above one sample or correlation below 0.90 fail the comparison. Smaller changes inside the limits still deserve review.

## After delivery

`corner ratchet N` checks a released film. It hashes the film and checks the recorded approval, verification and measurements. Part 15 uses its pinned benchmark. To preview an optional benchmark for a release without one, run `corner ratchet N --record --dry-run`. Omit `--dry-run` only to save that record.
