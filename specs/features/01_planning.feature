Feature: Plan and claim one independent episode
  Examples use a disposable project. The owner supplies positive numbers.
  A brief fingerprint identifies the whole saved brief. It is distinct from a movie hash.

  @P01 @policy @ignore
  Scenario: Interview without silently deciding an owner's open question
    Given the owner wants a new episode but has supplied no number
    When the planner starts
    Then the planner asks for the number
    And asks one creative question at a time until the complete story and fixed choices are clear
    And leaves unresolved choices visible with suggested trials

  @P02 @policy @ignore
  Scenario: Hand the story to the filmmaker
    Given the owner corrected a fixed line and left the camera open
    When the planner saves the brief
    Then the latest exact line is fixed and camera ideas stay flexible
    And the planner shows the path, a five-line summary and the complete film section
    And stops without asking for production or release approval

  # test_planning.test_a_new_brief_is_built_around_the_film_section
  @P03 @tested @porting @ignore
  Scenario: Preview and save a new plan
    Given Part 31 is free and the planner has a title and a film section
    When the planner previews the save and then saves the same text
    Then the preview creates no episode
    And the saved brief has the same fingerprint as the preview
    And the brief includes shared instructions addressed to Part 31

  # test_planning.test_unfinished_or_misaddressed_briefs_are_refused
  @P04 @tested @porting @ignore
  Scenario Outline: Reject a bad plan without occupying the number
    Given a new brief contains <defect>
    When the planner tries to save it
    Then the command reports the problem and leaves the slot absent
    Examples:
      | defect                                  |
      | an unfilled placeholder                 |
      | a path to another live episode          |
      | a retired next/SCRIPT.md path           |
      | an Unresolved heading with an empty body |

  # test_planning.test_shared_text_cannot_drift_unnoticed
  # test_planning.test_missing_references_are_pointed_out_not_blocked
  @P05 @tested @porting @ignore
  Scenario Outline: Tell blockers from cautions
    Given a saved brief with <condition>
    When the planner checks it and requests a production prompt
    Then the check names the issue and production kickoff is <outcome>
    Examples:
      | condition                                   | outcome |
      | hand-edited shared instructions             | refused |
      | a missing shared fingerprint                | refused |
      | intact instructions from an older template  | allowed |
      | a referenced film missing locally           | allowed |

  # test_planning.test_a_revision_names_the_brief_it_replaces
  # test_planning.test_two_planners_of_one_number
  @P06 @tested @porting @ignore
  Scenario: Avoid losing another planner's revision
    Given two planners read the same saved brief and its full fingerprint
    When one saves a changed brief with its current fingerprint
    And the other submits a revision against the earlier fingerprint
    Then the second save is refused and the winning brief is intact

  # test_planning.test_a_preview_is_refused_where_the_save_would_be
  @Q05 @tested @post28 @porting @ignore
  Scenario Outline: Preview the same replacement decision as a save
    Given <state> and valid story text
    When the planner previews a save with <replacement>
    Then the result is <outcome> and the preview writes nothing
    And a real save checks the current brief again before writing
    Examples:
      | state          | replacement             | outcome                   |
      | no brief       | an obsolete fingerprint | refused with no target    |
      | a saved brief  | no fingerprint          | refused with the old hash |
      | a saved brief  | an obsolete fingerprint | refused as stale          |
      | a saved brief  | its current fingerprint | eligible to replace       |

  # test_planning.test_a_film_in_production_revises_its_own_half
  @P07 @tested @post28 @porting @ignore
  Scenario: Revise the story after production begins
    Given an unapproved production with a saved brief and a newer shared template
    When the filmmaker saves a revised film section naming the current brief hash
    Then the brief keeps its original shared instructions
    And the prior brief remains available in the episode's brief history

  # test_fork.test_starter_files_need_no_released_film
  # test_fork.test_never_copies_content
  # test_fork.test_dry_run_writes_nothing
  @P08 @tested @porting @ignore
  Scenario: Start from the common template
    Given the owner has chosen an unused number with no earlier film required
    When the filmmaker previews a fork and then performs it
    Then only the real fork installs the numbered starter files and contract
    And the new production inherits no other film's story or takes

  # test_fork.test_concurrent_explicit_claim
  # test_fork.test_two_claims_and_unavailable_numbers
  @P09 @tested @porting @ignore
  Scenario: Concurrent claims agree on a single production
    Given two callers try to claim the same free number
    When both finish
    Then only one has created the production
    And a different free number can still be claimed independently

  # test_fork.test_interrupted_installation_is_named_and_finished
  # test_fork.test_lost_managed_file_is_restored_and_nothing_else_changes
  @P10 @tested @porting @ignore
  Scenario Outline: Repair a known installation
    Given <state> and all remaining managed files match
    When the filmmaker repeats the fork for the same episode
    Then missing managed files are restored and existing work is preserved
    Examples:
      | state                                          |
      | an interrupted fork with a matching plan       |
      | a production that has lost its managed runner  |

  # test_fork.test_identity_types_and_downgrade
  # test_fork.test_linked_destinations_and_marker
  # test_production.test_forced_reviews_and_probes
  @P11 @tested @porting @ignore
  Scenario Outline: Do not begin work on an unsafe production
    Given <problem>
    When the caller requests an operation that requires valid production wiring
    Then the operation is refused
    Examples:
      | problem                                  |
      | a downgraded contract                    |
      | a linked episode destination             |
      | a missing compulsory review              |
      | an incomplete workspace migration        |

  # cornerctl/contracts.py source_reviews, commands/fork.py claim, commands/new.py
  @P12 @observed @ignore
  Scenario: Learn from a previous production
    Given a verified compatible release with additional reviews
    When the filmmaker forks a free number with that release as a reference
    Then the additional review names are listed without installing that film's checks
    And a plain new command offers the same starter as a plain fork
