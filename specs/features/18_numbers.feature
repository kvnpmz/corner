Feature: Read private video numbers and retry unfinished channels
  A simulated desktop supplies every download and panel. The owner starts the first live collection.

  @NUM01 @tested
  Scenario: Finish a partial day and reuse verified work
    Given two channels succeeded and the first Instagram attempt failed
    When the owner asks twice more for today's numbers
    Then only Instagram is checked again
    And the earlier YouTube and TikTok tables stay in place
    And the latest report shows all three channels

  @NUM02 @tested
  Scenario: Stop as soon as a dashboard asks the owner to sign in
    Given the Instagram dashboard needs the owner to sign in
    When the simulated collector starts a day
    Then the partial report keeps YouTube and records why Instagram stopped
    And the TikTok dashboard stays closed

  @NUM03 @tested
  Scenario: Read the original baseline and a saved review offline
    Given an original baseline and a later complete capture
    When the owner looks up both dates and their history
    Then each date leads to the correct private report and folder
    And those lookups make no dashboard requests

  @NUM04 @tested
  Scenario: Preserve separate YouTube upload and analytics counts
    Given two simulated uploads with only one ID in the Studio export
    When YouTube supplies the saved tables
    Then both uploads remain and only the matching ID receives analytics

  @NUM05 @tested
  Scenario: Preserve missing saves on Instagram
    Given a simulated Instagram account confirms only thirty days
    When Instagram supplies the account and post grids
    Then the account report says thirty days and the inventory spans ninety days
    And a known zero shares and an unavailable saves count stay distinct

  @NUM06 @tested
  Scenario: Preserve small shares of traffic on TikTok
    Given a simulated TikTok profile with a Studio panel and four downloads
    When TikTok supplies the profile and panel
    Then the report uses the whole ID and keeps the displayed traffic threshold
    And the ninety daily rows determine the account totals

  @NUM07 @tested
  Scenario: Leave the owner's clipboard alone when it changes
    Given someone replaces the simulated clipboard before the console can read it
    When the collector tries to read the dashboard title
    Then the collector stops before submitting a command or clearing the new clipboard

  @NUM08 @tested
  Scenario: Refill a damaged index from the saved files
    Given a complete private review with a damaged numbers index
    When the owner rebuilds the numbers index offline
    Then all three post readings are indexed again and the saved review is unchanged
