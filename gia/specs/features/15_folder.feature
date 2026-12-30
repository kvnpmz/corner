Feature: Keep the sources and generated work of one film together
  The owner chooses a number. A release leaves the film at its original address.

  @FOLDER01 @tested
  Scenario: Plan a film with a script already chosen
    Given a writing session left a script in films/26
    When the planner saves a brief and the director claims Part 26
    Then the script and brief are still at the same paths with the same bytes
    And the only new authored file is the film card
    And the production records are all under films/26/out

  @FOLDER02 @tested
  Scenario: Recover generated records after a clean checkout
    Given a film with a card, a local Lua helper and media but no generated work
    When the director checks the proposed repair and installs the missing records
    Then all authored files still have their original contents
    And the film can load its own helper without a starter script

  @FOLDER03 @tested
  Scenario: Historical movies remain available without occupying local numbers
    Given the earlier series has a finished Part 26
    When the director claims the same number for a local remake
    Then the reference still selects the historical master
    And the local film has its own card and no inherited takes

  @FOLDER04 @tested
  Scenario: Keep a completed production in place
    Given a local production whose release marker and master are present
    When a revision or a fresh claim tries to reuse its number
    Then both requests are refused
    And the production and master are unchanged and absent from active work

  @FOLDER05 @tested
  Scenario: Keep temporary pictures out of source counts
    Given an authored Lua module and two snapshots of the early cut
    When the director measures authored source lines
    Then the report counts the module once and identifies the excluded snapshots
