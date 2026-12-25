Feature: Let an operator or assistant act on reliable local state

  # cornerctl/contract.py emit, cornerctl/errors.py
  @O01 @observed
  Scenario Outline: Interpret an ordinary command outcome
    Given an ordinary Corner command finishes with <condition>
    When a caller reads its exit status and result token
    Then the exit code is <code> and the token is <token>
    Examples:
      | condition                | code | token   |
      | success                  | 0    | ok      |
      | a failed check           | 1    | fail    |
      | a usage error            | 2    | error   |
      | a safeguard refusal      | 3    | refused |
      | an environment error     | 4    | error   |
      | a wait expired mid-job   | 5    | running |

  # test_cli.test_help_default_and_json_contract
  # test_build.test_build_fail_excerpt_and_json
  # test_release.test_json_output_is_one_object
  @O02 @tested
  Scenario: Consume results without parsing prose
    Given a caller requests JSON
    When the command returns
    Then standard output contains one object with outcome and diagnostic fields
    And the ordinary command's summary is bounded even for a long failure

  # test_build.test_wait_zero_detaches_then_attach_waits
  # test_build.test_killed_waiting_cli_leaves_job_alive_and_result_collected_once
  # test_build.test_the_longest_wait_is_a_setting_and_the_message_names_no_tool
  # test_resources.test_deadline_is_pending_and_detach_is_explicit
  @O03 @tested
  Scenario: Rejoin instead of duplicating a long job
    Given a job is still running when its client stops waiting
    When the same episode and work are requested again
    Then the request joins that job and can collect its result
    And an incompatible writer for the episode is refused while the lock is held
    And a wait exceeding the configured maximum is a usage error
    And a positive wait expiring before completion or the requested stage returns exit 5 and state running
    But an explicit detach or zero-second job submission can succeed with state running

  # test_progress.test_each_stage_begins_once_and_never_goes_back
  # test_progress.test_a_wait_tells_each_stage_once_and_may_end_when_the_movie_is_written
  @O04 @tested @post28
  Scenario: Return to work during a build
    Given a candidate job in progress
    When the caller waits only until the movie stage
    Then stage announcements advance without repeating
    And success with state running still requires collecting the final check result

  # test_progress.test_stop_ends_the_job_with_everything_it_started
  @O05 @tested @post28
  Scenario: Cancel an ordinary build
    Given a running episode build with child processes
    When the filmmaker stops the build
    Then the build and its children terminate and the episode can take work again

  # cornerctl/commands/stop.py run
  @O06 @observed @post28
  Scenario: Protect a running release
    Given the active job is a release
    When the operator requests a stop
    Then the command refuses to terminate the delivery

  # test_brief_help.test_resume_scopes_recent_notes_to_the_selected_episode
  # test_brief_help.test_next_names_the_running_job
  # test_repairs.test_an_interrupted_delivery_says_the_same_everywhere
  # test_repairs.test_an_approval_of_other_bytes_is_for_the_owner
  @O07 @tested
  Scenario Outline: Resume in the right episode
    Given <state>
    When a new session asks for status and recovery guidance for that episode
    Then it sees <advice>
    Examples:
      | state                                    | advice                                          |
      | different episodes have review notes     | recent notes scoped to the selected episode     |
      | a job is already running                 | how to rejoin the job                            |
      | a matching delivery stopped partway      | how to continue with its approved hash           |
      | approval and available movie disagree    | a stop for the owner instead of a rebuild        |

  # test_catalog.test_words_find_guides_functions_and_earlier_films
  # test_efficiency.test_static_inspection
  # test_efficiency.test_bounded_pages_and_diffs
  # test_repo_map.test_selected_map_never_walks_sibling_slots
  # test_catalog.test_staging_page_uses_live_signatures_and_choices
  @O08 @tested @post28
  Scenario: Explore the code with bounded output
    Given an operator needs to find an existing capability
    When the operator searches help and inspects a Python definition
    Then the operator can find guides, functions and earlier examples
    And inspect paginated source or changes without executing the episode
    And generating an episode map does not scan sibling episodes
    And "corner help helpers" lists common staging signatures and choices from current engine source

  # test_cli.test_doctor_read_only
  # test_cli.test_doctor_fails_only_without_something_every_film_needs
  # test_cli.test_lint_report_and_doc_budgets
  @O09 @tested
  Scenario: Separate machine readiness from project fitness
    Given a workspace with a missing optional capability
    When the operator runs diagnostics
    Then the machine report can remain successful while naming the missing capability
    And lint reports the state of the guides independently

  # test_metrics.test_discover_matches_actual_kickoff_forms
  # test_metrics.test_backend_duration_survives_sleep_and_multiple_rollouts
  # test_metrics.test_wall_clock_fallback_flags_gap_and_needs_no_goose_mapping
  @O10 @tested
  Scenario: Estimate production cost without treating idle time as work
    Given local session fixtures containing production kickoffs, restarts and long gaps
    When the operator discovers sessions and measures a production
    Then matching sessions can be identified
    And recorded active time can be distinguished from a wall-clock fallback with a gap

  # cornerctl/commands/save.py run, cornerctl/saves.py save
  @O11 @observed
  Scenario: Retry a failed local source milestone
    Given the latest job for this project and episode recorded a failed milestone save
    When the operator retries that same step successfully
    Then a local recovery revision is available without moving HEAD or staging the user's work
    And an unrelated step is refused

  # test_ratchet.test_dry_run_review_and_new_baseline
  # test_ratchet.test_approval_delivery_and_existing_files
  @O12 @tested
  Scenario: Preserve an existing benchmark
    Given an eligible movie with verified evidence
    When the operator previews a benchmark recording
    Then no new benchmark is written
    And explicit recording cannot overwrite an existing one

  # cornerctl/commands/reference.py run
  @O13 @observed
  Scenario: Preserve the approved series look
    Given style-1 is the approved look
    When an operator requests automatic reference rendering or acceptance
    Then the retired operation refuses without changing the look
    And comparing live cuts does not approve a style

  # test_resources.test_queue_rejoins_and_failure_frees_the_slot
  # test_resources.test_queued_stop_never_launches_and_other_work_is_free
  # test_resources.test_bounded_queue_and_invalid_config
  # test_resources.test_interrupted_supervisor_does_not_free_a_live_command
  @O14 @tested
  Scenario: Coordinate auditions across episodes
    Given a voice job holds the one shared voice slot
    When another episode submits a voice job
    Then its job waits under its own episode lock and reports the holder
    And losing the supervisor alone cannot free the slot of a live command
    And a failed command frees its slot for a waiting job
    But a stopped or timed-out queue entry never launches its command

  # test_resources.test_policy_only_limits_heavy_jobs
  # test_resources.test_two_render_slots_and_one_independent_voice
  @O15 @tested
  Scenario: Limit whole cuts independently of voices
    Given two whole cuts occupy the default render slots
    When a third episode submits a whole cut and another submits voices
    Then only the third cut queues
    And workprints, looks, candidates and preparation with a candidate share the configured limit
    But ordinary prep and previews need no render slot

  # test_resources.test_take_reader_waits_without_starting_or_consuming_a_job
  @O16 @tested
  Scenario: Inspect takes during a new audition
    Given a previous audition exists and the next is in progress
    When the director asks for takes
    Then the reader waits within its budget without starting a job or consuming the writer's result
    And it returns the new takes on success, pending on timeout or failure on a failed audition

  # test_cli.test_iteration_is_scoped_to_the_live_cut_and_never_approves
  @O17 @tested
  Scenario: Carry a revision into a fresh conversation
    Given an unapproved candidate, a brief and review notes
    When the owner requests an iteration prompt with a new note
    Then the prompt carries the owner's words, current movie hash, story, fixed choices, references and recent notes
    And no approval is recorded
    And a frozen movie refuses an iteration prompt
