Feature: A readable film on one picture and sound clock
  Captions use the written words. The voice performance sets their time.
  A cue may linger for reading and may be split without rewriting the line.

  # engine/soundstage.py Session.render, verify
  @S01 @observed
  Scenario: Assemble a complete mix
    Given a 1500-frame edit with locked takes
    When the film is mixed
    Then dialogue, atmosphere, foley and music are separate finite stereo layers
    And each layer, their exact premix sum and the PCM24 mix cover 2400000 samples per channel at 48 kHz
    And dialogue is zero outside spoken intervals
    And changing a take's length in processing is rejected

  # test_production.test_session_clock_stems_and_guard
  @S02 @tested
  Scenario Outline: Refuse inconsistent sound layers
    Given a prepared mix with <defect>
    When the sound is checked
    Then verification fails
    Examples:
      | defect                                  |
      | a layer changed without its premix      |
      | a layer at 44100 Hz                     |
      | audible dialogue during declared silence |

  # test_production.test_films_open_however_they_like
  # test_production.test_an_isolated_opening_is_checked_when_asked
  @S03 @tested
  Scenario: Require an isolated opening only when declared
    Given the scene calls for speech alone before a named sample
    When another layer makes sound in that interval
    Then isolation fails
    But the same opening need not be voice-only without that instruction

  # test_subtitles.test_lines_fit_and_keep_every_word
  # test_subtitles.test_the_filmmaker_can_split_a_line
  @S04 @tested
  Scenario: Split a long line
    Given speech too long to fit one caption
    When the words are split automatically or by the filmmaker
    Then each part fits at most two lines
    And joining the words reproduces the script in order
    And a changed word or an unbreakable word too wide to draw is refused

  # test_subtitles.test_a_dash_is_refused_and_a_hyphen_is_not
  # test_subtitles.test_a_missing_letter_is_refused_and_accents_are_not
  @S05 @tested
  Scenario Outline: Keep drawable punctuation and reject delivery marks
    Given a caption containing <text>
    When the layout is prepared
    Then the caption is <result>
    Examples:
      | text                   | result   |
      | a hyphen within a word | accepted |
      | a supported accent     | accepted |
      | an em dash             | refused  |
      | a standalone hyphen    | refused  |
      | a missing glyph        | refused  |

  # test_subtitles.test_text_stays_long_enough_to_read
  # test_subtitles.test_the_next_line_and_the_end_of_the_film_come_first
  @S06 @tested
  Scenario: Leave the audience time to read
    Given "Duck!" is spoken in frames 0 through 8 of an uninterrupted shot
    When the next line and film end are far away
    Then the caption stays until exclusive frame 24
    And any extension is bounded by the next non-overlapping line and the film end

  # test_subtitles.test_lines_that_meet_inside_one_frame_take_turns
  # test_subtitles.test_overlapping_speakers_are_both_readable
  @S07 @tested
  Scenario Outline: Resolve simultaneous captions
    Given different speakers <timing>
    When their captions appear
    Then <layout>
    Examples:
      | timing                                         | layout                                          |
      | hand over at the same sample inside frame 40   | frame 40 belongs to the incoming caption        |
      | intentionally speak over each other at frame 50 | both captions show in separate boxes at frame 50 |

  # test_subtitles.test_the_file_holds_exactly_what_is_drawn
  # test_subtitles.test_the_gate_reads_it_against_the_approved_lines
  # test_subtitles.test_previews_show_the_same_layout
  @S08 @tested
  Scenario: Keep the sidecar subtitles and the picture together
    Given approved lines and shot-specific subtitle placement
    When the subtitle file is read back and previews drawn
    Then its words and frame boundaries agree with the prepared captions
    And the smaller picture has the corresponding layout
    And a script mismatch fails the caption check

  # test_subtitles.test_a_covered_mouth_names_a_free_place
  # test_subtitles.test_hidden_faces_and_creatures_without_landmarks_are_left_out
  @S09 @tested @post28
  Scenario: A caption covers a known face
    Given a subtitle crosses the visible mouth of a measured actor
    And another height is free
    When placement is reviewed
    Then the warning identifies the conflict and suggests a free height
    And the report makes no claim about hidden faces without landmarks

  # test_subtitles.test_every_frame_of_every_subtitle_is_read_back
  # test_subtitles.test_missing_wrong_and_lingering_text_is_refused
  @S10 @tested
  Scenario: Check the decoded text
    Given a subtitle with no adjoining text in its box
    When the decoded movie is screened
    Then the expected lettering must be visible on every active frame
    And missing or wrong lettering or text persisting onto the next frame fails screening

  # engine/soundstage.py listen, cornerctl/dialogue.py flagged
  @S11 @observed
  Scenario: Flag uncertain dialogue for a person
    Given a decoded line comes back with other words on both tries but passes the audio checks
    When the review packet is assembled
    Then the line is identified for listening
    And the mismatch alone neither changes the script nor rejects the movie

  # test_production.test_named_effects_and_custom_samples_share_the_clock
  @S12 @tested
  Scenario: Anchor sound design to the action
    Given a named moment on frame 15
    When an effect is placed a frame before it
    Then its sound starts on the frame 14 sample boundary in its own atmosphere or foley stem
    And a custom recording can use the same moment with frame and sample offsets
    And repeating the design reproduces the same samples without adding to dialogue or music

  # test_production.test_encoded_audio_padding_overlap_and_film_override
  # test_production.test_real_aac_probe_and_final_review_are_independent
  @S13 @tested
  Scenario: Measure the encoded master on the film clock
    Given an AAC track with overlapping lines and trailing encoder padding
    When Corner measures dialogue and pauses
    Then each spoken sample counts once and padding contributes to neither region
    And the speech lead must exceed the film's limit, normally 10 dB, when both regions exist
    And the film's current limit applies to reused measurements

  # test_resources.test_ordered_deduplication
  # test_production.test_measure_reuse_and_hash_lock
  # test_movie.test_duplicate_misses_are_asked_once
  # test_movie.test_only_new_bytes_and_new_judges_are_asked
  @S14 @tested
  Scenario: Recognize identical inputs once within a batch
    Given repeated requests including a previously unseen recording
    When local recognition runs
    Then distinct misses are answered in first occurrence order and all results return in request order
    And one question about a take answers both what was said and when each word starts
    And a fresh soundtrack check ignores saved answers

  # test_spelling.test_figures_and_short_forms_from_the_films
  # test_spelling.test_a_word_that_sounds_different_is_never_forgiven
  # test_spelling.test_every_text_is_like_itself
  # test_spelling.test_a_number_is_only_like_its_own_name
  # test_spelling.test_a_whole_film_takes_no_time
  @S15 @tested
  Scenario Outline: Tell another spelling from another word
    Given a line written as "<written>"
    When the transcriber writes "<heard>"
    Then the line <verdict>

    Examples:
      | written                | heard                    | verdict            |
      | 9 times                | nine times               | passes             |
      | 12:06.                 | Twelve oh six            | passes             |
      | the car's never        | the car has never        | passes             |
      | I've worked with less. | I work with less.        | counts as misheard |
      | $2 million             | two billion dollars      | counts as misheard |

  # test_production.test_another_spelling_or_a_right_second_try_clears_a_line
  # test_dialogue.test_a_right_second_try_is_not_questioned_again
  @S16 @tested
  Scenario: Believe the second try
    Given a decoded line comes back with other words
    When the same samples with a fifth of a second of silence on both sides come back right
    Then nobody is asked to listen to the line
    But a low correlation with the locked take still flags it
    And earlier records keep the flags they were released with
