"""Ask a film that draws its own stage what the ready-made one lacks.

The question holds nothing up. It stops once the film draws with studio.scene or answers in one line of staging.py,
OWN_STAGE = "the side window stands halfway down". Audits read the answers to see what the ready-made stage should learn.
"""
import ast

from .errors import CornerError

ANSWER = 'OWN_STAGE'
FEWEST_WORDS = 3
QUESTION = (
    'This film draws its own stage. The ready-made one does sets, light, people, shadows, the coupe and the pistol: '
    'corner help "Drawing the scene"',
    f'If your film needs something it can\'t do, keep yours and say what in staging.py, {ANSWER} = "the side window '
    'stands halfway down". Nothing waits for this')


def answered(tree):
    """Whether a file says why, in a few words."""
    return any(isinstance(row, ast.Assign) and ANSWER in {getattr(target, 'id', None) for target in row.targets}
               and isinstance(row.value, ast.Constant) and len(str(row.value.value).split()) >= FEWEST_WORDS
               for row in tree.body)


def question(folder, n):
    """The lines to show with a rehearsal, none when there is nothing to ask."""
    from .audit import own_files
    try:
        trees = [ast.parse(path.read_bytes()) for path in own_files(folder, n) if path.suffix == '.py']
    except (CornerError, OSError, SyntaxError, ValueError):
        return []
    calls = {getattr(x.func, 'attr', getattr(x.func, 'id', None)) for tree in trees for x in ast.walk(tree) if isinstance(x, ast.Call)}
    return [] if 'scene' in calls or any(map(answered, trees)) else list(QUESTION)
