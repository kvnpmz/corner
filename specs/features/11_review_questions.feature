Feature: Design questions pending owner review
  These examples are hypotheses or proposed safeguards. They carry no release authority.

  @Q01 @inferred
  Scenario: Allow a revised final cut after the rough cut has served its purpose
    Given an earlier checked workprint and a revised edit
    When full review starts
    Then the earlier cut can remain useful for comparison
    And the reviewer should be able to tell which edit each observation describes

  @Q02 @inferred
  Scenario: Replace a rendering strategy for a future contract
    Given approved reference shots and a fixed scene and mix
    When a replacement produces the same timing and judged look within agreed tolerances
    Then differences in worker count or internal mesh format alone should not disqualify the future implementation
    And the existing profile remains in force for existing productions

  @Q03 @proposed
  Scenario: Catch omitted or ambiguous parts of a new brief
    Given the owner has chosen to require all five planning headings
    When a new plan is empty or omits or repeats a required heading
    Then saving it is refused with each heading to repair
    And reading an earlier brief does not silently rewrite it

  @Q04 @proposed @post28
  Scenario: A full measurement cache must not break a valid request
    Given one measuring program has answered for 2001 distinct inputs
    When a batch asks for the oldest answer and one new input
    Then both answers are returned in request order even if the oldest is evicted
    And both equal the answers to a fresh request

  @Q05 @proposed
  Scenario: Give a caller a reliable preview of a brief replacement
    Given another planner has already changed the saved brief
    When the caller previews replacement using the obsolete hash
    Then preview reports the same conflict as a real save against that state
    And neither attempt changes the saved brief

  @Q06 @proposed
  Scenario: Make readiness unambiguous to automated callers
    Given a caller receives a successful response to a long command
    When it checks the structured state
    Then it can distinguish running, completed and awaiting owner judgment without reading a summary
    And an interrupted delivery names the recovery state consistently across status surfaces

  @Q07 @proposed
  Scenario: Give a release operator an explicit provenance warning
    Given a checked film contains a mixture of original and externally supplied material
    When the operator requests remote advice about a segment with uncertain rights
    Then the request remains local pending a reliable determination of eligibility
    And the rest of verification remains available

  @Q08 @proposed
  Scenario: Detect loss of recovery material before it is needed
    Given durable release records, local movies and a separate backup
    When a periodic read-only audit finds a missing source revision
    Then it reports source loss separately from delivery integrity
    And identifies the affected episodes without changing their release records
