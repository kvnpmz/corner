Make The Corner Part {{N}} in /workspace/corner. Start with this brief, FILMMAKING.md and REPO_MAP.txt. Use the map to choose relevant source files. After a fork, `python3 -B repo_map.py {{N}}` prints this episode's map. After an interruption, recover the current state with `corner status {{N}} --resume`. The interview is complete. Use the workspace make-the-film skill autonomously through steps 1–4 and stop at a checked full-resolution review candidate. Reserve step 5 for the single release gate below. No intermediate approvals or chat retrieval.

# The Corner • Part {{N}}

## Episode specifics

**Working title** • {{title}}

{{premise_tone_and_character_focus}}

Tell a complete story in 50–60 seconds. Hard cap 1,800 frames at 30 fps. Let performance set the cut and shot count.

### Opening

{{opening_picture_speaker_exact_hook_and_delivery}}

{{opening_timing_sound_boundaries_and_decoded_checks}}

### Story and performance

{{fixed_decisions_exact_words_pronunciations_and_permitted_fallbacks}}

{{ordered_beats_working_dialogue_performance_blocking_and_flexibility}}

{{last_image_payoff_and_what_must_stay_open}}

Write episodes/part{{N}}/SCRIPT.md before final blocking. Give lines and actions stable IDs. Board provisionally, audition, then conform once from samples. Track speaker, visible cast, action, expression, eyeline and camera independently.

### Continuity to inspect and honour

Read {{previous_card_and_script}} and verify {{previous_master}} against its recorded SHA-256. Watch {{ending_range}} with sound and replay silently for screen direction. Use zero-based inclusive viewing ranges and exclusive JSON ends.

{{handoff_geography_cast_wardrobe_objects_owners_and_unresolved_threads}}

{{specific_earlier_callbacks_and_source_pointers}}

### Cast and reference direction

{{new_or_changed_roles_design_voice_motion_and_matched_proofs}}

{{reference_paths_priority_timecodes_and_usage_limits}}

Study the moving sources and complete audio locally. Build original models and performances. Keep reference footage, faces, music and recordings out of the film.

### Picture ambition

{{visual_priorities_staging_lighting_and_approved_appearance_controls}}

{{episode_specific_tests_evidence_and_release_notes}}

## Reusable production instructions

Use the directed workflow from shot one. After the required reads and Git check, run `corner fork {{N}}` and read `DIRECTING.md` and `CONTRACT.md`. Write `episodes/part{{N}}/cues.json`, keep custom blocking in `episodes/part{{N}}/blocking.py` and draw the compiled performance in `episodes/part{{N}}/staging.py`. The CLI runs the parallel movie pipeline automatically. Open the graphics context in `stage` and pass `readback` through `draw`. Use `**actor / id** Caption` in SCRIPT.md, voices.json, the shared cast and the mix.py and craft.py hooks. Run `corner build {{N}} voices`, audition with `corner direct {{N}} take ID` and `corner listen`, then lock with `corner build {{N}} approve`. After locking takes use `corner build {{N}} prep` and `corner direct {{N}} preview ID`. Keep all independent checks. Review the workprint before the automatic candidate verification. Inspect `corner evidence {{N}} --check-audio`, `corner ratchet {{N}}` and the full movie. Declare the person, prop and vehicle pairs that must stay apart in `craft.crossings`. In the round 1 report, list every crossing the clearance gate found with its frames and how you fixed it, or say it found none.

Use `episodes/part{{N}}/` for this episode and `library/` for shared assets. Check `episodes/part{{N}}/EPISODE.md` for the episode number. Follow `/workspace/corner/CONTRACT.md` to the letter for the shared process, commands, waiting rules, evidence, the Tier 1 SHA gate and Tier 2 release.
