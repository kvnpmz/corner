Feature: Make a fresh attempt from a brief

  @GUIDE01 @tested
  Scenario: A filmmaker can look up a function without consulting film sources
    Given a shared tool and a guide on a machine that refuses access to film examples
    When I ask for the tool and search its subject with no films
    Then I get its definition, the guide and no film excerpts
    And the usual search still notices the inaccessible film examples
