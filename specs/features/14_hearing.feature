Feature: A second hearing can clear a line without rewriting the script

  @Hearing01 @tested
  Scenario Outline: Read the figure without altering the caption
    Given the written line is "I need 40,000."
    When the recording is heard as "<heard>"
    Then the recording is <result>
    And the displayed text stays "I need 40,000."

    Examples:
      | heard                   | result   |
      | I need forty thousand.  | accepted |
      | I need forty.           | flagged  |
      | I need 40000            | accepted |
      | I need four thousand.   | flagged  |

  @Hearing02 @tested
  Scenario: Believe a correct second hearing
    Given the written line is "I need 40,000."
    When the recording is heard as "I need fourteen thousand."
    And the padded line is heard as "I need forty thousand."
    Then the recording is accepted
    And both hearings remain in the report

  @Hearing03 @tested
  Scenario: Keep the acoustic warning
    Given the written line is "I need 40,000."
    And the line has poor correlation with the chosen recording
    When the recording is heard as "I need fourteen thousand."
    And the padded line is heard as "I need forty thousand."
    Then the recording is flagged
    And both hearings remain in the report

  @Hearing04 @tested
  Scenario: Check a scratch reading before claiming a film
    Given a short reading in a planning folder
    When I request a local transcript of the middle half
    Then the local listener receives that half once and reports times in the original recording
    And the hearing judge receives no question or sound
