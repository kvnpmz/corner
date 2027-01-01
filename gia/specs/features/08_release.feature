Feature: Deliver approved bytes once and recover safely
  Real approval is a human act. Automated examples use synthetic movies,
  a private Git repository and simulated authorization.

  @L01 @tested
  Scenario Outline: Recognize the only authority to release
    Given a gated candidate
    When the filmmaker receives <message>
    Then the filmmaker <action>
    Examples:
      | message                                                    | action                             |
      | silence                                                    | waits                              |
      | praise without a full hash                                 | waits                              |
      | approval for a previous version                            | does not release the new version   |
      | an agent's approval including the full hash                | waits for the owner                |
      | explicit owner approval for this episode and its full hash | may release exactly those bytes    |
      | a hash without an approval                                 | waits                              |
      | owner approval of another episode                          | waits                              |
      | owner approval followed by changed bytes                   | does not release the new version   |
      | owner approval followed by stale review evidence           | does not release the new version   |

  # test_production.test_no_approval_from_sidecar_and_no_release_writes
  # test_release.test_promote_needs_approval
  # test_release.test_approval_needs_notes_about_this_exact_movie
  @L02 @tested
  Scenario: Evidence alone cannot promote a candidate
    Given a candidate with a matching checksum file
    When promotion is attempted without recorded approval
    Then promotion is refused
    And approval without review notes for that exact candidate is also refused

  # test_release.test_dry_run_plans_and_writes_nothing
  # test_release.test_full_release
  # test_release.test_final_card_adds_movie_facts_and_keeps_the_filmmakers_words
  @L03 @tested
  Scenario: Complete a release
    Given a reviewed, committed production with a matching approved hash
    When the operator previews release and then releases that hash
    Then the preview creates no approval or delivery
    And the released MP4 is byte-for-byte the candidate
    And the final card retains the filmmaker's words and adds verified movie facts
    And the release tag points to the commit with the card and check record
    And the MP4 stays out of Git and the live production moves to its archive

  # test_release.test_modified_candidate_blocks_delivery
  # test_release.test_wrong_sha_refuses
  # test_release.test_engine_source_change_still_refuses
  # test_release.test_sources_changed_after_the_approval_stop_the_release
  # test_release.test_delivery_refuses_new_unverified_media
  # test_release.test_ship_preserves_existing_files_and_episode
  @L04 @tested
  Scenario Outline: Fail closed on conflicting evidence
    Given a production approaching release
    When the release encounters <conflict>
    Then delivery is blocked and existing unrelated files are preserved
    Examples:
      | conflict                                     |
      | a different named hash                       |
      | different candidate bytes                    |
      | an engine source change                      |
      | episode sources changed after approval       |
      | new unverified media                         |
      | an existing delivery destination             |

  # test_release.test_a_folder_that_cannot_take_the_files_stops_before_anything_is_published
  # test_discard.test_both_folders_have_to_be_real_and_on_one_disk
  @L05 @tested
  Scenario: Check the storage destinations first
    Given the archive or discard destination is linked, on another filesystem or blocked by a file
    When release tries to deliver
    Then it stops before publishing the film

  # test_discard.test_an_input_is_archived_wherever_it_lies
  # test_release.test_a_release_archives_the_record_and_sets_the_rest_aside
  # test_recovery.test_a_move_to_discard_stops_halfway_and_goes_on_without_replacing_anything
  @L06 @tested
  Scenario: Preserve inputs even in scratch locations
    Given an input used by the film lies among disposable work and a discard name already exists
    When release files the production away
    Then the input is retained with the durable materials
    And disposable files move aside without replacing earlier files
    And an interrupted move can finish without losing a distinct copy

  # test_recovery.test_only_the_approved_movie_can_be_withdrawn_and_its_record_is_kept
  # test_recovery.test_withdrawal_after_an_undone_delivery_closes_its_journal
  # test_recovery.test_a_published_film_keeps_its_approval
  @L07 @tested
  Scenario: Withdraw before publication
    Given the owner retracts approval before the movie is published
    When the operator withdraws the exact recorded hash
    Then the approval history is kept and the production reopens
    And another release requires fresh approval
    But withdrawal of the wrong hash or a published film is refused

  # test_recovery.test_interrupted_before_commit
  # test_release.test_commit_failure_keeps_inputs
  @L08 @tested
  Scenario: Restart after local publication before the release commit
    Given delivery stopped after creating local release files and before committing the records
    When the operator retries with the same hash and unchanged matching files
    Then delivery can finish with a single tagged release
    And a failed commit preserves the production inputs

  # test_recovery.test_committed_records_await_archive
  # test_recovery.test_cleanup_recovery
  # test_recovery.test_rename_recovery
  # test_recovery.test_tag_recovery
  # test_recovery.test_resume_after_unrelated_commit
  @L09 @tested
  Scenario Outline: Resume after the record is committed
    Given delivery stopped at <boundary>
    When the operator repeats release with the matching hash
    Then the original release commit and exact local movie are retained
    And archiving and tagging finish without including unrelated work
    And another identical retry creates no additional release commit
    Examples:
      | boundary                    |
      | release commit              |
      | scratch cleanup             |
      | archive rename              |
      | tag creation                |

  # test_recovery.test_missing_durable_file_is_fatal
  # test_recovery.test_foreign_release_tag_is_preserved
  # test_recovery.test_resume_checks_the_local_movie_against_the_committed_record
  @L10 @tested
  Scenario Outline: Stop ambiguous recovery
    Given a release was interrupted after committing
    When recovery encounters <problem>
    Then it refuses to claim a verified delivery or replace conflicting material
    Examples:
      | problem                      |
      | a missing durable file       |
      | a conflicting tag            |
      | a changed local movie        |

  # test_release.test_two_episodes_release_at_the_same_time
  # test_release.test_second_release_refuses_while_locked
  @L11 @tested
  Scenario: Release concurrently
    Given two ready episodes with unrelated hashes
    When their releases overlap
    Then each has its own release record and movie
    And a second simultaneous writer for the same release is refused

  @L16 @tested
  Scenario: Leave each released film where the owner picks it up to post
    Given a reviewed, committed production with a matching approved hash
    And an outdated copy of it in the folder for posting
    When the operator releases that hash
    Then the folder for posting holds the released movie under its part number
    And repeating the release after the owner deleted that copy does not bring it back
    And a folder that cannot be written is reported without stopping a release

  # test_ratchet.test_delivery_checks_movie_without_archive
  # test_production.test_unstamped_16_is_historical_only
  @L12 @tested
  Scenario: Inspect a delivery without reopening production
    Given a released movie with check records but no accessible archive
    When its delivered bytes are verified
    Then delivery can be confirmed separately from archive recoverability
    And historical evidence cannot authorize a new production under that number

  # test_sources.test_the_sources_of_every_released_film_are_in_this_repository
  # test_sources.test_a_record_finds_its_commit_under_the_new_id
  @L13 @tested @post28
  Scenario: Locate the source of a release after Git history changes
    Given the approval names the original source commit
    When the repository looks up that commit
    Then a recorded replacement ID is used if present and otherwise the recorded ID is used
    And the resulting commit must exist
    And an unresolved ID points the operator to release history

  # test_sources.test_an_archive_is_still_compared_with_the_exact_sources
  @L14 @tested @post28
  Scenario: Preserve source integrity when a commit ID changes
    Given a durable manifest names the same original commit as the release
    And that commit has a new ID in this checkout
    When the archive is verified against the mapped commit
    Then matching Git file bytes pass and the resolved source ID is returned
    And a mismatched source file still fails with its path

  # cornerctl/commands/evidence.py run, cornerctl/durable.py verify, local Parts 16 through 28
  @L15 @observed @post28 @ignore
  Scenario Outline: Report the extent of local recovery evidence
    Given intact movie bytes and release records for <parts>
    When the operator asks for the local archive check
    Then the result is <result>
    And the check leaves the recorded identities and delivered movie intact
    Examples:
      | parts | result                                                   |
      | 16–18 | refusal because this historical record lacks a manifest  |
      | 19–25 | a verified archive naming the mapped source commit       |
      | 26–28 | a verified archive naming the unchanged source commit    |
