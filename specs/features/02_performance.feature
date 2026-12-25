Feature: Lock dialogue and turn a scene into a timed performance
  Times are zero based. An interval includes its start and excludes its end.

  # engine/voicebank.py lines, audition, conform
  @T01 @observed
  Scenario: Keep the words separate from their delivery
    Given the script has a unique line ID for a listed actor
    And its voice entry gives direction and at least two distinct audition keys
    When audition succeeds and the filmmaker inspects that line
    Then there are measured alternatives with clips and transcriptions
    And a pronunciation variant retains the script caption

  # test_production.test_bad_voice_script_and_silent_take
  # test_production.test_speaker_routing_and_custom_alternate
  @T02 @tested
  Scenario: Preserve the voices of the leads
    Given Marv and Gus speak and a guest has a listed alternate voice
    When their readings are resolved
    Then Marv uses jean and Gus uses javert
    And the guest can audition a different supported guest voice

  # engine/voicebank.py lines, take, conform
  @T03 @observed
  Scenario Outline: Refuse a reading that cannot be trusted
    Given <defect>
    When audition or take selection reaches that line
    Then the line cannot enter a new valid take lock
    Examples:
      | defect                                               |
      | a duplicate script ID                                |
      | a mismatch between script and reading IDs            |
      | an unlisted speaker                                  |
      | a direction with only one read                       |
      | a near-silent recording                              |
      | a changed repair under the same stored repair name   |
      | two selected voices for the same speaker             |
      | a missing selection reason                           |
      | an audition clip changed after transcription         |

  # test_direct.test_replacement_take_and_job_result
  # test_production.test_measure_reuse_and_hash_lock
  @T04 @tested
  Scenario: Take approval is specific to the chosen recordings
    Given the filmmaker locked a measured reading with a reason
    When the chosen recording is replaced under the same name
    Then the old selection no longer suffices for preparation
    And no movie release is approved by locking takes

  # engine/voicebank.py lines, conform and engine/production.py captions
  @T05 @observed
  Scenario: No dialogue is an explicit choice
    Given the script has no spoken cues and the line list is empty
    When the filmmaker marks the scene silent and auditions and locks it
    Then the dialogue schedule and generated subtitle list can both be empty
    And the film still needs a valid soundtrack

  # engine/voicebank.py conform, engine/directed.py locked
  @T06 @observed
  Scenario Outline: Map exact sample intervals to all touched frames
    Given a valid take starting at sample <start> with <count> samples
    When the performance is scheduled at 48000 samples per second and 30 fps
    Then its first frame is <first> and its exclusive end frame is <end>
    Examples:
      | start | count | first | end |
      | 0     | 1600  | 0     | 1   |
      | 1599  | 2     | 0     | 2   |
      | 3200  | 1601  | 2     | 4   |

  # engine/voicebank.py conform, engine/check.py editorial
  @T07 @observed
  Scenario Outline: Schedule interruptions without conflicting performances
    Given a take for Marv covers samples 0 through 3199
    When the next line for <actor> starts at sample <sample> with overlap <declared>
    Then that schedule is <result>
    Examples:
      | actor | sample | declared | result   |
      | Gus   | 1600   | true     | accepted |
      | Gus   | 1600   | false    | rejected |
      | Marv  | 1600   | true     | rejected |
      | Marv  | 3200   | false    | accepted |

  # test_direct.test_film_length_uses_the_resolved_end
  # test_production.test_movie_check_requires_a_full_length_edit
  @T08 @tested
  Scenario Outline: Apply duration bounds to the resolved film
    Given a valid continuous edit whose end resolves to <frames> frames
    When the complete film is compiled or checked
    Then the duration is <outcome>
    Examples:
      | frames | outcome  |
      | 1499   | rejected |
      | 1500   | accepted |
      | 1800   | accepted |
      | 1801   | rejected |

  # engine/directions.py resolve_scene, engine/check.py editorial
  @T09 @observed
  Scenario: Carry speech across a cut
    Given line reply by Gus covers frames 80 through 109
    And Gus is visible before the cut at frame 100 and absent afterwards
    When the edit is assembled
    Then both shots list reply and Gus as speaking
    And only the second shot lists Gus offscreen
    And frame 100 belongs only to the second shot

  # test_direct.test_real_ending_graph
  # test_direct.test_compact_and_named_are_equivalent
  @T10 @tested
  Scenario: Retiming follows the source line
    Given a cut three frames before a line ends and a blink tied to that line
    When the line end moves from frame 1533 to 1539
    Then the cut moves from frame 1530 to 1536 and the blink shifts six frames
    And equivalent compact and named directions yield the same movement

  # test_direct.test_fail_closed
  # test_direct.test_cut_cycle_and_camera
  @T11 @tested
  Scenario Outline: Reject an impossible edit
    Given a scene with <defect>
    When its direction is checked
    Then it fails with a location or cue to repair
    Examples:
      | defect                           |
      | a circular timing reference      |
      | a missing timing target          |
      | a first shot after frame zero    |
      | an invalid camera                |

  # test_direct.test_camera_and_speech_independent
  # test_scene_checks.test_silent_custom_rig_and_one_frame_shot
  @T12 @tested
  Scenario: Sample a camera at picture boundaries
    Given a camera move over a shot of at least two frames
    When the camera track is resolved
    Then the first and last pictures use the specified endpoints
    And a single-frame shot can also be sampled

  # test_direct.test_overlap_and_explicit_blend
  @T13 @tested
  Scenario: Resolve an intentional gesture overlap
    Given two gestures make nonzero contributions to the same control of one actor on one frame
    When the later gesture has no blending instruction
    Then direction fails
    When the later contribution is explicitly additive
    Then both contributions can be used

  # engine/directions.py animate, engine/gestures.py timing
  @T14 @observed
  Scenario: Protect speech from pose overrides
    Given an actor has a base pose and a locked speech interval
    When gesture and speech tracks are combined
    Then the speech articulation controls jaw, fric, round and wide
    And a silent mouth gesture active during that actor's speech is rejected
    And nonfinite motion is rejected

  # test_stillness.test_a_named_part_follows_the_edit
  # test_stillness.test_a_hold_needs_a_reason_and_stays_in_its_shot
  @T15 @tested
  Scenario: Declare an intentional pause
    Given a shot with a reasoned hold tied to a moving cut
    When the scene is retimed
    Then the hold follows its anchors
    And an empty reason or a hold outside its shot is rejected
