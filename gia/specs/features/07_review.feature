Feature: Inspect a film and make the limits of review visible

  # test_looks.test_frames_ranges_and_names_mix
  # test_looks.test_every_sheet_fits_the_box_and_uses_it
  # test_looks.test_each_picture_lands_in_its_own_cell
  # test_previews.test_native_frame_and_range
  @R01 @tested @post28
  Scenario: Inspect the same moments in a live scene and a finished cut
    Given a named shot spans frames 10 through 19
    When the filmmaker requests "0,10:15:2" and the shot by name
    Then the combined sorted unique frame selection is 0, 10, 12, 14, 15, 19
    And a normal sheet fits the picture cells within 720 by 1280 before adding gutters
    And a native single frame has no added labels

  # test_looks.test_where_gives_metres_pixels_and_gaze
  # test_looks.test_a_trial_names_every_problem_and_only_on_the_frames_asked_for
  # test_looks.test_levels_compare_speech_with_everything_under_it
  @R02 @tested @post28
  Scenario: Diagnose a specific beat before investing in a new movie
    Given a loaded scene with a measured mix
    When the filmmaker queries positions, trials a frame range and inspects levels
    Then positions include physical and screen coordinates and gaze
    And the trial groups eyeline and contact findings for the chosen range
    And levels compare speech to the other sound underneath it

  # test_previews.test_reversals_and_smooth_drift
  # test_previews.test_preview_uses_absolute_numbers_and_resets_at_cuts
  # test_efficiency.test_decode_compare_and_crop
  @R03 @tested
  Scenario: Investigate a note about shaking
    Given two versions of a shot with different motion
    When the filmmaker compares the pictures and inspects reversals
    Then rapid reversals can be distinguished from smooth drift
    And frame references stay in film coordinates across cuts
    And the filmmaker can inspect a crop of the changed area

  # test_efficiency.test_archives_and_guards
  # test_efficiency.test_evidence_stale_or_failed
  @R04 @tested
  Scenario: Save an iteration for comparison
    Given current movie evidence
    When the filmmaker archives an iteration or snapshots evidence under a fresh label
    Then a repeat cannot overwrite the saved label
    And stale or failed evidence cannot stand in for a checked result

  # test_ratchet.test_compares_with_the_nearest_release_and_says_so
  # test_ratchet.test_out_of_order_numbers_never_wait_for_a_missing_film
  # test_ratchet.test_unverifiable_release_is_passed_over_by_name
  @R05 @tested
  Scenario: Compare a candidate out of sequence
    Given the immediately preceding film is missing or unverifiable
    When the filmmaker requests an automatic comparison
    Then the nearest earlier verifiable comparison is preferred
    And a later comparable film can be used if no earlier one qualifies
    And skipped unverifiable records are identified

  # test_listen.test_nothing_but_an_explicit_command_asks
  # test_listen.test_only_sound_corner_made_leaves_this_computer
  @R06 @tested
  Scenario: Keep the optional remote listener separate from local checks
    Given the filmmaker has not explicitly requested remote listening
    When a film is built, checked or reviewed locally
    Then no remote opinion is requested
    And an explicit request for a clip from a known reference directory is refused even with an ownership assertion

  # cornerctl/listening.py origin, Listener._permit, Enquiry
  @R07 @observed @ignore
  Scenario Outline: Bound an explicit listening request
    Given an otherwise valid question about <input>
    When the caller asks for listening
    Then <outcome>
    Examples:
      | input                                                | outcome                                       |
      | seven recordings                                     | reject the request                             |
      | clips totalling more than 180 seconds                 | reject the request                             |
      | a temporary file of unknown origin without assertion | require an explicit assertion of Corner origin |
      | partially duplicated recordings in one comparison    | reject the ambiguous comparison                |

  # test_listen.test_each_sending_is_announced_and_a_saved_answer_sends_nothing
  # test_listen.test_unchanged_questions_reuse_answers_whatever_the_names_or_order
  # test_listen.test_identical_samples_need_no_question
  @R08 @tested
  Scenario: Avoid unnecessary transmission
    Given the caller explicitly asks about eligible recordings
    When only the names or order change for an equivalent cached question
    Then the answers correspond to the right recordings without sending them again
    And identical samples need no comparison request
    And a new transmission is announced

  # test_listen.test_position_or_disagreement_never_becomes_a_verdict
  # test_listen.test_choices_are_asked_both_ways_round
  # test_listen.test_unavailable_backends_explain_themselves_and_save_nothing
  @R09 @tested
  Scenario: Do not turn uncertain advice into approval
    Given a question with fixed choices about one recording
    When reversing the choices changes the preferred answer
    Then there is no stable verdict
    And unavailable service cannot be recorded as a successful answer

  # test_dialogue.test_any_line_can_be_asked_about_and_the_answers_are_kept
  # test_packet.test_answers_reach_a_finished_packet_until_a_release_starts
  @R10 @tested
  Scenario: Retain advice with its subject
    Given a packet exists for the current movie
    When the filmmaker explicitly asks about an unflagged line
    Then the answer is associated with that recording and available for review
    And a release already in progress keeps its original packet

  @R11 @policy @ignore
  Scenario: Show a checked film to the owner
    Given the filmmaker has watched the whole cut, examined important beats and reviewed sound as far as possible
    And recorded observations, fixes and uncertainty under this movie's hash
    When the gate passes
    Then the filmmaker presents its path, full SHA-256, duration, changes, open issues and limits of review
    And waits for the owner

  @R12 @policy @ignore
  Scenario: Respond to owner notes
    Given the owner has seen one candidate and now asks for a changed ending
    When the filmmaker revises the film
    Then the latest instruction supersedes conflicting brief text
    And a changed movie needs its own checks, review and explicit approval

  # test_crew.test_the_catalogue_names_every_cue_and_its_choices
  # test_crew.test_the_list_of_cues_names_every_choice
  # test_catalog.test_holds_are_searchable_worked_examples
  @R13 @tested @post28
  Scenario: Discover what a director can request without opening an episode
    When the filmmaker asks for "corner direct actions"
    Then the catalogue lists look, feel, hand, move, walk, place and idle choices
    And it also lists the gestures including bend, custom phrase keys and camera choices
    And help can find worked hand cues by intention such as phone at the ear or two hands on a pistol

  # test_crew.test_a_held_prop_leaves_the_picture_with_its_holder
  # test_crew.test_where_tells_the_props_that_are_in_view_or_asked_for
  @R14 @tested @post28
  Scenario: Inspect exactly the actors and props requested
    Given a cup on the set and a phone in a pocket
    When the filmmaker requests positions without a filter
    Then the visible actors and cup are reported and the stowed phone is omitted
    When the filmmaker names only the cup
    Then the cup's world and screen coordinates are reported without actor rows
    When the filmmaker names an actor and the phone
    Then both can be located even while the phone is stowed

  # test_crew.test_a_take_reports_the_words_it_was_cut_by
  @R15 @tested @post28
  Scenario: Examine words in an audition
    Given alternatives for "Well, that is all." with and without measured starts
    When the filmmaker inspects the line
    Then measured starts of 0, 0.5, 0.7 and 0.8 seconds appear at relative frames 0, 15, 21 and 24
    And the unmeasured alternative can still show estimates with the original word punctuation

  # test_crew.test_action_catalogue_json_names_fields_and_choices
  @R16 @tested @post28
  Scenario: Read the machine catalogue
    When an agent requests the action catalogue as JSON
    Then cues lists the six scene verbs and idle with settings and named choices
    And each entry under actions describes gesture controls, rise and fall as named fields
    And custom and camera identify the additional modes

  # test_crew.test_word_inspection_and_cues_share_the_sample_clock
  # test_direct.test_take_shows_current_picks_before_compile
  @Q11 @tested @post28
  Scenario: Compare an audition word with a placed cue
    Given a selected reading starts at sample 33599
    And the second "that" starts 1.001 seconds into the reading
    When the filmmaker inspects the line
    Then the measured take frame is 30 and the film frame for that.2 is 51
    And the scene resolves word.all.that.2 to frame 51
    And a reading without measurements uses the same labelled estimate in inspection and the edit

  # test_crew.test_rehearse_before_the_lock_uses_the_audition_and_labels_stand_ins
  @R17 @tested
  Scenario: Try blocking before choosing every take
    Given an auditioned line without a pick
    When the filmmaker rehearses a draft
    Then the projection uses the first read and reports the assumption without locking it
    And a changed recording is refused

  # test_previews.test_tries_are_independent_and_cannot_rename_a_cue
  # test_crew.test_checks_find_a_hand_through_what_it_holds_or_through_a_face
  @R18 @tested
  Scenario: Compare a grip with independent alternatives
    Given a cue holding a prop
    When the director tries two changes to that cue
    Then each variation starts from the same unchanged direction
    And the director can inspect mesh overlap on a selected frame even during a steady grip
    But a variation cannot rename the cue

  # test_previews.test_motion_strip_keeps_the_worst_pair_and_excludes_subtitles_and_cuts
  @R19 @tested
  Scenario: Inspect a fast move with a small strip
    Given a range inside one shot
    When the director requests a motion rehearsal
    Then the strip includes both frames of the greatest adjacent brightness change outside captions
    And at most eight frames are shown
    But a range crossing a cut is refused

  # test_look.test_every_shot_gets_a_picture_and_no_message_gets_too_many
  # test_look.test_a_broken_arm_is_named_shown_at_full_size_and_kept
  @R20 @tested
  Scenario: Have somebody who did not make the film look for broken bodies
    Given a finished review movie in which a sleeve ends in a hollow ring
    When the filmmaker runs "corner look 54"
    Then a fresh viewer gets one small picture for every started second of every shot
    And the finding names the person, the part, the time, the shot and its frames
    And the filmmaker gets a picture of that place at full size
    But a flaw the viewer calls rough is only counted

  # test_look.test_the_viewer_gets_the_page_the_pictures_and_nothing_else
  @R21 @tested
  Scenario: Show the viewer the pictures and nothing else
    When a viewer is asked to look at a movie
    Then it gets one page of instructions and the numbered pictures
    And it gets no tools, no memory and no film number

  # test_look.test_a_broken_arm_is_named_shown_at_full_size_and_kept
  # test_look.test_a_reason_settles_a_finding_for_this_movie_only
  # test_look.test_an_approved_or_released_film_is_left_alone
  @R22 @tested
  Scenario Outline: Look only once at each exact movie
    Given somebody has looked at the review movie
    When <event> and the filmmaker asks for a look again
    Then <outcome>
    Examples:
      | event                    | outcome                                     |
      | nothing has changed      | the kept answer returns and nothing is sent |
      | the movie was made again | the new movie is looked at                  |
      | the owner has approved   | nothing is sent and the record stays        |

  # test_look.test_a_reason_settles_a_finding_for_this_movie_only
  # test_look.test_the_message_for_a_repair_stands_on_its_own
  @R23 @tested
  Scenario: Disagree with the viewer in the open
    Given a finding that the picture at full size does not bear out
    When the filmmaker says in a sentence what the picture shows instead
    Then the finding needs no repair in this exact movie
    And the owner hears where to look and what both sides say
    But "looks fine" is refused as a reason

  # test_look.test_a_broken_arm_is_named_shown_at_full_size_and_kept
  # test_look.test_the_viewer_gets_the_page_the_pictures_and_nothing_else
  # test_look.test_the_second_viewer_steps_in_and_a_failure_is_said_aloud
  # test_look.test_an_answer_that_skips_or_invents_pictures_does_not_count
  # test_look.test_a_viewer_that_takes_too_long_is_ended_and_the_next_one_asked
  # test_batch.test_a_film_nobody_could_look_at_is_reported_as_such
  @R24 @tested
  Scenario Outline: Swap who looks and change nothing else
    Given the first viewer <first>
    And the second viewer <second>
    When a review movie needs a look
    Then <outcome>
    Examples:
      | first          | second                          | outcome                                                 |
      | answers        | is never asked                  | the first answer counts                                 |
      | is signed out  | gets the same page and pictures | the second answer counts and the failure is on record   |
      | skips pictures | names pictures it never got     | neither answer counts                                   |
      | is signed out  | has used up its allowance       | the film goes on and the owner hears that nobody looked |
      | takes too long | gets the same page and pictures | the first one is ended and the second answer counts     |

  # test_batch.test_a_broken_film_is_repaired_before_the_owner_hears_of_it
  # test_batch.test_two_repairs_are_enough_and_the_report_says_what_is_left
  # test_batch.test_a_restart_does_not_skip_the_look
  # test_batch.test_a_repair_needs_to_know_what_is_broken
  @R25 @tested
  Scenario: Repair a broken film before its owner hears of it
    Given a batch finished a film and the viewer calls a sleeve broken
    When the batch goes on
    Then a fresh filmmaking chat gets the finding and makes the review movie again
    And the new movie is looked at too
    And whatever is still broken after two repairs goes into the report
    And a batch that was interrupted still has every film looked at
    But no chat is sent to repair a film without hearing what is broken

  # test_look.test_a_broken_arm_is_named_shown_at_full_size_and_kept
  # test_look.test_a_fault_that_passes_in_a_blink_needs_no_repair
  # test_look.test_a_closer_look_that_fails_leaves_the_fault_standing
  @R27 @tested
  Scenario Outline: Let a fault pass that is gone in a blink
    Given the viewer calls something broken in <pictures>
    When <closer look>
    Then <outcome>
    And the line between the two is a third of a second
    Examples:
      | pictures                      | closer look                                  | outcome                 |
      | two pictures of the same shot | no closer look is needed                     | it stays broken         |
      | a single picture              | a closer look finds it in 12 frames in a row | it stays broken         |
      | a single picture              | a closer look finds it in 3 frames in a row  | it is only written down |
      | a single picture              | the viewer cannot take a closer look         | it stays broken         |

  # test_look.test_only_pictures_corner_made_leave_this_computer
  # test_look.test_each_sending_is_announced_and_a_kept_answer_sends_nothing
  # test_look.test_another_cut_can_be_looked_at_without_a_record
  # test_look.test_nothing_but_an_explicit_command_asks
  @R28 @tested
  Scenario Outline: Send nothing but Corner's own pictures, and say so first
    Given <movie>
    When the filmmaker asks for a look at it
    Then <outcome>
    And no other command of Corner ever sends a picture
    Examples:
      | movie                                      | outcome                                                    |
      | a review movie nobody has looked at        | a line says how many pictures go to whom before they leave |
      | a review movie somebody has looked at      | the kept answer returns without such a line                |
      | another cut of the film, named by its path | its pictures are looked at and nothing is kept             |
      | reference footage, or a file from anywhere | it is refused because nothing shows that Corner made it    |

  # test_look.test_the_gate_says_what_the_viewer_said_and_never_refuses_for_it
  @R29 @tested
  Scenario Outline: Say at the gate what the viewer said
    Given a review movie that is ready for the owner
    And <look>
    When the filmmaker runs "corner gate 54"
    Then <line>
    And the gate passes, because the viewer only gives advice
    Examples:
      | look                                   | line                                            |
      | nobody has looked at this version      | it says so and names the command that does it   |
      | a fresh viewer found nothing broken    | it says that a viewer looked and found nothing  |
      | a sleeve is called broken and still is | it says when the sleeve shows and what is wrong |

  # test_look.test_a_change_to_the_viewer_never_makes_a_film_out_of_date
  @R30 @tested
  Scenario: Improve the viewer while a film waits for its owner
    Given a review movie that waits for the owner
    When the page or the program of the viewer changes
    Then the review movie stays valid and nothing is rendered again

  # benchmarks/AUDIT-57-66.md, six review movies rendered again on 30 December 2026 after one settings line
  @R31 @tested
  Scenario: Change the settings of a batch while a film waits for its owner
    Given a review movie that waits for the owner
    When the settings, the questions or the vocabulary of the batch change
    Then the review movie stays valid and nothing is rendered again
    But a change to a function that films share asks for a new movie

  # test/picture_check/README.md, looks by real viewers on 28 December 2026
  @R26 @observed @ignore
  Scenario Outline: Tell a broken arm from a repaired one
    Given <movie>
    When Claude looks at it
    Then <outcome>
    Examples:
      | movie                                             | outcome                                             |
      | each of the four old versions of Part 53          | Gus's sleeve and hand are called broken             |
      | the released Part 53                              | nothing is called broken                            |
      | the released Parts 42, 46 and 47                  | a sleeve or hand is called broken and really is     |
      | the other nine released films from Parts 41 to 52 | nothing is called broken                            |
      | Part 55 with a cuff that opens for three frames   | it is only written down                             |
      | the old version of Part 22 with the strange squat | it is only called rough, so this fault gets through |
