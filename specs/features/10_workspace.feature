Feature: Protect data in independent workspace utilities
  These examples use temporary files and synthetic sessions.
  None of these operations is part of releasing an episode.

  # test_move.test_move_commit_and_undo_return_everything
  # test_move.test_undo_refuses_when_a_later_commit_changed_the_files
  # test_move.test_undo_refuses_a_replaced_untracked_file
  # test_move.test_delete_needs_yes_and_refuses_tracked_files
  @W01 @tested @porting @ignore
  Scenario: Move files with a way back
    Given an inventory of tracked and local files below a temporary root
    When a logged move is undone with its matching commit
    Then unchanged material can be restored
    And conflicting later edits or a replaced untracked file stop unsafe undo
    And a delete request needs explicit confirmation and refuses tracked files

  # test_unique_files.test_targets_do_not_vouch_for_each_other
  # test_unique_files.test_a_copy_that_waits_to_be_deleted_vouches_for_nothing
  # test_unique_files.test_reads_zips
  @W02 @tested @porting @ignore
  Scenario: Count independent surviving copies
    Given equal contents exist only in the selected targets and discard
    When checking uniqueness including archive members
    Then those copies do not count as independently preserved elsewhere

  # test_dedupe_media.test_nothing_is_written_without_apply
  # test_dedupe_media.test_shares_the_planned_files_and_preserves_everything_else
  # test_dedupe_media.test_unsupported_or_unknown_filesystem_stops_and_explains
  @W03 @tested @porting @ignore
  Scenario: Share duplicate media blocks without removing files
    Given an inventory of duplicates
    When an operator previews block sharing
    Then the media tree remains unchanged
    And an unsupported filesystem stops application with an explanation
    And successful sharing preserves names and contents

  # test_remove_duplicate_media.test_apply_needs_an_expected_plan_id
  # test_remove_duplicate_media.test_apply_refuses_a_plan_id_it_does_not_match
  # test_remove_duplicate_media.test_a_survivor_that_changes_is_never_trusted
  # test_remove_duplicate_media.test_a_restore_never_overwrites
  # test_remove_duplicate_media.test_a_killed_run_can_be_undone_from_its_manifest
  @W04 @tested @porting @ignore
  Scenario: Keep duplicate deletion separate and recoverable
    Given a proposed deletion plan with a verified surviving copy
    When the expected plan identifier is absent or different
    Then no planned deletion is authorized
    And a changed survivor cannot justify removing a copy
    And the manifest supports recovery after interruption without overwriting an existing file

  # test_recall.test_index_optional_for_lookup_and_tail
  # test_recall.test_budget_including_empty_results
  # test_recall.test_incremental_partial_and_corrupt_lines
  @W05 @tested @porting @ignore
  Scenario: Retrieve bounded local session history
    Given synthetic sessions and an incomplete index
    When a caller requests a lookup or tail
    Then direct lookup can still work without the index
    And output respects the requested budget
    And partial records do not prevent later incremental indexing

  # test_collect.test_status_transitions_finished_once
  # test_collect.test_needs_user_reports_once_and_stays_visible
  # test_collect.test_subagent_is_folded_into_parent
  # test_server.test_09_digest
  @W06 @tested @porting @ignore
  Scenario: Summarize a changing workspace
    Given a monitored session with a child and a request for user input
    When consecutive digests are requested
    Then the child is folded into its parent
    And the new request is announced once while remaining visible
    And completion is reported once

  # test_sculta_check.test_failing_case_dimension_assertion_exit_three
  # test_sculta_check.test_silent_no_op_edit_detected_then_real_edit_passes
  @W07 @tested @porting @ignore
  Scenario: Catch an ineffective change to a study model
    Given a model baseline and an expected geometry change
    When only its appearance changes
    Then the model checker reports that the required change is absent
    And a failed dimensional assertion has a distinct failure outcome
