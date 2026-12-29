Feature: Direct a performance from a scene and selected episode hooks
  Distances are in metres and angles in degrees. These examples include short
  synthetic scenes. A passing movement example does not certify a finished film.

  # test_crew.test_a_film_that_uses_none_of_this_is_untouched
  @A01 @tested @post28 @porting @ignore
  Scenario: Keep a gesture-only scene usable
    Given a scene uses only actor rest values and a nod
    When the performance is resolved and posed
    Then the nod adds the expected pitch and the other channels retain their base values
    And the pose matches the character's original joints
    And no staging or named moments are needed in its saved edit

  # test_crew.test_the_example_in_the_guide_works_as_written
  # test_crew.test_a_saved_scene_reads_back_exactly_as_it_was_planned
  @A02 @tested @post28 @porting @ignore
  Scenario: Rehearse the illustrated scene and retain resolved instructions
    Given a seated actor reaches for a dish and a standing actor walks in and takes a phone
    When the directing guide's example is played in a short scene
    Then the planned hand and foot targets pass the reach check
    And resolved boards and beats with stage data and named moments can round trip through JSON

  # test_crew.test_eyes_reach_the_target_first_and_stay_on_it_through_a_nod
  # test_crew.test_a_manner_can_be_chosen_changed_or_added
  @A03 @tested @post28 @porting @ignore
  Scenario: Look at a person or a point on a prop
    Given a seated conversation, a cup with a named rim and a nod
    When an actor looks at the other actor and the other looks at the rim
    Then the gaze follows the target through the nod
    And a normal turn leads with the eyes while the head catches up
    And the filmmaker can choose eyes alone, a faster or slower turn or a custom manner

  # test_crew.test_a_miss_a_cheat_and_the_way_back_are_kept
  # test_crew.test_a_look_that_ends_gives_back_the_one_before_as_it_was
  # test_crew.test_a_person_is_left_alone_before_the_first_look_and_after_the_last
  @A04 @tested @post28 @porting @ignore
  Scenario: Return from a temporary glance
    Given an actor already looks sideways
    When a second look lasts until frame 100
    Then the earlier direction and manner can resume after the return
    And outside the influence of all looks the actor keeps the original motion
    And a requested angular miss or shortened turn can deliberately leave the gaze off target

  # test_crew.test_moving_one_cue_moves_that_cue_alone
  @A05 @tested @post28 @porting @ignore
  Scenario: Revise one look independently
    Given two actors with independent moods and a look at a fixed point
    When only the look moves six frames later
    Then the actor's turn shifts by six frames in the comparison interval
    And that actor's smile and the other actor's performance are unchanged

  # test_crew.test_a_mood_lasts_until_the_next_one_or_hands_back
  # test_crew.test_strength_own_moods_and_loose_numbers
  # test_crew.test_a_tilt_leans_the_head_to_one_side_at_any_heading
  @A06 @tested @post28 @porting @ignore
  Scenario: Layer a temporary feeling over a lasting mood
    Given warmth settles on frame 20 and hurt takes over at 60 until 90 with a ten-frame transition
    When the filmmaker examines the smile on frames 50, 90 and 101
    Then it expresses warmth, hurt and warmth in that order
    And mood strength scales the preset while explicit channel values override it
    And a head tilt keeps its meaning at different body headings

  # test_crew.test_life_is_repeatable_quiet_in_a_hold_and_clear_of_cuts
  # test_crew.test_a_hold_goes_on_over_a_cut
  # test_crew.test_nods_land_on_loud_syllables
  @A07 @tested @post28 @porting @ignore
  Scenario: Keep background movement repeatable
    Given a lively idle, an accented syllable and two consecutive holds spanning a cut
    When the same performance is built twice
    Then both tracks agree and a speaking nod follows the vocal accent
    And automatic blinks stay clear of the cut
    And idle motion stays quiet through the joined holds

  # test_crew.test_a_mood_can_freeze_one_person_and_leave_the_other_alone
  @A08 @tested @post28 @porting @ignore
  Scenario: Still only one actor's idle movement
    Given two actors with lively idles
    When one has a temporary mood with life set to zero
    Then that actor's idle subsides and later resumes
    And the other actor's movement is unchanged
    And a life value of two is refused

  # test_crew.test_a_hand_lands_on_a_moving_thing_and_does_not_slide
  # test_crew.test_the_body_leans_only_as_far_as_the_hand_needs
  @A09 @tested @post28 @porting @ignore
  Scenario: Let a moving cup lead a hand
    Given a right hand takes a cup by the rim at frame 30 until frame 100
    When the cup moves into place on frame 80
    Then the fingers keep their position relative to the rim during the hold
    And the body can lean for a distant target
    And after release the wrist and lean return toward rest

  # test_crew.test_a_prop_goes_with_the_hand_that_took_it_and_into_a_pocket
  @A10 @tested @post28 @porting @ignore
  Scenario: Switch to a hand-led prop
    Given a phone starts in the actor's right pocket
    When the hand takes the phone and a move with that hand starts on the same frame
    Then the phone leaves the pocket and follows the wrist into a showing pose
    And its position and orientation stay fixed relative to the grip

  # test_crew.test_two_hands_carry_one_thing_from_both_sides
  @A11 @tested @post28 @porting @ignore
  Scenario: Carry a box while walking
    Given a box with a solid shape in front of the actor
    When both hands take a tray grip and the actor walks
    Then the hands support opposite sides and the box stays in front of the body
    And the completed poses pass the reach check

  # test_crew.test_a_hinged_thing_can_turn_in_the_fingers
  @A12 @tested @post28 @porting @ignore
  Scenario: Choose how a hand follows a turning lid
    Given the fingers pinch a named spot on a lid
    When the lid turns through 60 degrees
    Then the wrist can turn with it
    And choosing a full pivot lets the lid turn in the grip with little wrist rotation

  # test_crew.test_props_can_stay_in_python
  # test_crew.test_a_prop_moved_by_python_can_ride_on_one_from_the_scene
  # test_crew.test_the_crew_says_when_it_is_asked_too_early
  @A13 @tested @post28 @porting @ignore
  Scenario: Keep custom motion beside scene cues
    Given an episode computes the position of a dial from a case moved by the scene
    When a hand touches the dial and the case rises
    Then the dial follows the case and the hand can track the computed target
    And requesting the loaded crew before an edit is available gives a diagnostic

  # test_crew.test_feet_stay_where_they_land_and_the_body_arrives_on_its_frame
  # test_crew.test_the_walk_gives_the_footfalls
  @A14 @tested @post28 @porting @ignore
  Scenario: Walk by a waypoint and time footfalls
    Given a standing actor and a route to a destination with a final heading
    When the walk is timed to arrive on frame 130
    Then the actor reaches the destination on that frame for each built-in gait in the fixture
    And the planted portions of the steps stay in place
    And the walk track identifies successive left and right landings within one frame in the footfall example

  # test_crew.test_a_walk_can_be_under_way_when_the_film_begins
  @A15 @tested @post28 @porting @ignore
  Scenario: Start mid-stride
    Given the walk needs more time than the frames before its arrival
    When the actor first appears at frame zero
    Then part of the route has already been covered and the actor continues toward the destination
    And overlapping a second walk for that actor is refused

  # engine/footwork.py walk, Ground. Verified on a one-metre path in a synthetic scene.
  @A16 @observed @post28 @ignore
  Scenario Outline: Anchor a walk to departure or arrival
    Given a walk of 40 frames anchored to frame 60
    When leaving is <setting>
    Then the actor sets off at <begin> and arrives at <arrival>
    Examples:
      | setting | begin | arrival |
      | false   | 20    | 60      |
      | true    | 60    | 100     |

  # test_crew.test_one_place_can_follow_another
  @A17 @tested @post28 @porting @ignore
  Scenario: Put a standing actor in a new position
    Given a standing actor walks to the door by frame 60
    When a place cue seats that actor at frame 100
    Then frame 80 still shows the actor at the door
    And frame 100 uses the new seated position immediately

  # test_crew.test_a_base_may_add_columns_give_a_row_or_leave_it
  @A18 @tested @post28 @porting @ignore
  Scenario Outline: Combine placement with a custom base
    Given the scene has supplied an actor's starting pose
    When the episode supplies <choice> on a frame
    Then the base for that frame is <result>
    Examples:
      | choice                 | result                                      |
      | no change              | the placed pose                             |
      | named offsets          | the placed pose plus those offsets          |
      | a complete ordered row | the supplied row before rest and speech     |

  # test_crew.test_mistakes_are_explained
  @A19 @tested @post28 @porting @ignore
  Scenario Outline: Refuse an unusable direction
    Given a scene contains <mistake>
    When the filmmaker checks the direction
    Then the error identifies the affected cue, actor or prop and gives a repair
    Examples:
      | mistake                                   |
      | a look at an unknown actor                |
      | an actor looking at itself by name        |
      | an unknown manner or mood                 |
      | a hand with no side                       |
      | an unknown grip                           |
      | a hand with neither target nor pose       |
      | a move whose subject is an actor          |
      | a move with no destination or change      |
      | a walk with no starting position          |
      | an unknown gait                           |
      | a prop with no starting location          |
      | a front carry with no solid or spot       |
      | a standing pose with a seat height        |

  # test_crew.test_cue_edges_agree_in_the_graph_hooks_and_saved_edit
  # test_crew.test_a_cue_can_still_determine_the_film_end
  @Q09 @tested @post28 @porting @ignore
  Scenario: Use visible cue edges before applying offsets
    Given a look peaks on frame 2 and needs four frames of lead
    When a nod is tied to the start of that look plus 30 frames
    Then the edit, hooks, saved beats and scene checker agree on frame 30
    And the look still uses four frames of preparation
    And a look peaking on the last picture has the film length as its exclusive end

  # test_crew.test_place_needs_an_initial_pose_and_a_heading
  # test_crew.test_one_place_can_follow_another
  @Q10 @tested @post28 @porting @ignore
  Scenario: Require a starting position for a place cue
    Given an actor has neither a seated nor a standing start
    When the filmmaker asks to place the actor in a seat on frame 50
    Then the error names the cue and actor and asks for an initial sit or stand
    When the actor starts standing and the seat has a position and heading
    Then the actor occupies the seat from frame 50

  # test_crew.test_grip_offset_follows_the_moving_prop_on_a_custom_base
  @A20 @tested @porting @ignore
  Scenario: Adjust the contact point on a prop in motion
    Given a hand holding a turning object with the base and object placed by Python
    When the director offsets the grip in metres
    Then the wrist adjustment rotates with the object and preserves the palm orientation

  # test_crew.test_rise_plant_settle_and_walk
  # test_crew.test_last_and_first_step_meet_the_seat_change
  @A21 @tested @porting @ignore
  Scenario: Get up from a seat and walk away
    Given a seated actor and a place cue to stand over 30 frames ending on a bell at frame 40
    When the action plays
    Then the actor starts forward at frame 10 and lifts with planted feet
    And at frame 40 the actor is standing 38 centimetres forward facing the same direction
    And the actor can sit back down, rise again and start a walk
    And both feet are planted where a walk meets a seat change
    But overlapping changes of place and a turn during the rise are refused
