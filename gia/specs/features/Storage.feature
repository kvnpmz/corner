Feature: Storage safeguards
  Scenario: Protect the reserve
    Then a low volume holds the batch before a reservation or render

  Scenario: Protect delivery evidence
    Then only verified leftovers can be staged, restored and explicitly removed
