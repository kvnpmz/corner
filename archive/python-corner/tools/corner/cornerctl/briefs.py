"""Write and check episode briefs. The shared half always comes from PROMPT_TEMPLATE.md.

A planner supplies the title and the film section. Everything else is generated, and the last
line of a saved brief records the fingerprint of that shared text so a later edit shows.
"""
import re

from . import contracts, series
from .config import Layout
from .errors import RefusedError, UsageError
from .util import owned, place

TEMPLATE = 'PROMPT_TEMPLATE.md'
FILM = '## This film'
SHARED = '## How to work'
HEAD = re.compile(r'^# The Corner • Part (?P<n>\S+)(?: • (?P<title>.+?))?\s*$', re.M)
MARK = re.compile(r'\n+<!-- corner brief 1, shared text ([0-9a-f]{64}) -->\s*\Z')
FILES = re.compile(r'(?<![\w./-])(/workspace/|\.\./|archive/|films/|library/|engine/|kit/|reference/)([\w./+-]*\w)')
RETIRED = re.compile(r'(?<![\w./-])next/(?:EPISODE|SCRIPT|PROMPT|candidate|cues|voices|checks|work|media|run|build)')


def split(text, name):
    """The text before the film section, the film section and the shared section."""
    lines = text.splitlines(keepends=True)
    starts = [i for i, line in enumerate(lines) if line.rstrip() == FILM]
    ends = [i for i, line in enumerate(lines) if line.rstrip() == SHARED]
    if len(starts) != 1 or len(ends) != 1 or ends[0] < starts[0]:
        raise RefusedError(f'{name} needs one "{FILM}" section followed by one "{SHARED}" section')
    return ''.join(lines[:starts[0]]), ''.join(lines[starts[0]:ends[0]]), ''.join(lines[ends[0]:])


def template(root):
    return split(contracts.read(root/TEMPLATE).decode(), TEMPLATE)


def fingerprint(text):
    """The shared text of a brief without its title, which the planner owns."""
    intro, _, shared = split(MARK.sub('\n', text), 'the brief')
    intro = HEAD.sub(lambda m: f'# The Corner • Part {m["n"]}', intro, count=1)
    return contracts.sha(f'{intro.strip()}\n\n{shared.strip()}'.encode())


def compose(root, n, title, film, earlier=None):
    """The finished brief for Part n from the planner's title and film section.

    The shared half comes from the template, or from the earlier brief of a film that is already being made.
    """
    intro, _, shared = split(MARK.sub('\n', earlier), 'the brief') if earlier else template(root)
    if earlier:
        intro = HEAD.sub(lambda m: f'# The Corner • Part {n} • {title}' + m[0][len(m[0].rstrip()):], intro, count=1)

    def fill(text):
        return text.replace('{{N}}', str(n)).replace('{{title}}', title)

    text = f'{fill(intro)}{film.replace("{{N}}", str(n)).strip()}\n\n{fill(shared).strip()}\n'
    return f'{text}\n<!-- corner brief 1, shared text {fingerprint(text)} -->\n'


def supplied(text):
    """(title or None, film section) from a planner's file, which may be a whole earlier brief."""
    head = HEAD.search(text)
    title = head['title'] if head else None
    lines = text.splitlines()
    starts = [i for i, line in enumerate(lines) if line.rstrip() == FILM]
    ends = [i for i, line in enumerate(lines) if line.rstrip() == SHARED]
    if len(starts) > 1 or len(ends) > 1:
        raise RefusedError(f'keep one "{FILM}" section in the file')
    if not starts:
        if ends:
            raise RefusedError(f'put the film\'s own text under "{FILM}"')
        body = [line for line in lines if not HEAD.fullmatch(line)]
        lines, starts = [FILM, *body], [0]
        ends = []
    film = '\n'.join(lines[starts[0]:ends[0] if ends else None])
    if title and '{{' in title:
        title = None
    return title, MARK.sub('', film)


def sections(film):
    """{heading: text below it} for each ### heading of a film section."""
    parts = re.split(r'^### +(.+?)\s*$', film, flags=re.M)
    return dict(zip(parts[1::2], (text.strip() for text in parts[2::2]), strict=True))


def problems(text, n):
    """Everything that stops production from starting with this brief."""
    found = []
    head = HEAD.search(text)
    if not head or head['n'] != str(n):
        found.append(f'the first heading must be "# The Corner • Part {n} • title"')
    elif not (head['title'] or '').strip():
        found.append('the film has no title')
    marks = re.findall(r'\{\{.*?\}\}|\{\{|\}\}', text, re.S)
    if marks:
        found.append('unfinished placeholders ' + ', '.join(dict.fromkeys(m[:40] for m in marks))[:200])
    others = sorted(set(re.findall(r'episodes/part(\d+)', text)) - {str(n)}, key=int)
    if others:
        found.append(f'paths of another episode, episodes/part{others[0]}, use episodes/part{n}')
    if re.search(r'episodes/part(?!\d)', text):
        found.append(f'an episode path without its number, use episodes/part{n}')
    if RETIRED.search(text):
        found.append(f'a path in next/, the retired layout, use episodes/part{n}')
    mark = MARK.search(text)
    try:
        _, film, _ = split(text, 'the brief')
    except RefusedError as exc:
        return found + [str(exc)]
    found += [f'nothing is written under "### {name}"' for name, body in sections(film).items() if not body]
    if not mark:
        found.append('it was not written by corner prompt save, so its shared text cannot be trusted')
    elif mark[1] != fingerprint(text):
        found.append(f'the shared text outside "{FILM}" was changed')
    return found


def cautions(root, n, text):
    """Things worth a look that do not stop production."""
    found = []
    missing = []
    for prefix, rest in FILES.findall(text):
        if re.search(rf'episodes/part{n}(?!\d)', prefix + rest):
            continue
        base = contracts.workspace(root) if prefix == 'archive/' else root
        path = (base/(prefix + rest)).resolve()
        if not path.exists() and prefix + rest not in missing:
            missing.append(prefix + rest)
    if missing:
        found.append('not found on this machine ' + ', '.join(missing[:4]))
    mark = MARK.search(text)
    try:
        intro, _, shared = template(root)
        head = HEAD.search(text)
        current = compose(root, n, (head['title'] if head else None) or 'x', f'{FILM}\nx')
        if mark and mark[1] != fingerprint(current):
            found.append('its shared text is older than PROMPT_TEMPLATE.md, saving it again brings it up to date')
        wanted = sections(template(root)[1])
        have = sections(split(text, 'the brief')[1])
        gone = [name for name in wanted if name not in have]
        if gone:
            found.append('no section ' + ', '.join(gone))
    except RefusedError as exc:
        found.append(str(exc))
    return found


def saved(root, n):
    """(text, SHA-256) of the brief in the slot, or (None, None)."""
    path = contracts.slot(root, n)/'PROMPT.md'
    if not path.exists():
        return None, None
    data = contracts.read(path)
    return data.decode(), contracts.sha(data)


def title(root, n):
    """The film's title from its saved brief, or None."""
    head = HEAD.search(saved(root, n)[0] or '')
    return head['title'] if head else None


def repair(n, digest):
    """The command that regenerates a saved brief around its own film section."""
    return f'corner prompt save {n} episodes/part{n}/PROMPT.md --replace {digest}'


def draft(root, n, text, title=None, earlier=None):
    """A checked brief from a planner's file, or a refusal that names every problem."""
    found, film = supplied(text)
    title = ' '.join((title or found or '').split())
    if not title:
        raise UsageError(f'name the film with --title, or start the file with "# The Corner • Part {n} • title"')
    brief = compose(root, n, title, film, earlier)
    wrong = problems(brief, n)
    if wrong:
        raise RefusedError('finish the brief first: ' + '. '.join(wrong))
    return brief


def named(text, old):
    """The title in a planner's file, or else the one the brief in the slot already has."""
    head = HEAD.search(old or '')
    return supplied(text)[0] or (head['title'] if head else None)


def revisable(root, n, replace):
    """The brief in the slot and its SHA-256, once it is clear that the caller may write one.

    A film in production keeps its shared half and needs the old SHA-256, because its maker works from it.
    """
    word, why, hint = series.state(root, n)
    if word == 'production':
        series.insist_unapproved(Layout(root), n)
        if replace is None:
            raise RefusedError(f'{why}. To revise its brief, add --replace and the SHA-256 that corner prompt check {n} '
                               'prints', next_hint=hint)
    elif word not in ('free', 'planned'):
        raise RefusedError(why, next_hint=hint)
    old, digest = saved(root, n)
    if old is not None and replace is None:
        raise RefusedError(f'Part {n} already has a brief, SHA-256 {digest}. Name that SHA-256 with --replace '
                           'to revise it', next_hint=f'corner prompt check {n}')
    if replace is not None and replace != digest:
        raise RefusedError(f'Part {n} has no brief to replace' if old is None else
                           f'the brief changed since you read it, it is now SHA-256 {digest}',
                           next_hint=f'corner prompt check {n}')
    return word, old, digest


def save(root, lock_dir, n, text, title=None, replace=None):
    """Claim the number with a new brief, or revise one whose old SHA-256 the caller names."""
    with contracts.lock(lock_dir, 'new'):
        contracts.between(root)
        word, old, digest = revisable(root, n, replace)
        data = draft(root, n, text, title or named(text, old), old if word == 'production' else None).encode()
        folder = contracts.slot(root, n)
        if word == 'production':
            kept = folder/'checks/briefs'
            kept.mkdir(parents=True, exist_ok=True)
            owned(kept, folder)
            if not (kept/f'{digest[:12]}.md').exists():
                place(kept, f'{digest[:12]}.md', old.encode())
        if not folder.exists():
            folder.parent.mkdir(exist_ok=True)
            folder.mkdir()
            owned(folder, folder.parent)
        place(folder, 'PROMPT.md', data, replace=old is not None)
        return folder/'PROMPT.md', contracts.sha(data), 'new plan' if old is None else 'revision'
