# What counts as a Corner film

Review draft for the [scenarios](README.md#scenario-index). The [owner's contract](../corner/CONTRACT.md) governs production. This page describes the current profile and the boundaries that a replacement has to explain. Numeric tests below describe today's implementation. Changing a creative rule, a delivery profile or an episode interface needs an explicit decision.

## One story, three kinds of evidence

An owner chooses a number and makes creative decisions. A planner captures a story. A filmmaker creates one standalone, subtitled portrait short with Marv and Gus. The result is a local movie for the owner to post. No chronological dependency on earlier episodes exists. An approved look, a voice selection and a movie approval are three separate things.

| Evidence | What it answers | What it cannot establish |
|---|---|---|
| Measured | Does this edit cover the film, did these checks pass on these bytes, can we account for inputs? | Is a joint natural, does a joke land, was a licensed asset actually authorized? |
| Filmmaker review | What was watched, heard, changed or left uncertain for this cut? | Consent to release or change the series look |
| Owner message | Which exact movie may be released, or which decision changed? | Whether a file on disk still matches that movie |

Owner instructions take precedence over the brief, then the contract, then guides. Only the owner can relax a product rule. A conversation does not disable software checks. Escalate conflicts with checks. Never manufacture evidence.

## Episode lifecycle

The lifecycle is reconstructed from observable milestones. Several can coexist. A changed scene may have a perfectly intact older movie. Presence of a file never alone means readiness. Read rows together with [recovery](#delivery-and-interruption).

| Starting facts | Action | New observations and permitted next step | If blocked |
|---|---|---|---|
| Free owner-selected positive N | Save the brief | `episodes/partN/PROMPT.md` with title, film section, shared text and fingerprint. Production kickoff can follow a valid check | Fix malformed sections, placeholders, retired paths or foreign episodes. A missing reference is a software caution and a human follow-up |
| Planned or free | Fork or new | A current stamped production with matching card number. The plain fork can start without a brief. Planning policy still calls for one | Resume a matching interrupted fork. Preserve unknown content, existing releases and other claims |
| Planned or unapproved production | Replace using current brief SHA | Changed brief. During production the prior version and shared wording survive. A planned revision uses today's template | A stale or absent replacement hash cannot replace an existing plan. Re-read before revising |
| Script, actors and readings | Audition and choose | Compare measured alternatives. A zero-based pick and reason for every line bind options, variants and chosen recordings | Re-audition changed readings. Never recreate a missing take under a trusted old identity |
| Locked takes and scene | Compile, then mix | A timed board and performance, camera and motion tracks, subtitles, layer receipts and recoverable inputs | Correct directions, hooks or stale assets. A valid edit alone does not certify a mix |
| Ready sources | Prepare | Record selected sources, run preparation, record the compiled result if changed. Building just `prep` does not do those Git commits | Resolve conflicting staging in the episode. Shared uncommitted dependencies can prevent readiness. Other people's edits stay intact |
| Prepared scene | Workprint and review | Checked early cut with sound, supporting records and its input snapshot. Iterate independently of the owner | Fix the finding. Keep the early cut for comparison |
| Current preparation and checked early cut | Prepare with candidate | Pre-render checks, encode or validate reuse, verify actual movie, collect packet. A movie may exist while checks are running | Collect the final result. A failed or stopped review leaves no authority to release |
| Current full evidence | Review, finish card and notes, gate with full SHA | Read-only readiness check. Show the owner the identified movie and wait | Repair stale or incomplete evidence, review gaps and present uncertainty |
| Owner requests changes | Iterate | Preserve previous candidate bytes, re-evaluate affected evidence, show the changed movie with its own identity | If approval was recorded, only an explicit permitted withdrawal reopens work |
| Explicit approval for this SHA in chat | Release same SHA | Frozen inputs, verified delivery, committed records, tag and archive | Rejoin or recover with that SHA. Stop on contradictory identities |

The written brief calls for Story, Fixed, Flexible, References and Unresolved. See [gaps](findings.md) for how far validation actually goes. Changes to the brief or card do not by themselves prove a scene follows those changes.

## Episode and evidence identities

Paths here are relative to [corner/](../corner/) or the selected episode. A checksum means SHA-256 of actual file bytes unless a record documents a different representation. Short hashes in digests are display aids.

| Record | How to use it | Rejection boundary |
|---|---|---|
| `contract.toml` | Schema 1, positive episode, `directed-v1`, `style-1`, definition and template fingerprints. Match names, values and types, heading, managed bytes and executable bits | Unsupported stamp, linked paths, changed managed runner or compulsory review |
| `PROMPT.md` | Whole-file hash for replacement. Shared-text marker checks generated wording separately from title and story | These hashes have no authority over movie release |
| `checks/night/options.json`, `take-decisions.json`, `approved.json` | Alternatives and clip evidence, choices and reasons, per-line take, path and digest | Stale selected recording or inconsistent choices require a new lock |
| `direction.json` | Version 2. Binds input and output hashes, selected tooling and recovery source per input. Untracked inputs have content-addressed copies in `checks/direction-inputs/` | Added watched input, changed or missing dependency, untrusted path, missing saved copy or mismatched tool |
| `prepared.json` | Binds direction to dialogue, atmosphere, foley, music, premix and final mix | A changed mix invalidates the preparation even when the board is unchanged |
| `checks/render.json` | Mode, movie, direction, audio, engine, settings, frames and pipeline evidence. Early cut has its own records under `work/early/night/` | Matching path or duration alone cannot justify reuse |
| `candidate.sha256` | Canonical full lowercase hash, two spaces and `episodes/partN/candidate.mp4`. Compare requested hash, path and file bytes | No abbreviated approvals. The sidecar alone supplies no permission |
| `checks/pre-render.json` and `checks/evidence-index.json` | Distinct scopes. Bind episode, sources, verification inputs, passed checks and evidence file hashes. Full proof includes the movie | A development pass, missing required check, changed output, runtime or plan cannot stand in for current proof |
| `checks/review-packet.json` and `.md` | Page must render from packet data and identify the candidate and evidence index | Manual edits or a different proof can invalidate the page. Notes are separate nonempty text under `## Candidate <full SHA>` |
| `checks/release/state.json`, `checks/release/approval.json` | Resumable stages and exact candidate, sidecar and source revision. The approval stage precedes the promotion record | Do not rebuild after release starts. The software cannot authenticate the owner's chat |
| `films/partN.checks.json` | Schema 2 for stamped deliveries. Approval, candidate, master, measured SHA, byte count and movie path agree. Binds durable manifest by hash | Historical layouts have separate readers. Never invent missing fields or rewrite old records to pass |
| Archived `checks/delivery.json` | Schema 2. Identifies source revision, movie, captions, contract, passed checks, environment, durable files and separate discard list | Verify Git blobs at the recorded source, archived and saved files in their own stores and film under `films/`. Working proof is pre-cleanup only |

See [definition](../tools/corner/cornerctl/directed-v1.json), [proof reader](../tools/corner/cornerctl/production.py), [durable reader](../tools/corner/cornerctl/durable.py) and an [actual record](../corner/films/part28.checks.json). Receipts support reproducibility for declared material. These local files assume trusted operators and storage.

## Time and media profile

* **Clock.** For F frames, `1500 ≤ F ≤ 1800`, duration `F/30` seconds and `1600 F` samples per channel. Picture f corresponds to samples `[1600 f, 1600 (f+1))`. A take `[a,b)` touches frames `[floor(a/1600),ceil(b/1600))`. A gap counts from the preceding exclusive end frame. A line can specify at most one of gap, absolute frame or absolute sample. Starts never go backwards. Same-speaker occupied frames cannot overlap, even if the audio changes within a frame. A later overlapping speaker must declare interruption.
* **Board.** Positive contiguous shots begin at zero and end at F. A shot contains a line exactly when the two half-open intervals intersect. Offscreen speakers equal speakers less visible actors. Stable IDs, resolvable anchors, distinct shot and action names and finite camera and rig values are required. Moves use the first and last pictures, a one-frame move samples its start. Vertical field of view is strictly between 0 and 180 degrees. An aim directly above, below or at the camera is invalid. See the [scene vectors](vectors/scene.json).
* **Performance.** The base pose and profile supply rest values. Speech owns jaw, frication, rounding and width. A gesture may contribute on the same control and frame as another only with explicit additive blending for the later nonzero contribution. Silent-mouth action cannot intrude on speech. Seek order must not change the result. The [directing guide](../corner/DIRECTING.md#the-scene-file) defines the vocabulary.
* **Text.** Exact script words and punctuation in order, with layout whitespace allowed. No pause dashes, including standalone hyphens. Word-internal hyphens work. Unsupported glyphs, impossible splits and unknown line overrides fail. At most two rows per cue. Automatic timing takes account of speech pauses, cuts, next non-overlapping speech and film end. Overlapping speakers can stack. A sample handoff inside one frame can shorten a caption by one frame. The SRT is timed on picture boundaries rounded to milliseconds. The player timing check requires error below 0.05 frame. Text is burned into previews and delivery. Render checks measure expected lettering contrast. An independent transcription of the pixels would require a separate check.
* **Sound.** Four finite float32 stereo layers at 48 kHz sum exactly to premix in the prescribed order. The PCM24 mix must have nonzero variation and normalized absolute peak below 0.89. Dialogue outside takes and violations of declared stem silence fail. Default minimum dialogue standard deviation per line is strictly above 0.055. Default measured speech lead over pauses when measurable is strictly above 10 dB. These last two are configurable per film. A voice-only opening is optional. Full decoded audio needs integrated loudness from −16.5 to −13.8 LUFS inclusive, true peak at most −1 dBTP, decoded padding difference at most 1024 samples and three active comparison windows in separate thirds. Every absolute lag is at most one sample and correlation at least 0.90.
* **File.** MP4 with metadata before media, H.264 High, 720 × 1280, 30/1 fps, limited-range BT.709, yuv420p and AAC-LC stereo at 48 kHz. Streams start at zero. Video presentation timestamps must match the edit, each stream and the container must differ from expected duration by less than 2 ms. Require complete decode. The delivery profile checks actual x264 options for fast/CRF 15 and four-sample rendering. A 360 × 640 workprint uses a cheaper profile. A full-size look test is still a trial.

## What is examined

| Area | Current hard check | Advisory or outside scope |
|---|---|---|
| Scene | Real board and clocks, generated scenes, retiming, selected pictures and authored constraints. Deep probes also compare readback. Required cases cannot be waived as hypothetical | An unfit exploratory retime need not invalidate the actual film. Replay diagnoses saved cases only |
| Contact | Every relevant frame for auditable visible figures and declared pairs. Reject costume defects, excessive shoe penetration and crossing beyond allowed grip. Posed model samples also checked in Blender | Explicit exclusions, substitute checks and undeclared props limit coverage. A clear grip does not prove plausible handling |
| Faces | Declared gaze and projection, required principal eyes and visible speech coverage where applicable. Hidden shots need reasons | Early sampled eye colour and a subtitle covering a face can warn. No general test for a hidden story prop |
| Picture | Exposure, unexpected duplicates, near freezes and excessive non-cut change. Screen decoded captions on active frames and adjacent clear areas. Compare selected frames with live renders including shot starts, fastest motion and specified matches | A reasoned hold explains stillness. An unexplained second of stillness can warn. A declared hold cannot excuse visible motion missing from the encode. Reference comparisons are sampled |
| Speech | Recording identity, timing, valid signal, mix and sync. Local transcription is part of the pipeline | Suspect words and pauses prompt listening. A remote opinion is optional and fallible |
| Review | Current packet, nonempty hash-specific notes and finished card. Card needs title, story, cast, wardrobe and ending. Generated movie facts plus author facts fit 15 lines | The checks cannot judge narrative, taste, ownership, actual viewing or adequacy of the notes |

The [engine checks](../corner/engine/check.py), [screening](../corner/engine/screening.py), [scene checker](../tools/video_check.md) and [directing exceptions](../corner/DIRECTING.md#extra-checks) define measurement details. Treat image heuristics and algorithm thresholds as profile-specific. Owner-approved changes must retain a way to evaluate old evidence.

## Delivery and interruption

Release has five logical steps. Approve records the named hash after checks. Promote binds it to the source and sidecar. Verify revalidates the existing proof and approval. Card fills in facts. Deliver publishes locally, commits records, archives, tags and verifies. Nothing re-encodes the approved bytes. The source revision on the card and the release commit on the tag have different roles.

| Last known fact | Safe interpretation |
|---|---|
| A worker is still running | Join compatible work. A successful wait can mean running. Do not signal a release to stop it |
| Recorded approval, no publication | Retry the same hash. Only the owner can withdraw that exact approval. Withdrawal preserves the record and reopens work |
| Manifest prepared or local files published, no release commit | Check matching journal, file identities, absence of conflicting staged work and durable material. A matching retry can undo its own partial publication and deliver again |
| Records committed, cleanup or archive rename incomplete | Verify the committed records, local bytes and durable files. Continue cleanup and archive without creating another release commit |
| Archive in place, tag or final check pending | Complete the matching tag and verification. Refuse conflicting tags or ambiguous archives |
| Verified | A matching retry can revalidate. Do not overwrite or withdraw a published movie |
| Mismatched journal, SHA, source, unknown layout or missing durable data | Stop and explain. Never infer permission from a successful earlier run |

The delivery journal is outside the live episode in `archive/corner-releases/partN.jsonl`. Publication can precede the commit. Any existing published movie, card, check record, tracked delivery or archive can block withdrawal. The current lock also prevents withdrawal mid-operation. Recovery tests cover specific interruption points. Arbitrary disk failures remain outside that evidence. Move scratch aside without overwriting existing discard entries. A consumed input takes precedence over its scratch location. No routine release uploads, deletes the discard pile or backs up large assets to Git.
