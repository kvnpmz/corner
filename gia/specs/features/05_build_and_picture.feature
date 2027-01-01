Feature: Produce and inspect a cut without losing previous work

  # test_direct.test_out_of_range_edit_never_replaces_a_good_conform
  # test_direct.test_failed_publication_rolls_back
  @B01 @tested
  Scenario: Keep the last valid edit when compilation fails
    Given an existing compiled edit
    When a new edit is out of bounds or a handled error occurs replacing the edit bundle
    Then the previous compiled outputs survive
    And the failed attempt is not a successful preparation

  # test_direct.test_prepare_commits_only_the_episode_before_final_prep
  # test_direct.test_parallel_preparations_and_local_cue_correction
  @B02 @tested
  Scenario: Prepare independent episodes in one checkout
    Given changed sources for two episodes and unrelated work
    When the filmmakers prepare their respective edits
    Then each changed episode records its own sources before its generated edit
    And each commit is confined to that episode
    And unrelated staging and unstaged changes survive
    And repeating unchanged preparation creates no extra source or conform commit

  @PrivateEdits @tested
  Scenario: Keep the promoted studio's edits out of Git
    Given changed sources for two episodes and unrelated work
    And the studio stores its edits privately
    When the filmmakers prepare their respective edits
    Then Git contains only source files for both films
    And unrelated staging and unstaged changes survive
    And repeating unchanged preparation creates no extra source or conform commit
    And changing a private subtitle or its recovery copy invalidates the edit

  # engine/directed.py saved_inputs, fingerprint, cornerctl/production.py sources
  @B03 @observed @ignore
  Scenario Outline: Refuse stale preparation
    Given an edit prepared against identified inputs and tools
    When <change>
    Then the old receipts cannot support a fresh production proof
    Examples:
      | change                                             |
      | a take's recovery copy is lost                     |
      | a declared music file changes                      |
      | a new file appears in the episode's media folder  |
      | a shader changes                                   |
      | a required stem no longer matches its receipt      |
      | a tool included in the preparation changes         |

  # engine/render_cut.py main, render, engine/presets.py encode
  @B04 @observed @ignore
  Scenario Outline: Keep trial outputs apart
    Given a prepared production with the prerequisites for <kind>
    When the filmmaker renders a <kind>
    Then its picture size is <size>
    And its destination within the episode is <destination>
    Examples:
      | kind      | size     | destination                    |
      | workprint | 360x640  | work/early/night/workprint.mp4 |
      | look      | 720x1280 | work/look/night.mp4            |
      | candidate | 720x1280 | candidate.mp4                  |

  # engine/render_cut.py checked_preview, main, engine/screening.py workprint
  @B05 @observed @ignore
  Scenario: Require an earlier checked cut
    Given the candidate's edit is prepared and committed
    When the workprint is missing or its decode or audio evidence names different bytes
    Then candidate rendering is refused
    And a full-size look alone does not satisfy the prerequisite

  # test_production.test_interrupted_candidate_review_reuses_only_an_intact_encode
  # test_production.test_preserve_and_refuse
  @B06 @tested
  Scenario: Recover from interruption after encoding
    Given a finished candidate whose review was interrupted
    When the filmmaker retries with identical inputs and intact movie and render records
    Then review can continue on that encode
    But a changed movie is ineligible for reuse
    And preserving an older version must not overwrite conflicting saved bytes

  # test_movie.test_order_and_slot_reuse
  # test_movie.test_mesh_failure_propagates
  # test_movie.test_encoder_order_and_failures
  # test_movie.test_production_cannot_silently_render_sequentially
  @B07 @tested
  Scenario: Preserve presentation order under load
    Given geometry for multiple pictures is in flight
    When the rendering stages progress at different speeds
    Then pictures reach the encoder in the requested order
    And geometry or encoder failure propagates
    And the current production profile rejects a silent fallback to sequential rendering

  # test_movie.test_native_geometry_matches_numpy
  # test_movie.test_oversize_or_nonstandard_mesh_keeps_precision
  # test_movie.test_portable_readback_order_flip_and_cleanup
  @B08 @tested
  Scenario: Optimized and portable drawing agree
    Given the same supported geometry and ordered readback requests
    When optimized and reference paths are compared
    Then the geometry agrees within its numerical test tolerance
    And oversized or nonstandard geometry keeps its precision
    And the returned pictures preserve orientation and order

  # engine/check.py streams, decode, engine/presets.py delivery, engine/screening.py review
  @B09 @observed @ignore
  Scenario: Check one full-quality delivery file
    Given a completed candidate for a 1568-frame film
    When its streams and render evidence are checked
    Then it has 1568 decodable upright 720 by 1280 H.264 High yuv420p BT.709 pictures at 30 fps
    And AAC-LC stereo sound at 48000 Hz
    And both start at zero with continuous video timestamps and fast start
    And delivery encoder settings and four-sample rendering are confirmed

  # test_ratchet.test_exact_limits_and_just_outside
  # test_ratchet.test_nonfinite_audio_missing_windows_and_invalid_clocks
  # test_diagnostics.test_loudness_sync_and_picture_fail_together
  @B10 @tested
  Scenario Outline: Apply sound limits to otherwise valid evidence
    Given three distinct valid sync windows
    When integrated loudness is <LUFS>, true peak is <dBTP>, maximum absolute lag is <samples> and minimum correlation is <correlation>
    Then sound evidence <result>
    Examples:
      | LUFS   | dBTP  | samples | correlation | result |
      | -16.5  | -1    | 1       | 0.90        | passes |
      | -13.8  | -1    | 0       | 1           | passes |
      | -16.51 | -2    | 0       | 1           | fails  |
      | -13.79 | -2    | 0       | 1           | fails  |
      | -15    | -0.99 | 0       | 1           | fails  |
      | -15    | -2    | 2       | 1           | fails  |
      | -15    | -2    | 1       | 0.899       | fails  |

  # test_ratchet.test_catches_regressions_even_if_engine_status_says_pass
  # test_ratchet.test_nonfinite_audio_missing_windows_and_invalid_clocks
  @B11 @tested
  Scenario: Recheck measurements independently of the pass label
    Given a report labelled pass
    When its clock is inconsistent, a sync window is missing or a measurement is nonfinite
    Then the report is not accepted as passing evidence

  # test_stillness.test_an_undeclared_still_is_shown_and_never_fails
  # test_stillness.test_a_declared_hold_covers_only_what_it_names
  # test_stillness.test_a_movie_that_stopped_fails_even_inside_a_declared_hold
  # test_subtitles.test_text_hides_neither_a_frozen_nor_a_black_picture
  @B12 @tested
  Scenario Outline: Distinguish deliberate stillness from a lost picture
    Given <picture>
    When the picture is checked separately from the captions
    Then <result>
    Examples:
      | picture                                                        | result                                  |
      | an undeclared one-second still with no expected motion         | flag it for review without failing it   |
      | the same still fully covered by a reasoned hold                | suppress the undeclared still warning   |
      | a hold where fresh reference pictures show lost visible motion | fail the screening                      |
      | a black frame with white subtitles                             | flag exposure                           |

  # engine/screening.py review, engine/check.py picture
  @B13 @observed @ignore
  Scenario: Screen the encoded result against the scene
    Given a fully decoded movie and identified comparison frames
    When a required live reference differs beyond the allowed picture limits
    Then screening fails on the affected frame
    And an unexpected duplicate, near freeze, suspect exposure or excessive non-cut change fails movie checks

  # test_movie.test_cache_integrity_inputs_and_bypass
  # test_movie.test_a_fresh_check_asks_again_and_forgets_nothing_else
  # test_movie.test_only_new_bytes_and_new_judges_are_asked
  @B14 @tested @post28
  Scenario: Reuse only matching measurements
    Given a prior set of measurements for exact inputs and a particular measuring program
    When a measurement is requested again
    Then unchanged inputs can reuse their answers in request order
    And changed inputs, a changed program, damaged cache or forced freshness require new answers
    And forcing a fresh check of one item need not discard other usable answers

  # test_movie.test_an_answer_still_in_use_is_never_dropped
  @Q04 @tested @post28
  Scenario: Keep every answer needed by the current batch
    Given four measurements A through D and room for three unused answers
    When the next request is for A, E and A in that order
    Then only E needs a new measurement and both copies of A are returned in order
    And a batch larger than the unused allowance can itself be reused intact

  # engine/ensemble/studio.py scene, shades, under and SHADOWS
  @B15 @observed @ignore
  Scenario: Ground actors and props on a fixed set
    Given a set with contact shadows enabled and tagged horizontal surfaces
    When a person rises from a bench and a prop rests on a desk
    Then the seat shadow fades as the person stands and the foot shadows follow the soles
    And the director can place a separate shadow beneath the prop at desk height
    And the surface shader leaves untagged surfaces alone

  # test_production.test_encoded_audio_fails_before_drawing
  # test_production.test_current_preparation_checks_levels_and_beats_remain_available
  # test_production.test_real_aac_probe_and_final_review_are_independent
  @B16 @tested
  Scenario: Catch an unacceptable soundtrack before drawing a whole cut
    Given a mastered mix that would fail encoded level checks
    When preparation or a whole cut checks the mix
    Then applicable loudness, peak and speech separation failures are reported together
    And whole-cut verification and drawing need not start
    But a beat remains available for diagnosis
    And a successful probe never substitutes for final movie decoding

  # test_cut_checks.test_count_across_cuts_excludes_inserts_and_offscreen_speech
  # test_cut_checks.test_caption_exclusion_agrees_with_screening
  @B17 @tested
  Scenario: Catch a cut that leaves too little of a spoken line on screen
    Given a speaker with seven visible frames across two shots and a hidden insert
    When a workprint or candidate build applies the standard mouth check
    Then it stops before drawing the movie and names the line, shots and count
    And the early and decoded counts use the same speaker, hidden shot and subtitle rules
    And an eighth visible frame satisfies only the length requirement

  # test_cut_checks.test_changed_shot_and_shared_edit
  # test_cut_checks.test_motion_resets_at_cuts_and_handles_long_shots
  # test_cut_checks.test_only_passed_pictures_advance_the_comparison
  # test_cut_checks.test_failure_ends_the_sibling_before_rendering
  @B18 @tested
  Scenario: Stop a revised cut at a jump inside a changed shot
    Given an earlier picture passed and a later failed attempt left it as the comparison
    When the build scans the changed shots alongside the first checks
    Then it ignores cuts and the subtitle areas on both pictures
    And excessive change stops the build and identifies the shot and frames
    And a first workprint needs no comparison

  # test_production.test_sound_only_reuse_requires_checked_video_and_exact_caption
  # test_movie.test_new_master_over_checked_picture_matches_full_encode
  # test_scene_reuse.test_music_level_alone_preserves_picture
  @B19 @tested
  Scenario: Keep the checked picture when only the mix changes
    Given a passing movie whose picture inputs and burned captions are unchanged
    When the build receives a new master
    Then copying the checked video and encoding the new sound produces the bytes of a full encode
    And the video keeps the fast preset at CRF 15 with AQ strength 0.6
    And the new movie must pass review
    But a changed renderer, subtitle, movie or missing proof requires a fresh picture

  @B20 @tested
  Scenario: Change the delivery preset after a candidate has been encoded
    Given a finished candidate whose review was interrupted
    When the project switches from fast to tuned veryfast delivery
    Then the old candidate cannot be reused under the new preset
    And the replacement uses veryfast at CRF 15 with subme 3 and looks ahead 20 frames
    And the workprint still uses superfast

  @Marv67 @tested
  Scenario: Keep the approved Marv from Part 67 onward
    Given Marv and Gus in the same staged shot for Parts 66, 67, 68 and 100
    When the camera follows Marv and the renderer dresses both agents
    Then Part 67 uses the approved face and upper back with matching head marks
    And later parts keep the same Marv while Part 66 and Gus remain unchanged
