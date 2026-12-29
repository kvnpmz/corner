Feature: Make one complete, owner-directed film
  These are product workflows from the written rules. Individual machine
  guarantees and their evidence are specified separately.

  @J01 @policy @ignore
  Scenario: From an idea to one local release
    Given the owner has selected an unused number and wants a standalone story
    When the planner has clarified the ending, fixed choices and unresolved risks
    Then a saved brief can be handed to a new filmmaker session
    When the filmmaker claims the number, writes the script and auditions the lines
    And locks the readings, stages the action and mixes the film
    And prepares and reviews the complete early cut
    And resolves problems and prepares a checked full-quality candidate
    Then the filmmaker can inspect the evidence and the film and finish its notes and card
    When the gate passes and the owner sees the movie's identity and review findings
    Then production pauses for the owner's decision
    When the owner explicitly approves that exact full hash for release
    And the operator releases the same hash
    Then the owner receives the local master path, hash, running time and remaining uncertainties
    And the movie is ready for the owner to post
    And no agent posts it or deletes the archive or discard pile

  @J02 @policy @ignore
  Scenario: A correction arrives before release
    Given a reviewed movie and an owner note that changes a fixed line
    When the filmmaker applies the correction
    Then the affected reading, performance, mix, subtitles and checks must reflect the new line
    And the prior candidate is preserved
    And the changed version is shown with its new hash and a description of the difference
    And a previous approval cannot release that version

  @J03 @policy @ignore
  Scenario: A shared defect blocks production
    Given another episode is being made in the same workspace
    When the filmmaker discovers a defect that requires a shared engine change
    Then the filmmaker reports it to the owner and keeps repairs separate from the episode
    And does not edit another production, generated evidence, released films or shared assets to force a pass

  @J04 @policy @ignore
  Scenario: Review creative and provenance obligations separately
    Given technical checks pass
    When the filmmaker assesses readiness
    Then the review still considers the standalone story, recognisable leads, hand-painted look and phone readability
    And checks originality, permission for any owner-supplied material and suitability for posting
    And keeps study references private and out of the film
    And only the owner can accept a change in the series look
