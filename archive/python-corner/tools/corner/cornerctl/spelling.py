"""Tell a line that was only written differently from a line that was heard differently.

"2 minutes" and "two minutes" sound the same, and a transcriber that likes to write things out turns
"could've" into "could have" and "the car's never" into "the car has never". alike says whether two
texts are the same words under any usual way of saying them. It never forgives a word that sounds different.
"""
from os.path import commonprefix
import re

ONES = ('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen '
        'seventeen eighteen nineteen').split()
TENS = 'zero ten twenty thirty forty fifty sixty seventy eighty ninety'.split()
ORDINAL = dict(one='first', two='second', three='third', five='fifth', eight='eighth', nine='ninth', twelve='twelfth')
FIGURE = re.compile(r'(\$)?(\d{1,3}(?:,\d{3})+|\d+)(?:(:)(\d\d)|(st|nd|rd|th)\b|(\s+(?:thousand|million|billion)\b|%))?')
SHORT = [(re.compile(form), full) for form, full in (
    (r"\b(could|should|would|might|must)'ve\b", [r'\1 have']), (r"'em\b", ['them']), (r"'cause\b", ['because']),
    (r'\bgonna\b', ['going to']), (r'\bwanna\b', ['want to']), (r'\bgotta\b', ['got to']),
    (r'\bo\.?k\b', ['okay']), (r"\bo'(?=\s)", ['oh']), (r"(?<=\w)'s\b", [' is', ' has']))]


def letters(text):
    """Only the letters and digits of a text, in small letters."""
    return re.sub(r'[\W_]', '', text.casefold())


def say(n):
    """A whole number the way it is read aloud, without the word and."""
    if n < 20:
        return ONES[n]
    if n < 100:
        return TENS[n // 10] + (' ' + ONES[n % 10] if n % 10 else '')
    for size, name in ((10**9, 'billion'), (10**6, 'million'), (1000, 'thousand'), (100, 'hundred')):
        if n >= size:
            return f'{say(n // size)} {name}' + (' ' + say(n % size) if n % size else '')


def clock(hours, minutes):
    """12:06 as twelve oh six and 8:15 as eight fifteen."""
    tail = ['', "o'clock"] if minutes == 0 else ['oh ' + ONES[minutes]] if minutes < 10 else [say(minutes)]
    return [f'{say(hours)} {t}' for t in tail]


def ordinal(number):
    """Third for three and forty first for forty one."""
    head, _, last = number.rpartition(' ')
    return f'{head} ' + (ORDINAL.get(last) or (last[:-1] + 'ieth' if last.endswith('y') else last + 'th'))


def readings(match):
    """Every usual way to say one figure."""
    dollars, digits, colon, minutes, nth, size = match.groups()
    n = int(digits.replace(',', ''))
    if colon:
        return clock(n, int(minutes))
    said = [ordinal(say(n)) if nth else say(n)]
    hours, minutes = divmod(n, 100)
    if not minutes and 10 < hours < 100:
        said.append(say(hours) + ' hundred')
    elif minutes and not dollars and ',' not in digits and len(digits) in (3, 4):
        said += clock(hours, minutes)
    if n >= 100 and said[0].startswith('one '):
        said.append('a' + said[0][3:])
    said += [s.replace('hundred ', 'hundred and ') for s in said if 'hundred ' in s]
    if size:
        said = [s + (' percent' if size == '%' else size) for s in said]
    return said + [s + ' dollars' for s in said if dollars]


def spoken(text):
    """A text as pieces in the order they are spoken, each with every way to say it."""
    text = text.casefold().replace('\u2019', "'")
    found = [(m.span(), readings(m)) for m in FIGURE.finditer(text)]
    found += [(m.span(), [m[0], *map(m.expand, full)]) for form, full in SHORT for m in form.finditer(text)]
    pieces, at = [], 0
    for (start, end), ways in sorted(found):
        pieces += [[text[at:start]], ways]
        at = end
    return [{letters(way) for way in ways} for ways in [*pieces, [text[at:]]]]


def alike(heard, text):
    """Whether two texts are the same words, however their figures and short forms are written."""
    a, b = spoken(heard), spoken(text)
    seen, todo = set(), [(0, 0, '', '')]
    while todo:
        i, j, x, y = todo.pop()
        same = len(commonprefix([x, y]))
        state = i, j, x[same:], y[same:]
        if state in seen or all(state[2:]):
            continue
        seen.add(state)
        i, j, x, y = state
        if not x and i < len(a):
            todo += [(i + 1, j, way, y) for way in a[i]]
        elif not y and j < len(b):
            todo += [(i, j + 1, x, way) for way in b[j]]
        elif not x and not y:
            return True
    return False
