Feature: Let films direct their own scenes in private Lua states

  @Lua01 @tested
  Scenario: Share the house library but keep film state private
    Given two films with different local helpers and the same house module
    When their directors call both helpers with the same seed
    Then each film reads its own value and the shared scale
    And the second film starts with an independent copy of the random stream

  @Lua02 @tested
  Scenario Outline: Block requests outside the film language
    Given a scene with a valid local module
    When the scene asks for "<capability>"
    Then Lua rejects the request and the local module still runs

    Examples:
      | capability       |
      | the clock        |
      | the file system  |
      | a parent module  |
      | compiled code    |
      | native libraries |
      | the debugger     |
      | an unseeded draw |

  @Lua03 @tested
  Scenario: Use one clock for acting, the camera and a prop
    Given a film with a measured line and a named turn
    When the camera and the actor ask for a frame relative to the line
    And the set places a prop at the turn
    Then the actor and lens agree on the frame
    And the prop has the authored position and rotation

  @Lua04 @tested
  Scenario: Keep the dialogue clock unchanged on a second seek
    Given a film with a measured line and a named turn
    When the base hook changes its private copy of the words
    Then a later call sees the original word times and speech
    And the host still holds the original line
