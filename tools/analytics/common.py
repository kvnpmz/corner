import csv
import io
import json
import os
import shutil
import time
import zipfile
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from firefox import Unavailable, wait_for

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1] / 'realkevbase_analytics'
TZ = ZoneInfo('America/Chicago')
HANDLE = 'realkevbase'
PLATFORMS = ('youtube', 'instagram', 'tiktok')


def now():
    return datetime.now(TZ).replace(microsecond=0)


def times(epoch):
    stamp = datetime.fromtimestamp(int(epoch), TZ)
    return dict(date=stamp.date().isoformat(), published_chicago=stamp.isoformat(),
                published_utc=stamp.astimezone(timezone.utc).isoformat().replace('+00:00', 'Z'))


def load(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_suffix(path.suffix + '.tmp')
    part.write_text(text, encoding='utf-8', newline='')
    os.replace(part, path)


def table(path, rows, fields=None):
    out = io.StringIO(newline='')
    writer = csv.DictWriter(out, fieldnames=fields or list(rows[0]), extrasaction='ignore')
    writer.writeheader()
    writer.writerows(rows)
    write(path, out.getvalue())


def inventory(folder, rows, caption='caption'):
    table(folder / 'posts_90d.csv', rows, ['url','date',caption,'format','views'])


def native(path, member='Table data.csv'):
    with zipfile.ZipFile(path) as z:
        if sum(f.file_size for f in z.infolist()) > 100_000_000 or z.testzip():
            raise Unavailable('Invalid download ' + path.name)
        return list(csv.DictReader(io.StringIO(z.read(member).decode('utf-8-sig'))))


def download(path, member, click):
    downloads = Path.home() / 'Downloads'
    def files():
        return {f for f in downloads.glob('*.zip') if HANDLE in f.name.lower()
                and f.is_file() and not f.is_symlink()}
    before = files()
    if not click():
        raise Unavailable('Export control unavailable for ' + path.name)
    def ready():
        for f in files() - before:
            try:
                if (not Path(str(f)+'.part').exists() and zipfile.is_zipfile(f) and native(f, member)):
                    return f
            except (KeyError, zipfile.BadZipFile, FileNotFoundError):
                pass
    f = wait_for(ready, 40, message='Missing native download ' + path.name)
    if path.exists():
        raise Unavailable('Refusing to replace a captured ZIP')
    path.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(f, path)
    path.chmod(0o600)
    return native(path, member)


def script(page, name, arg):
    return page.read((HERE / (name+'.js')).read_text() + '(' + json.dumps(arg) + ')')


def grid(page, timeout=310):
    from firefox import focus
    focus(page.main)
    time.sleep(4)
    def probe():
        done, error, count = page.read('[window.__reelRead?.done,window.__reelRead?.error,Object.keys(window.__reelRead?.rows||{}).length]')
        if error=='signin':
            from firefox import SignIn
            raise SignIn('Verification needed in Firefox')
        if error:
            raise Unavailable('Dashboard interrupted the grid (' + error + ')')
        if done and not count:
            raise Unavailable('No readable posts in the dashboard grid')
        if not done:
            focus(page.main)
        return count if done else None
    count = wait_for(probe, timeout, 7, 'Grid did not finish loading')
    result = []
    for n in range(0, count, 180):
        result.extend(page.read(f'Object.values(window.__reelRead.rows).slice({n},{n+180})'))
    if len(result) != count:
        raise Unavailable('Grid changed during the read')
    return result
