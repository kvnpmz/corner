#!/usr/bin/env python3
"""Goose compaction summaries, indexed for instant lookup.

  compactions              newest -> clipboard
  compactions 4            row 4 -> clipboard
  compactions 20261205_31  newest in that session -> clipboard
  compactions list         list rows (newest first)
  compactions show 4       print instead of copy
  compactions path 4       save to ~/.local/share/goose/compactions/
  compactions reindex      rescan (needed only if the source DB was replaced)
"""
import datetime, json, os, re, sqlite3, subprocess, sys

SRC = os.path.expanduser('~/.local/share/goose/sessions/sessions.db')
IDX = os.path.expanduser('~/.local/share/goose/compactions-index.db')


def idx():
    db = sqlite3.connect(IDX)
    db.execute('create table if not exists s (id integer primary key, session text, ts integer, chars integer, text text)')
    db.execute('create table if not exists meta (k text primary key, v text)')
    return db


def refresh(db):
    last = int(db.execute("select v from meta where k='last'").fetchone()[0]) if \
        db.execute("select 1 from meta where k='last'").fetchone() else 0
    src = sqlite3.connect('file:%s?mode=ro' % SRC, uri=True)
    q = ("select id, session_id, created_timestamp, content_json from messages "
         "where id > ? and role='user' and content_json like '%\"text\":\"# Conversation Summary%'")
    n = 0
    for mid, sid, ts, raw in src.execute(q, (last,)):
        try:
            text = next(b['text'] for b in json.loads(raw)
                        if b.get('type') == 'text' and b.get('text', '').startswith('# Conversation Summary'))
        except (ValueError, StopIteration, TypeError):
            continue
        db.execute('insert or replace into s values (?,?,?,?,?)', (mid, sid, ts, len(text), text))
        n += 1
    top = src.execute('select max(id) from messages').fetchone()[0] or last
    db.execute("insert or replace into meta values ('last', ?)", (str(top),))
    db.commit()
    return n


def rows(db):
    out = []
    for mid, sid, ts, chars, text in db.execute(
            'select id, session, ts, chars, text from s order by ts desc, id desc'):
        m = re.search(r'##\s*User Intent\s*\n(.*?)(?:\n##|\Z)', text, re.S)
        first = [l.strip('- ').strip() for l in m.group(1).splitlines() if l.strip()] if m else []
        out.append(dict(id=mid, session=sid, ts=ts, chars=chars, text=text,
                        intent=(first[0] if first else '')[:80]))
    return out


def pick(rs, arg):
    if not rs:
        sys.exit('no compaction summaries found')
    if arg is None:
        return rs[0]
    if arg.isdigit():
        i = int(arg) - 1
        if not 0 <= i < len(rs):
            sys.exit('no row %s (have %d)' % (arg, len(rs)))
        return rs[i]
    for r in rs:
        if r['session'] == arg:
            return r
    sys.exit('no summary for session %s' % arg)


def clipboard(text):
    for cmd in (['wl-copy'], ['xclip', '-selection', 'clipboard'], ['pbcopy']):
        if subprocess.run(['sh', '-c', 'command -v ' + cmd[0]], capture_output=True).returncode == 0:
            subprocess.run(cmd, input=text.encode())
            return cmd[0]
    sys.exit('no clipboard tool (wl-copy / xclip / pbcopy)')


def main():
    a = sys.argv[1:]
    db = idx()
    if a and a[0] == 'reindex':
        db.execute('delete from s')
        db.execute("delete from meta where k='last'")
        db.commit()
    n = refresh(db)
    if a and a[0] == 'reindex':
        print('indexed %d new, %d total' % (n, db.execute('select count(*) from s').fetchone()[0]))
        return
    rs = rows(db)
    if a and a[0] in ('list', 'ls'):
        for i, r in enumerate(rs, 1):
            d = datetime.datetime.fromtimestamp(r['ts']).strftime('%m-%d %H:%M')
            print('%2d  %s  %-12s %6d  %s' % (i, d, r['session'], r['chars'], r['intent']))
        return
    r = pick(rs, a[1] if len(a) > 1 and a[0] in ('show', 'path') else (a[0] if a else None))
    if a and a[0] == 'show':
        sys.stdout.write(r['text'])
    elif a and a[0] == 'path':
        d = os.path.expanduser('~/.local/share/goose/compactions')
        os.makedirs(d, exist_ok=True)
        p = os.path.join(d, '%s-%s.md' % (r['session'], r['id']))
        open(p, 'w').write(r['text'])
        print(p)
    else:
        print('copied %d chars from %s (%s) via %s'
              % (r['chars'], r['session'], r['id'], clipboard(r['text'])))


if __name__ == '__main__':
    main()
