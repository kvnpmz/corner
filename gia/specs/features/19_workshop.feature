Feature: Rehearse the studio between films

  @SHOP01 @tested
  Scenario: Rehearsal starts with the selected recordings in an independent project
    Given a film with a locked recording and a previous review
    When the rehearsal overlays a different set and tries the current sound
    Then the private copy contains the chosen take and none of the review or approval

  @SHOP02 @tested
  Scenario: Repeated work only passes when the evidence stays untouched
    Given a review movie, checksum and record from the rehearsal
    When verification reuses all except the two checks that must run
    Then touching any output, changing the movie or losing a reusable check fails the rehearsal
