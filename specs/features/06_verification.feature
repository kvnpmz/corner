Feature: Demonstrate that checks belong to this episode and this movie

  # test_verify.test_dry_run_json_lists_argv
  # test_verify.test_only_selects_groups_in_order
  # test_verify.test_only_rejects_unknown_group
  @V01 @tested @porting @ignore
  Scenario: Inspect the verification plan
    Given a production with episode tests
    When a caller previews selected groups as JSON
    Then the planned checks and arguments are visible in execution order without running them
    And an unknown group is rejected

  # test_production.test_forced_reviews_and_probes
  # test_production.test_additional_review_is_required_even_if_a_previous_movie_exists
  @V02 @tested @porting @ignore
  Scenario: Add a review without weakening the baseline
    Given a production with the required reviews and a required local review
    When the local script is missing or a forced review is weakened
    Then verification cannot succeed even with a previous movie

  # test_verify.test_stops_at_first_failure_with_excerpt_and_location
  # test_verify.test_missing_pass_line_is_a_failure_with_hint
  # test_verify.test_an_earlier_failure_stays_on_record_and_mute_tests_are_named
  @V03 @tested @porting @ignore
  Scenario: Make a failed check actionable
    Given an ordered plan and a scene checker that exits zero without the required pass line
    When verification runs
    Then it stops at the failed step and reports the cause and how to investigate
    And ordinary tests that pass silently are distinguished from a missing required pass line

  # test_efficiency.test_only_declared_steps_and_unchanged_inputs_reuse
  # test_efficiency.test_failed_attempt_clears_previous_pass
  # test_efficiency.test_release_guards
  # test_efficiency.test_development_job_cannot_satisfy_fresh_request
  @V04 @tested @porting @ignore
  Scenario: Keep development reuse out of release
    Given a development check with declared inputs and outputs
    When verification runs in changed-only mode
    Then eligible unchanged work may be reused
    And a failed rerun invalidates the earlier pass
    And the development job cannot satisfy a fresh request or run release checks

  # test_verify.test_reuses_prechecks_and_full_proof_but_never_skips_preflight
  # test_efficiency.test_fresh_results_have_no_reuse
  @V05 @tested @porting @ignore
  Scenario: Reuse certified work at the right scope
    Given valid checks before drawing and then valid full movie checks
    When verification runs again with matching evidence
    Then matching checks may be reused but release preflight runs again
    And an explicit full verification runs the checks afresh

  # cornerctl/verifyrun.py main, cornerctl/production.py proof
  @V06 @observed @ignore
  Scenario Outline: Do not certify a partial or changing run
    Given an attempt to establish full evidence for the current candidate
    When <condition>
    Then the attempt cannot establish new full proof
    Examples:
      | condition                                                    |
      | only the standard and episode groups run                      |
      | sources change while the checks run                           |
      | the movie changes while the checks run                        |
      | a required passing step is omitted                            |
      | an output relied upon by a reused check changes during the run |

  # test_packet.test_page_separates_facts_gaps_and_open_points
  # test_packet.test_a_reused_check_keeps_the_warning_it_gave_when_it_ran
  # test_attempts.test_a_problem_that_only_left_the_check_is_not_called_fixed
  @V07 @tested @porting @ignore
  Scenario: Write an honest review packet
    Given a checked movie with warnings, incomplete coverage and previous findings
    When a packet is produced
    Then the movie identity, measured facts, open warnings and coverage gaps are distinguishable
    And the packet identifies automatic gaze, reach and steady grip checks as sampled
    And a reused check retains its warning
    And a problem dropped from coverage is not reported as fixed

  # test_packet.test_notes_belong_to_the_movie_named_above_them
  # test_preflight.test_packet_command_repairs_the_page_and_keeps_older_notes
  @V08 @tested @porting @ignore
  Scenario: Preserve feedback across versions
    Given notes under an older candidate hash
    When a packet for a new movie is generated twice
    Then earlier notes survive and the new heading is not duplicated
    And the old words do not satisfy review of the new movie

  # test_card.test_a_new_production_starts_unfinished
  # test_card.test_every_mistake_is_named
  # test_card.test_continuity_is_welcome_but_never_required
  @V09 @tested @porting @ignore
  Scenario: Require a finished story card
    Given a starter card with placeholders
    When the filmmaker checks the draft
    Then missing title, story, cast, wardrobe and ending facts need completion
    And continuity with an earlier film is optional

  # test_preflight.test_preflight_and_explain_are_read_only
  # test_preflight.test_card_notes_and_packet_must_describe_this_movie
  # test_preflight.test_edited_evidence_makes_the_packet_and_the_gate_stale
  # test_preflight.test_gate_names_study_folders_that_would_fill_the_archive
  @V10 @tested @porting @ignore
  Scenario: Predict release problems before requesting approval
    Given several outstanding problems including stale evidence and incomplete review
    When the filmmaker runs release preflight
    Then it reports actionable findings without repairing the production
    And the gate refuses until the evidence, packet, notes and card are current
    And an oversized study folder by itself is advisory

  # test_preflight.test_gate_names_the_movie_and_leaves_the_decision_to_the_owner
  # test_preflight.test_named_sha_must_match
  # test_preflight.test_sidecar_format_is_caught
  @V11 @tested @porting @ignore
  Scenario: Name the exact review movie
    Given a candidate with complete proof, card, packet and its own notes
    When the named full hash matches the movie bytes and correctly addressed sidecar
    Then the gate identifies the movie and leaves approval to the owner
    But a different hash or malformed sidecar prevents passage

  # test_scene_reuse.test_caption_preserves_staging_but_never_burned_text_or_changed_word_times
  # test_scene_reuse.test_missing_or_modified_proof_and_mesh_force_all_checks
  @V12 @tested @porting @ignore
  Scenario: Retain certified staging for a spelling change
    Given an unchanged performance with a revised subtitle
    When the build verifies the next cut
    Then it can keep the clearance and posed models from the last complete scene pass
    And it checks the new lettering, coverage, script and soundtrack
    But a changed pose file or damaged verification record prevents reuse

  # test_scene_reuse.test_static_lens_preserves_only_timing
  # test_scene_checks.test_retained_trials_still_check_mix_and_replay_saved_cases
  @V13 @tested @porting @ignore
  Scenario: A static lens adjustment leaves the timing trials intact
    Given that only a static camera changed
    When the build checks the cut again
    Then the generated timing trials can stand while the live scene and audio are checked again
    But saved counterexamples still run and a changed camera move needs new timing trials

  # test_production.test_production_checks_precede_long_trials_on_the_standard_build
  @V14 @tested @porting @ignore
  Scenario: Check the cast and clearance before the longer video probes
    Given the ordinary six checks before drawing
    When a build verifies the prepared direction
    Then clearance and model checks precede both video probes
    And a passing build still needs all six checks
