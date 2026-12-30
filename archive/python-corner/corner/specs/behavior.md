# What counts as a Corner film

Review draft for the [scenarios](README.md#scenario-index). The [owner's contract](../CONTRACT.md) governs production. This page describes the current profile and the boundaries that a replacement has to explain. Numeric tests below describe today's implementation. Changing a creative rule, a delivery profile or an episode interface needs an explicit decision.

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
| Planned or unapproved production | Replace using current brief SHA | Changed brief. During production the prior version and shared wording survive. A planned revision uses today's template | Preview and save both refuse a missing or stale hash for an existing brief and a replacement request with no target. Save rechecks eligibility under lock |
| Script, actors and readings | Audition and choose | Compare measured alternatives. A zero-based pick and reason for every line bind options, variants and chosen recordings | Re-audition changed readings. Never recreate a missing take under a trusted old identity |
| Locked takes and scene | Compile, then mix | A timed board and performance, camera and motion tracks, subtitles, layer receipts and recoverable inputs | Correct directions, hooks or stale assets. A valid edit alone does not certify a mix |
| Ready sources | Prepare | Record selected sources, run preparation, record the compiled result if changed. Building just `prep` does not do those Git commits | Resolve conflicting staging in the episode. Shared uncommitted dependencies can prevent readiness. Other people's edits stay intact |
| Prepared scene | Workprint and review | Checked early cut with sound, supporting records and its input snapshot. Iterate independently of the owner | Fix the finding. Keep the early cut for comparison |
| Current preparation and checked early cut | Prepare with candidate | Pre-render checks, encode or validate reuse, verify actual movie, collect packet. A movie may exist while checks are running | Collect the final result. A failed or stopped review leaves no authority to release |
| Current full evidence | Review, finish card and notes, gate with full SHA | Read-only readiness check. Show the owner the identified movie and wait | Repair stale or incomplete evidence, review gaps and present uncertainty |
| Owner requests changes | Iterate | Preserve previous candidate bytes, re-evaluate affected evidence, show the changed movie with its own identity | If approval was recorded, only an explicit permitted withdrawal reopens work |
| Explicit approval for this SHA in chat | Release same SHA | Frozen inputs, verified delivery, committed records, tag and archive | Rejoin or recover with that SHA. Stop on contradictory identities |

The written brief calls for Story, Fixed, Flexible, References and Unresolved. See [gaps](findings.md) for how far validation actually goes. Changes to the brief or card do not by themselves prove a scene follows those changes.

Independent films share voice and whole-cut slots. A separate optional limit covers local transcription only while it runs. A cache hit needs no slot. The advisory listener keeps its own seats. Optional mesh checks can run serially or use a bounded number of workers. Production rendering still needs evidence of three workers and three readbacks. See [operations](features/09_operations.feature) and the [CLI guide](../../tools/corner/README.md).

## Episode and evidence identities

Paths here are relative to [corner/](../) or the selected episode. A checksum means SHA-256 of actual file bytes unless a record documents a different representation. Short hashes in digests are display aids.

| Record | How to use it | Rejection boundary |
|---|---|---|
| `contract.toml` | Schema 1, positive episode, `directed-v1`, `style-1`, definition and template fingerprints. Match names, values and types, heading, managed bytes and executable bits | Unsupported stamp, linked paths, changed managed runner or compulsory review |
| `PROMPT.md` | Whole-file hash for replacement. Shared-text marker checks generated wording separately from title and story | These hashes have no authority over movie release |
| `checks/night/options.json`, `take-decisions.json`, `approved.json` | Alternatives, clip evidence and optional word starts. Decisions cover the options hash, choices and reasons. The take lock binds take, path and digest | Stale selected recording or inconsistent choices require a new lock |
| `direction.json` | Version 2. Binds input and output hashes, selected tooling and recovery source per input. Untracked inputs have content-addressed copies in `checks/direction-inputs/` | Added watched input, changed or missing dependency, untrusted path, missing saved copy or mismatched tool |
| `prepared.json` | Binds direction to dialogue, atmosphere, foley, music, premix and final mix | A changed mix invalidates the preparation even when the board is unchanged |
| `checks/render.json` | Mode, movie, direction, audio, engine, settings, frames and pipeline evidence. Early cut has its own records under `work/early/night/` | Matching path or duration alone cannot justify reuse |
| `candidate.sha256` | Canonical full lowercase hash, two spaces and `episodes/partN/candidate.mp4`. Compare requested hash, path and file bytes | No abbreviated approvals. The sidecar alone supplies no permission |
| `checks/pre-render.json` and `checks/evidence-index.json` | Distinct scopes. Bind episode, sources, verification inputs, passed checks and evidence file hashes. Full proof includes the movie | A development pass, missing required check, changed output, runtime or plan cannot stand in for current proof |
| `checks/review-packet.json` and `.md` | Page must render from packet data and identify the candidate and evidence index | Manual edits or a different proof can invalidate the page. Notes are separate nonempty text under `## Candidate <full SHA>` |
| `checks/release/state.json`, `checks/release/approval.json` | Resumable stages and exact candidate, sidecar and source revision. The approval stage precedes the promotion record | Do not rebuild after release starts. The software cannot authenticate the owner's chat |
| `films/partN.checks.json` | Schema 2 for stamped deliveries. Approval, candidate, master, measured SHA, byte count and movie path agree. Binds durable manifest by hash | Historical layouts have separate readers. Never invent missing fields or rewrite old records to pass |
| Archived `checks/delivery.json` | Schema 2. Identifies source revision, movie, captions, contract, passed checks, environment, durable files and separate discard list | Match the original source ID before resolving its current Git ID. Verify blobs there, archived and saved files in their own stores and film under `films/`. Working proof is pre-cleanup only |

See [definition](../../tools/corner/cornerctl/directed-v1.json), [proof reader](../../tools/corner/cornerctl/production.py), [durable reader](../../tools/corner/cornerctl/durable.py) and an [actual record](../films/part28.checks.json). Receipts support reproducibility for declared material. These local files assume trusted operators and storage.

## Time and media profile

* **Clock.** For F frames, `1500 ≤ F ≤ 1800`, duration `F/30` seconds and `1600 F` samples per channel. Picture f corresponds to samples `[1600 f, 1600 (f+1))`. A take `[a,b)` touches frames `[floor(a/1600),ceil(b/1600))`. A gap counts from the preceding exclusive end frame. A line can specify at most one of gap, absolute frame or absolute sample. Starts never go backwards. Same-speaker occupied frames cannot overlap, even if the audio changes within a frame. A later overlapping speaker must declare interruption.
* **Board.** Positive contiguous shots begin at zero and end at F. A shot contains a line exactly when the two half-open intervals intersect. Offscreen speakers equal speakers less visible actors. Stable IDs, resolvable anchors, distinct shot and action names and finite camera and rig values are required. By default moves use the first and last pictures. A one-frame shot samples the start. A timed move uses two ordered pictures within the shot and holds its endpoints outside that interval. Vertical field of view is strictly between 0 and 180 degrees. An aim directly above, below or at the camera is invalid. See the [scene vectors](vectors/scene.json).
* **Performance.** Placement supplies a starting pose. A base hook can leave it, add offsets or supply a full row before profile rest and speech. Speech owns jaw, frication, rounding and width. A gesture may contribute on the same control and frame as another only with explicit additive blending for the later nonzero contribution. Silent-mouth action cannot intrude on speech. Seek order must not change the result. The [directing guide](../DIRECTING.md#the-scene-file) defines the vocabulary.
* **Text.** Exact script words and punctuation in order, with layout whitespace allowed. No pause dashes, including standalone hyphens. Word-internal hyphens work. Unsupported glyphs, impossible splits and unknown line overrides fail. At most two rows per cue. Automatic timing takes account of speech pauses, cuts, next non-overlapping speech and film end. Overlapping speakers can stack. A sample handoff inside one frame can shorten a caption by one frame. The SRT is timed on picture boundaries rounded to milliseconds. The player timing check requires error below 0.05 frame. Text is burned into previews and delivery. Render checks measure expected lettering contrast. An independent transcription of the pixels would require a separate check.
* **Sound.** Four finite float32 stereo layers at 48 kHz sum exactly to premix in the prescribed order. The PCM24 mix must have nonzero variation and normalized absolute peak below 0.89. Dialogue outside takes and violations of declared stem silence fail. Default minimum dialogue standard deviation per line is strictly above 0.055. Default measured speech lead over pauses when measurable is strictly above 10 dB. These last two are configurable per film. A voice-only opening is optional. Full decoded audio needs integrated loudness from −16.5 to −13.8 LUFS inclusive, true peak at most −1 dBTP, decoded padding difference at most 1024 samples and three active comparison windows in separate thirds. Every absolute lag is at most one sample and correlation at least 0.90.
* **Early audio check.** Preparation and whole cuts test a full-length AAC encode of the mastered mix before expensive checks and drawing. The probe shares the final loudness, peak and speech separation rules. The speech mask is the union of the exact take intervals after trimming AAC padding. Separation requires both regions. Cached measurements still face the current film limit. Beat previews stay accessible. Final checks still decode, synchronize, transcribe and screen the actual movie.
* **File.** MP4 with metadata before media, H.264 High, 720 × 1280, 30/1 fps, limited-range BT.709, yuv420p and AAC-LC stereo at 48 kHz. Streams start at zero. Video presentation timestamps must match the edit, each stream and the container must differ from expected duration by less than 2 ms. Require complete decode. The delivery profile checks actual x264 options for fast/CRF 15 and four-sample rendering. A 360 × 640 workprint uses a cheaper profile. A full-size look test is still a trial.

## Directing a scene with cues

A cue describes **when a result is wanted**. The motion can begin earlier and the result can persist after the cue's recorded end. A peak can therefore mean a hand arriving, a gaze landing or a mood becoming established. Read the [authoring examples](../DIRECTING.md#looks-hands-props-and-walks), [timing scenarios](features/02_performance.feature) and [acting scenarios](features/12_scene_cues.feature) together.

### One clock for dialogue, action and sound

* Name integer frames, `end`, `line.ID.start/end`, `shot.ID.start/end`, `cue.ID.start/peak/end`, `moment.NAME` or `word.LINE.token`. The slash separates alternative edges here. Named references take signed integer frame offsets. A moment can depend on another reference. Missing targets and circular timing fail. A hook can use `directions.when` to find the same frame during compilation or playback.
* A word name uses a lowercased whitespace token with punctuation and underscores removed. Number **every** occurrence of a repeated token from one, as in `word.all.that.2-3`. The unnumbered repeated token is ambiguous. For a word at `t` seconds in a take starting at sample `s`, its picture is `min(line.end − 1, floor((s + round(48000 × t)) / 1600))` before any reference offset. An event with no exact sample start uses its first frame × 1600.
* New auditions can retain aligned starts, in seconds, for each reading. Alignment requires at least half the written words to match. A word written or heard differently takes the start of the one heard in its place. Gaps can be interpolated and starts adjusted out of pauses. If no times were retained, a word anchor uses pauses and syllable weights from the trimmed recording. The [word timing notes](../engine/words.py) estimate errors of about three frames with measurement and up to roughly ten with the fallback. These are estimates. Check critical synchronization by ear and picture.
* A named gesture such as `bend` or `nod` takes either a duration in `hold` or a frame reference in `until`. With `until` it holds through that frame, then falls. Its exclusive end is `until + fall + 1` and must fit the film. `phrase` uses its own keys. For `look`, `feel` and `hand` a temporary cue gives way to the previous active state, or the underlying performance, with a transition. A later lasting cue supersedes the previous state. `until` cannot precede the peak or exceed the film length.
* The six scene verbs may have a lead or tail outside the film if their peak is in it. Public references and saved beats use the first visible frame and the exclusive end, clipped to the film before adding offsets. Motion keeps the full preparation and follow-through. If a cue end determines the film length, that edge must fit the resulting film. The older gestures still have to fit their entire interval.

### Actors, targets and movement

Use a distinct name for each actor, spatial mark and prop. A mark is a world point `[x,y,z]` in metres. An actor's `sit` or `stand` gives `[x,z,heading]` with 0 degrees facing +Z and 90 facing +X. A chair height goes with a seat. Surfaces describe rectangular tables with optional rotation. An unplaced actor can still obtain a full performance from episode code.

| Direction | Observable result | Limits or verification |
|---|---|---|
| `look` | Follow a person, body point, mark, prop, spot or world point. A two-number direction is angular. Eyes can lead the head and shoulders. A manner or deliberate `miss` or `cheat` changes the turn | Self by actor ID is refused. A null target releases the look. See gaze coverage below |
| `feel` and actor `idle` | Moods blend over time and affect face and posture. Strength scales the preset. Explicit values take precedence. Repeatable idle can add breath, sway, blinks and speech accents | A visible shot hold suppresses idle, including across joined holds. `life` from 0 to 1 changes that actor's idle. It does not stop recorded speech or all authored motion |
| `hand` | Left, right or both reach for a target with a grip, rest or take a pose. A hand follows the moving object during contact. A grip offset follows the object in local metres. Body lean can extend reach | Both hands gripping one prop need a solid. A named spot can identify a contact on a rotating object. A pose and a grip are alternatives |
| `move` | A prop can translate, turn, or follow a hand or another prop. `by` names its own spot to bring to the destination. `with` switches the leader at the anchor | The subject must be a prop. `with` excludes a simultaneous destination or turn. Only a drawn shape can supply the corresponding mesh contact evidence |
| `walk` | From a standing start, travel via waypoints or turn to face a heading or mark. `over` sets duration. The peak means arrival unless `leaving` selects departure. A walk can be in progress on frame zero | Consecutive walks for an actor must fit. A foot stays planted between steps. The walk channel supplies landing times for effects |
| `place` | The new position takes effect at the peak. With `over`, the actor rises or sits during the preceding frames | Requires an initial `sit` or `stand` in the actor profile. Explicit positions require a heading. A timed change can infer the other position along that heading. Only `sit` accepts `seat` |
| `bend` | Default bend adds 38 degrees of torso flexion and lowers the body 0.1 m with a 20-frame rise and fall at normal tempo | A gesture with the usual control conflicts and additive option |

**Inspection.** `direct actions` lists built-in choices. `direct N where` includes visible actors and eligible props by default. Set, stowage and whether the holder is drawn affect eligibility. Naming actors or props with `--on` requests only those subjects, including offscreen or pocketed ones. `direct N take ID` labels the source of take-relative word frames. For picks through that line it also projects the chosen reading onto the live sample clock, without a lock or compile. Both projections use the onset rule above, with sample zero for a standalone audition. See the [review examples](features/07_review.feature) and [CLI fields](../../tools/corner/README.md).

`direct N takes --timing` projects line spans using the production clock and flags undecided picks projected with take zero. A draft rehearsal can use that projection. The director can compare temporary cue or prop changes, inspect contacts or sample motion within one shot. Production still requires a lock. `direct N rehearse ID --captions` includes caption overlaps and neighbouring cut frames under the usual sheet limit. `reference find` identifies possible matches. `reference frames` checks the released movie against its recorded digest before supplying labelled pictures.

## What is examined

| Area | Current hard check | Advisory or outside scope |
|---|---|---|
| Scene | Real board and clocks, generated scenes, retiming, selected pictures and authored constraints. Normal directed checks repeat the first frame across a seek and reject solid frames. Deep probes also compare readback. Required cases cannot be waived as hypothetical | Sampled exposure risks warn. An obsolete saved frame beyond the end is tried at the new boundary. Explicit invalid probes still fail. Replay diagnoses saved cases only |
| Reach | Story checks sample the finished pose. A wrist or foot more than 12 mm from its expected target on a checked frame fails | Up to five visible samples per hand contact interval and nine per walking interval per side. A wrist reaching its target alone cannot prove fingertip contact |
| Contact | Sweep frames for auditable figures, authored pairs and automatic pairs. Reject excessive shoe penetration, costume defects or crossings beyond tolerance. Selected poses are also checked in Blender | Only relevant hands, visible people and drawn held props enter the automatic pairs. Hand against a steady grip is sampled every 15 frames. A touched prop without a registered drawing raises a warning |
| Faces | Declared sightlines retain their own frames and limits. Automatic gaze error must be strictly below 8 degrees plus the requested cheat. Required projections, principal eyes and visible speech are checked where applicable | Up to four settled samples per visible look interval per shot, filtered for hidden shots and projected eye centre. Null, purely angular and intentional nonzero miss targets supply no automatic sightline. Early subtitle coverage, encoded checks of flagged eye samples and targeted `direct N eyes` rechecks are advisory |
| Picture | Exposure, unexpected duplicates, near freezes and excessive non-cut change. Screen decoded captions on active frames and adjacent clear areas. Compare selected frames with live renders including shot starts, fastest motion and specified matches | A reasoned hold explains stillness. An unexplained second of stillness can warn. A declared hold cannot excuse visible motion missing from the encode. Reference comparisons are sampled |
| Speech | Recording identity, timing, valid signal, mix and sync. Local transcription is part of the pipeline | Suspect words and pauses prompt listening. A remote opinion is optional and fallible |
| Review | Current packet, nonempty hash-specific notes and finished card. Card needs title, story, cast, wardrobe and ending. Generated movie facts plus author facts fit 15 lines | The checks cannot judge narrative, taste, ownership, actual viewing or adequacy of the notes |

The [engine checks](../engine/check.py), [screening](../engine/screening.py), [scene checker](../../tools/video_check.md) and [directing exceptions](../DIRECTING.md#extra-checks) define measurement details. Treat image heuristics and algorithm thresholds as profile-specific. Owner-approved changes must retain a way to evaluate old evidence.

A range passed to `direct N trial` narrows eyeline and mesh probes. The story check still sees the whole scene. A generated retime checks timing, gestures and mouth ownership with final reaching and aiming disabled. Verification of real pose, contact and gaze remains separate. For a story-critical instant, add explicit frames, contact pairs or episode assertions.

## Historical source identity

The approval, card and durable manifest keep their **original** commit IDs. When reading sources, use the single recorded mapping in [history/commits.json](../history/commits.json) if present for that ID, otherwise use the original. The selected commit must exist. An archive check compares each Git-backed file's size and hash with its manifest entry. A wrong mapping cannot excuse different bytes. Missing sources or mismatches stop verification.

`evidence N --check-archive` checks the delivery first and, on success, names the usable source commit in the summary and returns its full ID in `source`. Part 16 has no approval commit. Parts 17–25 use mapped IDs here and Parts 26–28 resolve directly. The schema-2 archive check applies from Part 19. For Parts 16–18 a delivery result or a source lookup cannot establish that archive guarantee. See [L12–L15](features/08_release.feature) and the [measured results](evidence.md#delivered-movies).

## Delivery and interruption

Release has five logical steps. Approve records the named hash after checks. Promote binds it to the source and sidecar. Verify revalidates the existing proof and approval. Card fills in facts. Deliver publishes locally, commits records, archives, tags and verifies. Nothing re-encodes the approved bytes. The source revision on the card and the release commit on the tag have different roles.

| Last known fact | Safe interpretation |
|---|---|
| A worker is queued or running | Join compatible work. A wait that expires returns 5. A requested detach or stage can succeed with work still running. Do not signal a release to stop it |
| Recorded approval, no publication | Retry the same hash. Only the owner can withdraw that exact approval. Withdrawal preserves the record and reopens work |
| Manifest prepared or local files published, no release commit | Check matching journal, file identities, absence of conflicting staged work and durable material. A matching retry can undo its own partial publication and deliver again |
| Records committed, cleanup or archive rename incomplete | Verify the committed records, local bytes and durable files. Continue cleanup and archive without creating another release commit |
| Archive in place, tag or final check pending | Complete the matching tag and verification. Refuse conflicting tags or ambiguous archives |
| Verified | A matching retry can revalidate. Do not overwrite or withdraw a published movie |
| Mismatched journal, SHA, source, unknown layout or missing durable data | Stop and explain. Never infer permission from a successful earlier run |

The delivery journal is outside the live episode in `archive/corner-releases/partN.jsonl`. Publication can precede the commit. Any existing published movie, card, check record, tracked delivery or archive can block withdrawal. The current lock also prevents withdrawal mid-operation. Recovery tests cover specific interruption points. Arbitrary disk failures remain outside that evidence. Move scratch aside without overwriting existing discard entries. A consumed input takes precedence over its scratch location. No routine release uploads, deletes the discard pile or backs up large assets to Git.
