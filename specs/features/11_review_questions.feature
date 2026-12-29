Feature: Design questions pending owner review
  These examples are hypotheses or proposed safeguards. They carry no release authority.

  @Q01 @inferred @ignore
  Scenario: Allow a revised final cut after the rough cut has served its purpose
    Given an earlier checked workprint and a revised edit
    When full review starts
    Then the earlier cut can remain useful for comparison
    And the reviewer should be able to tell which edit each observation describes

  @Q02 @inferred @ignore
  Scenario: Replace a rendering strategy for a future contract
    Given approved reference shots and a fixed scene and mix
    When a replacement produces the same timing and judged look within agreed tolerances
    Then differences in worker count or internal mesh format alone should not disqualify the future implementation
    And the existing profile remains in force for existing productions

  @Q03 @proposed @ignore
  Scenario: Catch omitted or ambiguous parts of a new brief
    Given the owner has chosen to require all five planning headings
    When a new plan is empty or omits or repeats a required heading
    Then saving it is refused with each heading to repair
    And reading an earlier brief does not silently rewrite it

  # Q04 and Q05 now have regression tests. See 05_build_and_picture and 01_planning.

  @Q06 @proposed @ignore
  Scenario: Make readiness unambiguous to automated callers
    Given a caller receives a successful response to a long command
    When it checks the structured state
    Then it can distinguish running, completed and awaiting owner judgment without reading a summary
    And an interrupted delivery names the recovery state consistently across status surfaces

  @Q07 @proposed @ignore
  Scenario: Give a release operator an explicit provenance warning
    Given a checked film contains a mixture of original and externally supplied material
    When the operator requests remote advice about a segment with uncertain rights
    Then the request remains local pending a reliable determination of eligibility
    And the rest of verification remains available

  @Q08 @proposed @ignore
  Scenario: Detect loss of recovery material before it is needed
    Given durable release records, local movies and a separate backup
    When a periodic read-only audit finds a missing source revision
    Then it reports source loss separately from delivery integrity
    And identifies the affected episodes without changing their release records

  # Q09 and Q10 are covered in 12_scene_cues. Q11 is covered in 07_review.
