"""A line that was only written differently passes, a line that sounds different never does."""
import time
import unittest

from hypothesis import given, strategies as st

from common import TOOLS
from cornerctl.spelling import alike, say


class Spelling(unittest.TestCase):
    def test_figures_and_short_forms_from_the_films(self):
        for heard, text in (
                ('You pressed it nine times today', 'You pressed it 9 times today.'),
                ('Three sets of three.', '3 sets of 3.'),
                ('A hundred and twelve thousand steps yesterday.', '112,000 steps yesterday.'),
                ('For the record, at 815 Thursday evening', 'For the record, at eight fifteen Thursday evening'),
                ('Twelve oh six', '12:06.'), ('Every day at two o\'clock.', 'Every day at 2:00.'),
                ('That was the third floor board.', 'That was the 3rd floorboard.'),
                ('They took two million dollars.', 'They took $2 million.'), ('Fifteen hundred dollars', '$1,500'),
                ('Marv 50\'s good', 'Marv, fifty\'s good.'), ('Fifty percent', '50%'), ('Forty first', '41st'),
                ('And the car has never been cleaner.', 'And the car\'s never been cleaner.'),
                ('What I\'m going to do at half past one.', 'What I\'m gonna do at half past 1.'),
                ('Cause from here, take them off, okay?', '\u2019Cause from here, take \u2019em off, OK?')):
            self.assertTrue(alike(heard, text), (heard, text))
            self.assertTrue(alike(text, heard), (text, heard))

    def test_a_word_that_sounds_different_is_never_forgiven(self):
        for heard, text in (
                ('I work with less.', 'I\'ve worked with less.'), ('Marv, fifties good.', 'Marv, fifty\'s good.'),
                ('They scratched that piano', 'They scratch that piano'), ('Make it one prayer', 'Make it 100 prayer'),
                ('Fourteen', '40'), ('Two billion dollars', '$2 million'), ('Fifty', '50%'), ('The three', 'The 3rd'),
                ('Take him off', 'Take \'em off'), ('Okay.', 'K.'), ('', 'Hello.'), ('Hello. Hello.', 'Hello.')):
            self.assertFalse(alike(heard, text), (heard, text))
            self.assertFalse(alike(text, heard), (text, heard))

    @given(st.text(max_size=60))
    def test_every_text_is_like_itself(self, text):
        self.assertTrue(alike(text, text))

    @given(st.integers(0, 10**10), st.integers(0, 10**10))
    def test_a_number_is_only_like_its_own_name(self, n, other):
        for figure in (str(n), f'{n:,}'):
            self.assertTrue(alike(f'about {say(n)} goons', f'about {figure} goons'))
            self.assertEqual(alike(f'about {say(other)} goons', f'about {figure} goons'), n == other)

    def test_a_whole_film_takes_no_time(self):
        line = 'Make it 100 at 3:15 for $2,000, and what\'s gonna be 1998 or 250 goons? '
        said = 'Make it one hundred at three fifteen for two thousand dollars and what is going to be nineteen ninety eight or two fifty goons '
        start = time.monotonic()
        self.assertTrue(alike(said * 40, line * 40))
        self.assertFalse(alike(said * 39 + said.replace('fifteen', 'fifty'), line * 40))
        self.assertLess(time.monotonic() - start, 2)


if __name__ == '__main__':
    unittest.main()
