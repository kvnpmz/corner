Feature: Check the real edit, invented variations and authored constraints
  A successful scene check is evidence about the scene, before final movie review.

  # test_video_check.test_gap_and_missing_episode
  # test_video_check.test_renderer_agrees_with_edit
  # test_video_check.test_clock_with_duplicate_ids
  # test_video_check.test_subframe_mismatch
  @C01 @tested @porting @ignore
  Scenario Outline: Check the running scene against its saved edit
    Given the real scene has <fault>
    When scene checking runs
    Then it fails even if generated examples all work
    Examples:
      | fault                                              |
      | a gap in the shot list                             |
      | a rendered edit that disagrees with the saved one  |
      | duplicate line identifiers                         |
      | sample boundaries incompatible with frame timing   |

  # test_scene_checks.test_all_takes_without_mutation_and_short_lines
  # test_scene_checks.test_only_a_hypothetical_delay_can_cross_the_upper_limit
  # test_scene_checks.test_fixed_end_and_unexpected_errors
  @C02 @tested @porting @ignore
  Scenario: Explore timing without changing the real performance
    Given a valid film near its upper length limit
    When a trial lengthens a take beyond the allowed edit
    Then the hypothetical edit can be counted as unfit
    And the real schedule is unchanged
    And an unexpected error in a trial fails the check

  # test_scene_checks.test_gesture_peak_is_mandatory
  # test_scene_checks.test_detect_mouth_camera_and_mesh_damage
  # test_scene_checks.test_mix_duration_rate_channels_clipping_and_silence
  @C03 @tested @porting @ignore
  Scenario Outline: Look for lost performance
    Given <fault> in a scene under test
    When the relevant frame or track is examined
    Then the scene check fails
    Examples:
      | fault                     |
      | a missing gesture peak    |
      | a damaged speech curve    |
      | invalid camera data       |
      | invalid geometry          |
      | a clipped mix             |
      | a mix of the wrong length |

  # test_video_constraints.test_contact_shrinks_then_replays_only_the_saved_frame
  # test_video_constraints.test_signed_clearance_and_invalid_landmarks
  # test_video_constraints.test_ownership_handoff_and_missing_or_multiple_owners
  # test_video_constraints.test_eyeline_angles_and_degeneracy
  # test_video_constraints.test_continuity_compares_last_and_first_and_supports_intended_changes
  @C04 @tested @porting @ignore
  Scenario Outline: Add a measurable story constraint
    Given an episode supplies a named <rule> on real scene observations
    When the checker encounters <violation> on a required frame
    Then the named rule fails
    Examples:
      | rule       | violation                                      |
      | contact    | a gap beyond tolerance                          |
      | clearance  | a signed distance below the minimum             |
      | ownership  | no owner at the point of handoff                 |
      | eyeline    | a gaze outside the allowed angle                |
      | continuity | a jump above the limit across a designated cut  |

  # test_video_constraints.test_foley_fractional_clock_offset_and_missing_sound
  # test_video_constraints.test_retime_disproves_fixed_tail_and_stale_line_associations
  @C05 @tested @porting @ignore
  Scenario Outline: Demand a particular timing guarantee
    Given a required <rule> constraint
    When <violation>
    Then the constraint fails instead of discarding the case
    Examples:
      | rule     | violation                                            |
      | foley    | no sound onset is found for the requested frame       |
      | dialogue | a required timing change leaves stale shot membership |

  # tools/video_check.py scene_properties, render_probes, worker
  @C06 @observed @ignore
  Scenario: Extend the sample set
    Given the episode requests extra frame probes and a picture property
    When visual probing runs
    Then the requested frames join the film edges, cut boundaries and sampled frames
    And the property can reject the picture
    And an intentional solid frame needs an explicit allowance to pass the solid-frame check

  # test_video_check.test_cache_and_gpu
  # test_video_check.test_corrupt_cache
  # test_video_constraints.test_external_foley_input_invalidates_pass
  @C07 @tested @porting @ignore
  Scenario Outline: A previous scene pass must still apply
    Given a passing check is cached
    When <change>
    Then the earlier pass cannot substitute for the new check
    Examples:
      | change                          |
      | the graphics identity changes   |
      | a declared sound input changes  |
      | the saved result is corrupted   |

  # test_check_replay.test_replay_does_not_attach_to_a_gate_or_vice_versa
  # test_scene_checks.test_isolate_replay_between_episodes
  # test_video_check.test_rules_shrink_and_replay
  @C08 @tested @porting @ignore
  Scenario: Replay a saved failing case
    Given one episode has a failing example
    When the filmmaker requests replay
    Then the selected episode's failure can be reproduced in isolation
    And a replay job cannot satisfy a normal check request

  # test_scene_checks.test_readback_rejects_reordering_and_pixel_drift
  # test_production.test_seek_requires_exact_repeat_and_input_stability
  @C09 @tested @porting @ignore
  Scenario: Request pictures out of order
    Given the same prepared scene and rendering environment
    When a probe revisits frames after seeking elsewhere
    Then a reordered answer, changed repeat picture or changed input fails the probe

  # test_clearance.test_every_frame_with_grouped_frames_meshes_and_depth
  # test_clearance.test_a_declared_grip_fails_only_past_its_allowance
  # test_clearance.test_empty_declared_mesh_is_a_problem
  @C10 @tested @porting @ignore
  Scenario: A hand passes through a declared prop
    Given a grip with an allowed depth and two measured surfaces
    When every relevant frame is swept
    Then penetration beyond the allowance reports the pair, frames and depth
    And a missing surface cannot count as clear

  # test_clearance.test_shoe_contact_tolerance_in_metres
  # test_clearance.test_declared_floor_and_unaudited_figures
  # test_clearance.test_people_nobody_measures_need_a_reason_or_a_test_that_runs
  @C11 @tested @porting @ignore
  Scenario: Account for a character outside the standard shoe and costume checks
    Given a scene with a raised floor and a figure outside the standard audit
    When the production gates check visible figures
    Then shoes are measured relative to the specified floor
    And the unchecked figure needs an explanation or a substitute test that runs

  # test_production.test_early_sights_and_projections_fail_but_sampled_colour_warns
  # test_production.test_eye_and_pose_coverage
  @C12 @tested @post28 @porting @ignore
  Scenario: Distinguish bad staging from a warning about appearance
    Given a requested sightline and a visible principal face
    When the scene is examined early
    Then a failed gaze or required projection fails the check
    But a suspect sampled eye colour calls for review

  # engine/pose_checks.py models, engine/import_poses.py, cornerctl/production.py evidence
  @C13 @observed @ignore
  Scenario: Demonstrate that posed models survive export
    Given the production exports selected poses for independent import
    When a model is missing, its hash differs or imported bounds fail
    Then pose evidence cannot support verification

  # test_crew.test_the_eyeline_check_measures_every_look
  # test_crew.test_a_miss_a_cheat_and_the_way_back_are_kept
  @C14 @tested @post28 @porting @ignore
  Scenario: Add automatic gaze samples to declared sightlines
    Given a visible actor looks at a person, a prop spot or a mark
    When the film is screened
    Then settled looks contribute samples against the intended targets
    And a deliberate miss is excluded and a 20 degree cheat raises the limit to 28 degrees
    And hidden shots or eyes outside the picture suppress automatic samples
    And an explicit sightline still contributes its declared frames

  # test_crew.test_the_body_leans_only_as_far_as_the_hand_needs
  # test_crew.test_feet_stay_where_they_land_and_the_body_arrives_on_its_frame
  @C15 @tested @post28 @porting @ignore
  Scenario: Check where the finished pose actually reaches
    Given a reachable walk and an actor reaching for a cup
    When leaning is disabled and the cup is moved too far away
    Then the check reports the cue, hand and distance short of the target
    And a reachable pose and completed steps can pass

  # test_crew.test_checks_find_a_hand_through_what_it_holds_or_through_a_face
  # test_crew.test_checks_name_what_they_leave_out
  @C16 @tested @post28 @porting @ignore
  Scenario: Distinguish a measured clearance from a missing prop drawing
    Given the right hand grips the rim of a drawn cup between two people
    When automatic contact pairs are examined
    Then the hand can be checked against both heads and the cup
    And the cup can be checked against the holder's head and clothes
    And deliberate penetration of the cup or face is detectable
    When the cup has no registered drawing
    Then the gap in hand coverage names the cup

  # engine/production.py story, survey and clearance, engine/business.py check and crossings
  @C17 @observed @post28 @ignore
  Scenario: Combine the episode's extra checks with automatic checks
    Given the episode names additional contact pairs
    When production evaluates the scene
    Then both automatic and authored pairs can contribute clearance failures
    And reported reach failures block the story check
    And a missing drawing produces a coverage warning during clearance
    And the absence of a sampled failure does not establish clearance for every pair on every frame

  # engine/scene_checks.py Timeline.anchors and variation
  @C18 @observed @post28 @ignore
  Scenario: Limit the claims of a hypothetical retime
    Given an alternate edit with line, word, moment, shot and cue anchors
    When the timing variation passes
    Then the film end, shot starts and cue peaks agree with the checked references
    And the speech tracks and gesture conflicts have been checked
    But the resulting gaze, reach and contact still require checks on an actual performance
