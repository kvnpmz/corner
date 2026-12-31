Feature: Learn from finished films and make a batch for the owner to review
  Only saved readings and completed films are evidence. The owner decides on releases.

  @BATCH01 @tested
  Scenario: Hand out a separate direction for each writer
    Given a batch plan with two different stories and a private reason for choosing them
    When the producer checks the batch plan
    Then the first writer sees the request for a bow tie and the early line to keep
    And the private measurements stay in the planning record
    And the writers have not started

  @BATCH02 @tested
  Scenario: Protect the checked directions
    Given a checked batch with a writer page for each of two films
    When someone changes the first writer page and tries to start the batch
    Then the producer is asked to check the changed page
    And the writers have not started

  @BATCH03 @tested
  Scenario: Resume two films after the batch supervisor is lost
    Given a checked batch with a writer page for each of two films
    When the batch supervisor dies during writing and a new supervisor takes over
    Then each writer and planner finishes one assignment
    And both review movies and their descriptions reach the batch report
    And neither film leaves the studio or gains release approval

  @BATCH04 @tested
  Scenario: A fresh viewer spots an open sleeve
    Given a checked batch with a writer page for each of two films
    When the fresh viewer asks for a sleeve repair on just one movie
    Then the batch repairs that movie once and checks it again
    And both review movies and their descriptions reach the batch report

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

  @BATCH08 @tested
  Scenario: Hand back drafts between chats in a single production run
    Given an empty film in a project belonging to the workspace owner
    When one production command writes, plans and makes the film
    Then the planner and filmmaker each receive a folder and draft owned by the workspace owner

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
    Given a finished ten-film batch with expired film windows and an earlier guide
    When the owner requests fresh revisions of two exact cuts
    Then only the two requested cuts change and the original production limits stay recorded
