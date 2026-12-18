# Benchmarks for The Corner

Work from `/workspace/films/ps2/corner`. Start with the [reference](BASELINE.md). Keep the [production rules](../PRODUCTION_RULES.md) and the [filmmaking guide](../FILMMAKING.md) in force. A passing measurement never approves a candidate.

## Replay the lighting change now

```sh
corner ratchet
corner ratchet 15 --before chandelier --frame 158
```

On the same shot, the [first check](../out/part15/iterations/chandelier/candidate/checks.json) flagged a large change. The longer bulb decay brought frame 158 from **25.243889 to 17.848437** and cleared the flag. Compare [before](../out/part15/iterations/chandelier/candidate/sequence-storm.jpg) and [after](../out/part15/candidate/sequence-storm.jpg) over frames 146–181. The commands use recorded evidence without decoding or rendering. Lower motion across a whole film is not a goal.

## Choose a control for the change

Frame numbers are zero-based and ranges below include both endpoints. Find equivalent actions on the next board using the [Part 15 shot IDs](../part15/shots.json) as a guide. Compare the **same shot in two versions** of that episode.

| Test | Part 15 control | Evidence to keep on the new cut |
|---|---|---|
| Light and texture | [Storm](../out/part15/candidate/sequence-storm.jpg) 146–181, [V6 table motion](../../../../test/v5_direct_720p/REPORT_V6.md) | Begin, peak, end, both cut boundaries and playback. Check for shimmer and stepping before accepting speed gains. |
| Contact and performance | [Faucet](../out/part15/candidate/sequence-faucet.jpg) 1043–1106, [again](../out/part15/candidate/sequence-again.jpg) 1107–1139, [cast audit](../out/part15/verification/channel/cast.json) | Mark approach, hold and release. Record world-space clearance, worst frame and two views, plus a nearby unaffected pose. |
| Sound and timing | Opening 0–59, [clicks](../part15/preflight.py) 1395 and 1456, [reply](../out/part15/candidate/sequence-answer.jpg) 1669–1739 | Check isolated and continuous playback, sample offsets, three sync windows, captions and monitoring limits. One raised word opens the film. Keep all other stems at zero for samples 0–95,999. |
| Cost | [Table study](../../../../test/v5_direct_720p/REPORT_V6.md), first 300 frames | Hold machine, frames, resolution, AA, encoder and warm-up fixed. Alternate A/B order and report median and range over repeated runs. Keep image, motion and audio comparisons beside timings. |

## Compare during production

1. Write one hypothesis and a rejection condition before changing anything. Keep camera, timing, assets and settings identical except for the variable under test. Use `fast` CRF 15 for benchmarks. Save inputs and the study notes under the active episode's verification directory.
2. Once a checked candidate exists, use `corner evidence 16 --archive-iteration before-contact` **before** changing it. Pick a fresh label. Keep failed attempts separately with their checks and settings. The archive command accepts passing checks only.
3. With the revised candidate checked, run `corner ratchet 16 --json` for changes against the last release. Use `corner ratchet 16 --before before-contact --frame F` with the actual frame number for a paired measurement. The frame option needs both render records and motion CSVs. Confirm shot ID, blocking and camera alignment manually, especially after a recut.
4. Check the complete edit, motion and sound. Record the decision, both SHAs, costs and limitations in `out/part16/verification/review-notes.txt`. Keep uncertain changes in the study. Send only a demonstrated, reusable fix with its regression test to the live engine.

The command refuses inconsistent hashes, settings or clocks. Picture flags, failed checks, loudness outside −16.5 to −13.8 LUFS, peak above −1 dBTP, lag above one sample or correlation below 0.90 signal a failed comparison. Smaller changes inside the limits still deserve review. Run the normal verification and approval process separately.

## Carry the result forward

After approved delivery, preview `corner ratchet 16 --record --dry-run`. Run `corner ratchet 16 --record` only after reviewing the result. It creates `benchmarks/part16.json` once. It checks all seven release stages and the approval, candidate, master and rebuilt digests recorded by the release tools. It never opens a master. Retain prior benchmarks and their local evidence. Update the current project, decisions and unresolved items for Part 17. Running `corner ratchet` now checks the newest record.
