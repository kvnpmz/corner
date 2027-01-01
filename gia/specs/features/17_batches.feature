Feature: Learn from finished films and make a batch for the owner to review
  Only saved readings and completed films are evidence. The owner decides on releases.

  @BATCH01 @tested
  Scenario: Hand out a separate direction for each film
    Given a batch plan with two different stories and a private reason for choosing them
    When the plan is checked
    Then the first direction page carries the request for a bow tie and the early line to keep
    And the private measurements stay in the planning record
    And no chat has started

  @BATCH05 @tested
  Scenario: Compare what audiences actually saw
    Given five posting days where half of the films said goon early
    When the producer asks whether an early goon helps people stay
    Then the answer shows the stronger side and the number of comparable films
    And the next daily brief carries that advice

  @BATCH06 @tested
  Scenario: A creative rule can only be changed by the owner
    Given finished films where the data goes against an owner rule
    When the producer learns from the saved results
    Then the full account tells the owner about that conflict
    And the daily brief leaves the conflicting advice out

  @BATCH07 @tested
  Scenario: Work without the owner's desktop
    Given the batch has no fresh readings for two platforms
    When the producer asks for the latest numbers from the studio
    Then the producer requests the missing platforms from the owner without starting a browser

  @BATCH09 @tested
  Scenario: Turn a saved joke into an original story alongside the owner's idea
    Given a personal idea and a private caption paired with a comic reversal
    When the producer assigns each idea to a different writer
    Then each writer sees only the selected inspiration
    And the next plan leaves both ideas out without changing the owner's notes

  @BATCH10 @tested
  Scenario: Recover a delivered plan after all creative retries were charged
    Given a stopped ten-film batch with a complete plan inside its last producer log
    When the owner recovers those exact lines with their SHA-256
    Then the supervisor can continue the checked plan without another producer call

  @BATCH11 @tested
  Scenario: Check every consecutive pair for comic gunfire
    Given ten films with music and a comic shot only in the last film
    When the producer checks Rule 13 across the plan
    Then every consecutive pair without a comic shot is identified
    And the previous three-film rule leaves two gaps that Parts 72 and 74 fill

  @BATCH12 @tested
  Scenario: Revise selected checked films under a new owner rule
    Given a finished ten-film batch with expired film windows, an earlier guide and a page retired since
    When the owner requests fresh revisions of two exact cuts
    Then only the two requested cuts change and the original production limits stay recorded

  @BATCH13 @tested
  Scenario: Name and describe each film of a ten-film batch
    Given ten planned films whose cards carry a title and a story
    When the ten-film batch reaches review
    Then each checked cut is described once for the learning record
    And the batch report gives every film its title and story
    And a film without a description still shows the title and story from its card

  @BATCH14 @tested
  Scenario: Hand the owner the message that starts the next ten films
    Given finished films up to Part 6 and a batch that holds Parts 54 and 55
    When the owner asks for the message that starts the next batch
    Then the message names Parts 56 to 65 and the producing guide
    And nothing is reserved and no chat has started

  @BATCH15 @tested
  Scenario: Stop a ten-film batch at once and pick it up later
    Given a ten-film batch at work with one chat in a session of its own
    When the owner stops the batch at once
    Then every chat has ended, including the one in its own session
    And a later run brings all ten films to review

  @BATCH16 @tested
  Scenario: Take back a pause and drop only a batch at rest
    Given a ten-film batch at work with one slow chat
    When the owner pauses the batch and starts it again before the chats finish
    Then the batch goes on to ten review movies
    And it could not be dropped while it was running

  @BATCH17 @tested
  Scenario: Keep the earlier routine out of reach
    Given a batch of two films planned with the earlier routine
    When someone tries its commands and tries to run that batch
    Then each one is refused and no chat has started
    And the report of a batch finished that way can still be read
