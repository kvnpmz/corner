Feature: Read finished films from a disposable search index

  @HIS01 @tested
  Scenario: A new cut does not replace an earlier release in film history
    Given a released bus film and a new draft with the same number
    When the film index is refilled
    Then a search for the traveller gives the first frame of the line
    And the released story can be read without seeing the draft

  @HIS02 @tested
  Scenario: Edited source pages take priority over search results
    Given a released bus film and a new draft with the same number
    When the film index is refilled
    And the archived script changes
    Then the stale search asks for a refill
    And another refill finds the edited script

  @HIS03 @tested
  Scenario: Losing the search database does not lose the picture
    Given a released bus film and a new draft with the same number
    When the film index is refilled
    And the search database is lost
    Then the old movie still opens at the selected frames
    And refilling restores the results without changing any part of the film

  @HIS04 @tested
  Scenario: An altered release cannot replace a good film index
    Given a released bus film and a new draft with the same number
    When the film index is refilled
    And the original movie is replaced
    Then the frame request and refill are refused
    And the last successful index is still on disk

  @HIS05 @tested
  Scenario: One offline refill recovers film search and private viewing figures
    Given a released bus film and a new draft with the same number
    And a saved fictional day of viewing figures from three sites
    When both databases are rebuilt in one go
    Then the film and private readings can be found in their own databases
    And a broken reading blocks a replacement and keeps both last good answers
