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

  # test_audit.test_an_audit_writes_its_own_report_once_and_nothing_else
  # test_audit.test_a_batch_without_any_record_is_an_error
  @O18 @tested
  Scenario: Measure released films without touching them
    Given a batch of released films with their archives and chats
    When the auditor runs "corner metrics --audit" for the batch with a draft
    Then one new report appears in benchmarks with its tables filled in and its open judgments marked
    And no film, archive, chat database or metrics record changes
    And repeating the command never overwrites a report that somebody has worked on
    But a batch in which nothing can be measured is an error

  # test_audit.test_rounds_run_from_the_kickoff_to_the_release
  # test_audit.test_a_film_made_in_several_chats_is_one_production
  # test_audit.test_other_chats_and_later_rounds_are_named_but_not_counted
  # test_metrics.test_discover_matches_actual_kickoff_forms
  @O19 @tested
  Scenario Outline: Count the work that made a film and nothing else
    Given <chat>
    When the auditor measures that film
    Then its rounds are <treated>
    Examples:
      | chat                                           | treated                                      |
      | a chat that begins by making the film          | measured up to the one that released it      |
      | a fresh chat with notes or the approval        | measured as part of the same production      |
      | a planning chat, or another job on the film    | left out, with the chat named in the report  |
      | the owner's next question after the release    | left out, with their number in the report    |
      | an audit of the film                           | ignored                                      |

  # test_audit.test_a_wait_belongs_to_the_job_that_ran_and_a_queue_is_no_work
  # test_audit.test_tokens_looks_and_images_are_counted_from_the_steps
  # test_audit.test_every_call_gets_one_purpose
  # test_audit.test_work_beside_a_running_job_is_not_a_pure_look
  # test_audit.test_a_claude_session_keeps_its_rounds_steps_and_sleep_apart
  @O20 @tested
  Scenario: Say what an agent spent its time on
    Given a film whose voices stood in a queue and whose review movie rendered beside another film
    When the auditor measures its active time
    Then every second is either thinking or a wait for one named kind of work, with builds first
    And queued time is neither work of the job nor a build beside another one
    And a call that only asked about a running job is told apart from one that also did something

  # test_audit.test_what_a_film_said_in_cues_and_what_it_programmed
  # test_audit.test_a_helper_is_recognised_by_what_it_wraps
  @O21 @tested
  Scenario: Tell directing from programming
    Given a film with cues, untouched starter files, lines from an earlier film and code of its own
    When the auditor measures its production
    Then cues at named moments, reused lines, new lines and programming calls are counted apart
    And a small helper that two films named differently shows up as one recurring need
    But whether that code belongs in the engine is left open for the auditor

  # test_audit.test_older_rows_and_advice_travel_into_the_next_report
  # test_audit.test_the_kickoff_takes_whole_released_batches
  @O22 @tested
  Scenario: Take up where the last audit stopped
    Given an earlier report with baseline rows and ranked advice
    When the auditor starts the next batch
    Then the batch before it is measured again by the same rules
    And the older rows travel into the new report, with every piece of advice waiting for a verdict
    And "corner prompt audit" offers all films released since, or names those not released yet

  # AUDITING.md
  @O23 @policy
  Scenario: Explain a batch and stop
    Given a draft report with measured tables
    When the auditing agent completes it
    Then facts, estimates and causes that the records cannot settle are told apart
    And custom code is judged by what it was for, never as a fault or a measure of quality
    And the owner gets the big picture in everyday words with a few ranked changes
    And nothing is repaired, rendered, released or committed without a new request

  # test_resources.test_quota_bounds_worker_counts
  # test_resources.test_capacity_fallbacks
  # test_resources.test_capacity_monotonicity
  # test_clearance.test_forked_workers_match_one_process
  # test_movie.test_no_fork_with_live_threads
  @O24 @tested
  Scenario: Choose mesh workers from available processor time
    Given twelve visible processors and a quota of 800000 per 100000
    When the operator selects quota sizing
    Then the budget is eight and an ordinary sweep uses at most four workers
    And a tighter ceiling or fewer chunks can lower the count
    And serial and forked sweeps agree on findings in frame order

  # test_resources.test_policy_routing
  # test_resources.test_configuration_validation
  # test_resources.test_invalid_limits_never_launch
  # test_resources.test_disabled_and_two_slots_allow_concurrent_batches
  @O25 @tested
  Scenario: Validate limits before starting work
    Given a command with an invalid worker count, admission limit, sizing policy or chip for the transcriber
    When the caller submits it
    Then Corner returns usage error 2 without launching it
    And with valid settings zero transcription slots disables admission and two allow concurrent batches

  # test_resources.test_shared_transcription_across_jobs
  # test_resources.test_cache_hit_needs_no_admission
  @O26 @tested
  Scenario: Coordinate local recognition across films
    Given an audition holds the single local recognition slot
    When another film asks for transcripts
    Then a missing answer waits for the slot and the nested wait is visible
    But a cached answer needs no admission
    And a nested call can use the reservation its caller holds

  # test_resources.test_transcription_stop_and_timeout
  # test_resources.test_clean_verification_deadline_bounds_nested_recognition
  # test_resources.test_transcription_survives_supervisor_loss
  @O27 @tested
  Scenario: End recognition without leaving a program or admitting extra work
    Given a film needs a transcript
    When admission expires or its queued job is stopped
    Then the transcriber never starts
    And a verification step deadline bounds both admission and inference
    And a running transcriber keeps its reservation if the job supervisor dies
    But stopping the running job ends it and frees the slot

  # test_resources.test_rehearsal_beside_writer
  # test_resources.test_two_render_slots_and_one_independent_voice
  @O28 @tested
  Scenario: Keep interactive direction independent
    Given an episode writer is active
    When the filmmaker rehearses a frame beside it
    Then successful and failed rehearsals are recorded separately
    And the writer continues
    And a beat preview needs no whole-cut slot

  # test_resources.test_resource_timings_separate_queue_and_execution
  # test_audit.test_nested_resource_waits_are_not_counted_twice
  # test_audit.test_measured_queue_wins_over_log_and_unstarted_job_has_no_work
  @O29 @tested
  Scenario: Account for a job once
    Given a job has explicit admission and work timings and a listener waits inside it
    When the auditor reads the job alongside older records and synchronous command results
    Then explicit timings take precedence over log estimates
    And a nested wait adds no time to the parent or its queue
    And a command already measured under its run ID is counted only once
    And an interrupted request that never started has no execution time

  # test_voices.test_nano_never_moves_to_the_processor_by_itself
  # test_cli.test_doctor_names_the_chip_the_transcriber_really_loads_on
  # test_resources.test_cache_hit_needs_no_admission
  @O30 @tested
  Scenario: Keep the transcriber on the chip that was chosen
    Given corner.toml puts the transcriber on the graphics chip
    When the chip or its driver is missing, or an outside setting points at the processor
    Then transcription stops with an error and never moves to the processor by itself
    And corner doctor loads the model and names the chip it is really on
    But transcribe_backend "cpu" chooses the processor
    And an answer saved from one chip is never used for the other
