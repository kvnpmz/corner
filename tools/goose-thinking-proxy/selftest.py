#!/usr/bin/env python3
"""Prove the proxy translates correctly, without going through Goose.

Sends thinking_effort exactly the way the Goose UI does and reports the
reasoning tokens the provider actually produced. 'off' must yield 0.
"""
import json
import os
import sys
import urllib.error
import urllib.request

CC_FILE = os.path.expanduser("~/.commandcode-key")
OC_FILE = os.path.expanduser("~/.opencode-key")
CC_URL = "http://127.0.0.1:8890/cc/provider/v1/chat/completions"
OC_URL = "http://127.0.0.1:8890/oc/zen/go/v1/chat/completions"
PROMPT = "Explain in about 60 words what a race condition is."


def read_key(path):
    with open(os.path.expanduser(path)) as f:
        return f.read().strip()


def probe(url, model, key, effort, via_opencode):
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": PROMPT}],
        "max_tokens": 1500,
        "stream": False,
    }
    if effort is not None:
        payload["thinking_effort"] = effort
    headers = {
        "Authorization": "Bearer " + key,
        "Content-Type": "application/json",
        "User-Agent": "goose/1.62.0",
    }
    if via_opencode:
        headers["x-opencode-session"] = "selftest"
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            body = json.loads(resp.read())
    except urllib.error.HTTPError as exc:
        return "ERR %s %s" % (exc.code, exc.read().decode()[:100])
    except Exception as exc:
        return "ERR %s" % exc
    usage = body.get("usage") or {}
    rt = (usage.get("completion_tokens_details") or {}).get("reasoning_tokens")
    return rt


def main():
    try:
        cc_key = read_key(CC_FILE)
        oc_key = read_key(OC_FILE)
    except OSError as exc:
        sys.exit("cannot read API keys: %s" % exc)

    failures = 0
    for label, url, model, key, oc in (
        ("CommandCode", CC_URL, "deepseek/deepseek-v4.1-flash", cc_key, False),
        ("OpenCode Go", OC_URL, "deepseek-v4.1-flash", oc_key, True),
    ):
        print("== %s" % label)
        rt = probe(url, model, key, "off", oc)
        ok = rt == 0
        failures += 0 if ok else 1
        print("   off      reasoning_tokens=%-6s %s" % (rt, "PASS" if ok else "FAIL"))

        rt = probe(url, model, key, "max", oc)
        ok = isinstance(rt, int) and rt > 0
        failures += 0 if ok else 1
        print("   max      reasoning_tokens=%-6s %s" % (rt, "PASS" if ok else "FAIL"))

    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
