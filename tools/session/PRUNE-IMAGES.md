# Session image prune — 2026-12-07

## What broke

Session `20261207_10` ("Active session conflict check") was dying on every turn with:

```
400 Bad Request: The images in this request are 32,640,272 bytes as data URLs;
at most 31,457,280 are accepted. Send fewer or smaller images.
```

The session had accumulated **42 base64 PNG blocks** (all `read_image` tool
responses from the face/pose review loop). Payload was 32,639,348 B; plus 42
`data:image/png;base64,` prefixes at 22 B each = exactly 32,640,272 B, which
matches the error byte-for-byte. Over budget by only 1,182,068 B.

Goose 1.62 has no setting that strips images from a session on send
(`GOOSE_MAX_TOOL_RESPONSE_SIZE`, `GOOSE_MAX_IMAGES` etc. don't exist), and a
normal compaction pass can't help because it only triggers on *token*
pressure — not on the provider's byte-based image budget. So the fix is
surgical surgery on the session store.

## What was done

`prune_images.py` rewrites the affected `messages.content_json` rows. No
message is deleted and no tool call is unpaired — each image block is swapped
for a text block that keeps the provenance:

```json
{"type":"text","text":"[image pruned from context to stay under the provider's
per-request image budget: /workspace/tmp/castv2/audit/pv/exp-shot1-k1.120.png
(1018404 bytes, image/png, 720x1280). Call read_image again if you need to
look at it.]"}
```

The `structuredContent` sibling (source path, width/height, byte size) is left
untouched, so the file can be re-read on demand.

The **6 most recent** images were kept intact so the live working set — the
most recent face/cast review — is still visible to the model.

| | before | after |
|---|---|---|
| image blocks | 42 | 6 |
| image bytes | 32,639,348 | 6,706,164 |
| % of budget | 103.8% (over) | 21.3% |
| headroom | −1,182,068 | +24,751,116 |
| messages | 556 | 556 |
| messages rewritten | — | 36 |
| bytes freed | — | 25,933,184 |

## Verified

- all 556 `content_json` values still parse as JSON
- 0 orphaned toolResponses; the single orphan toolRequest
  (`call_req_azp102_01M98ZA1Q1M5ZBZHCBA14JS5SH_0`) predates the prune and is
  the very last call — goose always leaves one in flight
- writes confirmed present in the main DB file after `wal_checkpoint`

## Take effect

The erroring session still holds the fat history **in memory**. Reopen / resume
`20261207_10` from the desktop app so goose reloads the conversation from the
DB — it will then send 6 images and fit.

## Files

- `sessions.db.bak` — consistent pre-change snapshot (`sqlite3 .backup`)
- `inventory.py` — read-only image inventory for any session
- `prune_images.py` — dry-run by default, `--apply` to write
- `verify_session.py` — post-change structural + budget check

## Also worth attention

`20261207_9` ("GTA SA corner rebuild") is already **12,128,676 B over** the same
limit with 48 images. It will hit the identical 400 on its next turn. Same fix:

```
python3 prune_images.py 20261207_9 --keep 6 --apply
```
