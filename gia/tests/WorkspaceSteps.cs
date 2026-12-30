using Reqnroll;

namespace Gia.Tests;

[Binding]
[Scope(Feature="Protect data in independent workspace utilities")]
public sealed class WorkspaceSteps : IDisposable
{
    private readonly Workspace workspace = new();
    private string output = "";

    public void Dispose() => workspace.Dispose();

    [Given("an inventory of tracked and local files below a temporary root")]
    public void Move() => workspace.Copy("move.py","test_move.py");

    [When("a logged move is undone with its matching commit")]
    public void Undo() => output = workspace.Unit(".",
        "test_move.MoveTest.test_move_commit_and_undo_return_everything",
        "test_move.MoveTest.test_undo_refuses_when_a_later_commit_changed_the_files",
        "test_move.MoveTest.test_undo_refuses_a_replaced_untracked_file",
        "test_move.MoveTest.test_delete_needs_yes_and_refuses_tracked_files");

    [Then("unchanged material can be restored")]
    public void Restored() => Assert.Contains("test_move_commit_and_undo_return_everything",output);

    [Then("conflicting later edits or a replaced untracked file stop unsafe undo")]
    public void Conflict()
    {
        Assert.Contains("test_undo_refuses_when_a_later_commit_changed_the_files",output);
        Assert.Contains("test_undo_refuses_a_replaced_untracked_file",output);
    }

    [Then("a delete request needs explicit confirmation and refuses tracked files")]
    public void Confirm() => Assert.Contains("test_delete_needs_yes_and_refuses_tracked_files",output);

    [Given("equal contents exist only in the selected targets and discard")]
    public void Unique() => workspace.Copy("unique_files.py","test_unique_files.py");

    [When("checking uniqueness including archive members")]
    public void Outside() => output = workspace.Unit(".",
        "test_unique_files.UniqueTest.test_targets_do_not_vouch_for_each_other",
        "test_unique_files.UniqueTest.test_a_copy_that_waits_to_be_deleted_vouches_for_nothing",
        "test_unique_files.UniqueTest.test_reads_zips");

    [Then("those copies do not count as independently preserved elsewhere")]
    public void Independent()
    {
        Assert.Contains("test_targets_do_not_vouch_for_each_other",output);
        Assert.Contains("test_a_copy_that_waits_to_be_deleted_vouches_for_nothing",output);
        Assert.Contains("test_reads_zips",output);
    }

    [Given("an inventory of duplicates")]
    public void Duplicates() => workspace.Copy("dedupe_media.py","test_dedupe_media.py");

    [When("an operator previews block sharing")]
    public void Share() => output = workspace.Unit(".",
        "test_dedupe_media.DryRunTest.test_nothing_is_written_without_apply",
        "test_dedupe_media.ApplyTest.test_shares_the_planned_files_and_preserves_everything_else",
        "test_dedupe_media.RefusalTest.test_unsupported_or_unknown_filesystem_stops_and_explains");

    [Then("the media tree remains unchanged")]
    public void Unchanged() => Assert.Contains("test_nothing_is_written_without_apply",output);

    [Then("an unsupported filesystem stops application with an explanation")]
    public void Unsupported() => Assert.Contains("test_unsupported_or_unknown_filesystem_stops_and_explains",output);

    [Then("successful sharing preserves names and contents")]
    public void Preserved() => Assert.Contains("test_shares_the_planned_files_and_preserves_everything_else",output);

    [Given("a proposed deletion plan with a verified surviving copy")]
    public void Deletion() => workspace.Copy("remove_duplicate_media.py","test_remove_duplicate_media.py");

    [When("the expected plan identifier is absent or different")]
    public void Plan() => output = workspace.Unit(".",
        "test_remove_duplicate_media.ApplyTest.test_apply_needs_an_expected_plan_id",
        "test_remove_duplicate_media.ApplyTest.test_apply_refuses_a_plan_id_it_does_not_match",
        "test_remove_duplicate_media.RaceTest.test_a_survivor_that_changes_is_never_trusted",
        "test_remove_duplicate_media.RestoreTest.test_a_restore_never_overwrites",
        "test_remove_duplicate_media.InterruptTest.test_a_killed_run_can_be_undone_from_its_manifest");

    [Then("no planned deletion is authorized")]
    public void Unauthorized()
    {
        Assert.Contains("test_apply_needs_an_expected_plan_id",output);
        Assert.Contains("test_apply_refuses_a_plan_id_it_does_not_match",output);
    }

    [Then("a changed survivor cannot justify removing a copy")]
    public void Survivor() => Assert.Contains("test_a_survivor_that_changes_is_never_trusted",output);

    [Then("the manifest supports recovery after interruption without overwriting an existing file")]
    public void Recover()
    {
        Assert.Contains("test_a_restore_never_overwrites",output);
        Assert.Contains("test_a_killed_run_can_be_undone_from_its_manifest",output);
    }

    [Given("synthetic sessions and an incomplete index")]
    public void Recall() => workspace.Copy("recall/recall.py","recall/build_codex_index.py","recall/test_recall.py");

    [When("a caller requests a lookup or tail")]
    public void Request() => output = workspace.Unit("recall",
        "test_recall.RecallTests.test_index_optional_for_lookup_and_tail",
        "test_recall.RecallTests.test_budget_including_empty_results",
        "test_recall.RecallTests.test_incremental_partial_and_corrupt_lines");

    [Then("direct lookup can still work without the index")]
    public void Lookup() => Assert.Contains("test_index_optional_for_lookup_and_tail",output);

    [Then("output respects the requested budget")]
    public void Budget() => Assert.Contains("test_budget_including_empty_results",output);

    [Then("partial records do not prevent later incremental indexing")]
    public void Partial() => Assert.Contains("test_incremental_partial_and_corrupt_lines",output);

    [Given("a monitored session with a child and a request for user input")]
    public void Digest() => workspace.Copy("recall/recall.py","recall/build_codex_index.py","session-monitor/collect.py",
        "session-monitor/server.py","session-monitor/board.html","session-monitor/ticker.py",
        "session-monitor/test_collect.py","session-monitor/test_server.py");

    [When("consecutive digests are requested")]
    public void Summarize() => output = workspace.Unit("session-monitor",
        "test_collect.CollectorTests.test_status_transitions_finished_once",
        "test_collect.CollectorTests.test_needs_user_reports_once_and_stays_visible",
        "test_collect.CollectorTests.test_subagent_is_folded_into_parent",
        "test_server.ServerTests.test_09_digest");

    [Then("the child is folded into its parent")]
    public void Parent() => Assert.Contains("test_subagent_is_folded_into_parent",output);

    [Then("the new request is announced once while remaining visible")]
    public void Visible() => Assert.Contains("test_needs_user_reports_once_and_stays_visible",output);

    [Then("completion is reported once")]
    public void Finished()
    {
        Assert.Contains("test_status_transitions_finished_once",output);
        Assert.Contains("test_09_digest",output);
    }

    [Given("a model baseline and an expected geometry change")]
    public void Model() => output = workspace.Geometry("test_failing_case_dimension_assertion_exit_three",
        "test_silent_no_op_edit_detected_then_real_edit_passes");

    [When("only its appearance changes")]
    public void Appearance() => Assert.Contains("PASS test_silent_no_op_edit_detected_then_real_edit_passes",output);

    [Then("the model checker reports that the required change is absent")]
    public void Absent() => Assert.Contains("2/2 passed",output);

    [Then("a failed dimensional assertion has a distinct failure outcome")]
    public void Dimension() => Assert.Contains("PASS test_failing_case_dimension_assertion_exit_three",output);
}
