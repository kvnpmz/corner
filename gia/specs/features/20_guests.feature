Feature: Give one film a guest of its own

  @GUEST01 @tested
  Scenario: Two drawing workers agree when asked for a guest out of order
    Given the usher has her own paint, fitted costume, smile and hat
    When two workers draw the usher in different frame orders
    Then the same joint positions, textures and dressed vertices appear on each matching frame

  @GUEST02 @tested
  Scenario: A broken guest cannot start recording takes
    Given an offscreen guest with a missing dressing function
    When the director tries to audition the dialogue
    Then the missing function is named before any take is made
    And correcting the guest lets the same audition reach the test voice
