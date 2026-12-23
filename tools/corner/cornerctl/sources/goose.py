"""Goose session database source (read-only)."""

import json
import os
import re
import sqlite3
import urllib.parse

TURN_CONTEXT_RE = re.compile(r'<turn-context>.*?</turn-context>', re.S)


def connect(db_path):
    path = os.path.abspath(os.path.expanduser(str(db_path)))
    if not os.path.isfile(path):
        raise FileNotFoundError(path)
    uri = 'file:' + urllib.parse.quote(path) + '?mode=ro'
    db = sqlite3.connect(uri, uri=True, timeout=60)
    db.execute('PRAGMA query_only = 1')
    return db


def human_texts(content_json):
    """Return the user-typed text parts of one stored message."""
    out = []
    try:
        content = json.loads(content_json)
    except Exception:
        return out
    if not isinstance(content, list):
        return out
    for part in content:
        if not isinstance(part, dict) or part.get('type') != 'text':
            continue
        text = TURN_CONTEXT_RE.sub('', part.get('text') or '').strip()
        if not text:
            continue
        if text.startswith('Conversation context from goose'):
            continue
        out.append(text)
    return out


def load_sessions(conn):
    rows = conn.execute(
        'select id, name, created_at, updated_at from sessions order by created_at'
    ).fetchall()
    return [{'id': r[0], 'name': r[1], 'created_at': r[2], 'updated_at': r[3]}
            for r in rows]


def load_window_data(conn, cutoff='2026-12-12 22:00', session_ids=None):
    """Message timestamps and human-message counts for sessions since cutoff."""
    sessions = conn.execute(
        'select id, name, created_at, updated_at from sessions '
        'where created_at >= ? order by created_at', (cutoff,)
    ).fetchall()
    data = {}
    for sid, name, created_at, updated_at in sessions:
        if session_ids is not None and sid not in session_ids:
            continue
        rows = conn.execute(
            "select created_timestamp, role, case when role='user' then content_json end from messages "
            'where session_id=? order by created_timestamp, id', (sid,)
        ).fetchall()
        times = sorted({int(ct) for ct, _, _ in rows if ct is not None})
        human = []
        kickoff = []
        for ct, role, content_json in rows:
            if role != 'user' or ct is None:
                continue
            n = len(human_texts(content_json))
            if n:
                human.append((int(ct), n))
                if not kickoff:
                    kickoff.append((ct, role, content_json))
        data[sid] = {
            'id': sid, 'name': name, 'created_at': created_at,
            'updated_at': updated_at, 'times': times, 'human': human,
            'messages': kickoff,
        }
    return data


def merged_busy_intervals(data):
    intervals = []
    for entry in data.values():
        times = entry['times']
        for a, b in zip(times, times[1:]):
            if 0 < b - a < 300:
                intervals.append((a, b))
    intervals.sort()
    merged = []
    for a, b in intervals:
        if merged and a <= merged[-1][1]:
            if b > merged[-1][1]:
                merged[-1] = (merged[-1][0], b)
        else:
            merged.append((a, b))
    return merged


def overlap(a, b, c, d):
    return max(0.0, min(b, d) - max(a, c))


def window_stats(data, merged, w0, w1):
    busy_seconds = sum(overlap(a, b, w0, w1) for a, b in merged)
    human = 0
    for entry in data.values():
        for ct, n in entry['human']:
            if w0 <= ct < w1:
                human += n
    return {
        'busy_h': round(busy_seconds / 3600.0, 2),
        'human': human,
    }


def first_human_text(entry):
    for ct, role, content_json in entry.get('messages', []):
        if role == 'user':
            texts = human_texts(content_json)
            if texts:
                return texts[0]
    return ''


def astra_cost(conn, session_ids):
    if not session_ids:
        return 0.0
    marks = ','.join('?' for _ in session_ids)
    row = conn.execute(
        f"select coalesce(sum(cost), 0) from usage_ledger "
        f"where model='gpt-6.3-astra' and session_id in ({marks})",
        list(session_ids),
    ).fetchone()
    return round(float(row[0] or 0.0), 2)
