"""Small, foreground-only bridge to the owner's Firefox on Argen/Wayland."""
import json
import re
import secrets
import shutil
import subprocess
import time
from contextlib import contextmanager
from urllib.parse import unquote, urlsplit


class Unavailable(RuntimeError):
    pass


class SignIn(Unavailable):
    pass


def run(*args):
    return subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                          check=True, text=True, timeout=20).stdout


def windows():
    return {w["id"]: w for w in json.loads(run("argenctl", "window", "list", "--json"))}


def current():
    return next((i for i, w in windows().items() if w["focused"]), None)


def check_focus(wid, dev_host=None):
    w = windows().get(wid)
    if not w or w["app_id"] != "firefox" or not w["focused"]:
        raise Unavailable("Firefox lost focus. Keep the new Firefox window in front and retry.")
    if dev_host:
        url = "https://" + dev_host + "/"
        if not w["title"].startswith("Developer Tools") or " — " + url not in w["title"]:
            raise Unavailable("Expected the separate Firefox console on " + dev_host)
    return w["title"]


def focus(wid, dev_host=None):
    if current() != wid:
        run("argenctl", "window", "focus", wid)
        time.sleep(.32)
    return check_focus(wid, dev_host)


def wait_for(fn, timeout=16, interval=.45, message="Dashboard did not load"):
    deadline = time.monotonic() + timeout
    while True:
        result = fn()
        if result:
            return result
        if time.monotonic() >= deadline:
            raise Unavailable(message)
        time.sleep(interval)


def new_window(before, dev):
    def find():
        matches = [i for i, w in windows().items() if i not in before and w["app_id"] == "firefox"
                   and w["title"].startswith("Developer Tools") == dev]
        return matches[0] if len(matches) == 1 else None
    return wait_for(find, message="Expected a single new Firefox window")


class Page:
    def __init__(self, main, dev, host):
        self.main, self.dev, self.host = main, dev, host

    def read(self, expression):
        if current() not in (self.main, self.dev):
            raise Unavailable("Firefox lost focus. Retry when the desktop is free.")
        title = focus(self.dev, self.host)
        if re.search(r"login/|/challenge/|captcha|sign in - google|/checkpoint/|log in to", title, re.I):
            raise SignIn("Complete verification in Firefox and retry.")
        mark = "reel" + secrets.token_hex(8) + ":"
        script = """copy('%s'+encodeURIComponent(JSON.stringify((()=>{
        if(location.origin!==%s)return {error:'origin'};
        if(document.querySelector('input[type=password],iframe[src*="captcha"]')
        ||/verify (you are|your identity)|complete the puzzle|security check required/i.test(document.body.innerText.slice(0,500)))
        return {error:'signin'};
        try{return {data:(%s)}}catch(e){return {error:e.name}}
        })())))""" % (mark, json.dumps("https://" + self.host), expression)
        # Never paste the user's clipboard or take commands from page content.
        check_focus(self.dev, self.host)
        line = " ".join(line.strip() for line in script.splitlines())
        subprocess.run(["wl-copy", "--sensitive", "-t", "text/plain"], input=line, text=True, check=True, timeout=4)
        check_focus(self.dev, self.host)
        run("wtype", "-M", "ctrl", "-k", "l", "-s", "120", "-k", "a", "-k", "v", "-m", "ctrl", "-s", "220")
        check_focus(self.dev, self.host)
        if run("wl-paste", "-n", "-t", "text/plain") != line:
            raise Unavailable("Clipboard changed during collection. Retry when the desktop is free.")
        run("wtype", "-k", "Return")
        def receive():
            try:
                text = run("wl-paste", "-n", "-t", "text/plain")
            except subprocess.CalledProcessError:
                return None
            if text.startswith(mark):
                return json.loads(unquote(text[len(mark):]))
        time.sleep(.28)
        result = wait_for(receive, timeout=6, message="No Firefox console response. Check the dashboard and console.")
        if run("wl-paste", "-n", "-t", "text/plain").startswith(mark):
            run("wl-copy", "--clear")
        if result.get("error") == "signin":
            raise SignIn("Sign-in or verification required in Firefox.")
        if "data" not in result:
            raise Unavailable("Could not read dashboard (" + result.get("error", "missing value") + ")")
        return result["data"]

    def go(self, path):
        if not path.startswith("/") or urlsplit(path).netloc or "\\" in path:
            raise ValueError("Expected dashboard path")
        self.read("(setTimeout(()=>location.assign(" + json.dumps(path) + "),300),true)")
        time.sleep(2.3)
        focus(self.main)
        time.sleep(.9)

    def wait(self, expression, timeout=24, message="Expected dashboard data missing"):
        def once():
            value = self.read(expression)
            if not value:
                focus(self.main)
            return value
        return wait_for(once, timeout, 1, message)


@contextmanager
def browser(url):
    host = urlsplit(url).hostname
    if host not in ("www.tiktok.com", "www.instagram.com", "studio.youtube.com"):
        raise ValueError("Unknown dashboard")
    for cmd in ("firefox", "argenctl", "wtype", "wl-paste", "wl-copy", "wlrctl"):
        if not shutil.which(cmd):
            raise Unavailable("Missing " + cmd)
    before = windows()
    original = current()
    subprocess.Popen(["firefox", "-P", "kevin", "--new-window", url],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    main = new_window(before, False)
    time.sleep(3)
    title = focus(main)
    if re.search("sign in|log in|captcha|challenge|verify", title, re.I):
        raise SignIn("Sign in or complete verification in the new Firefox window.")
    before_dev = windows()
    check_focus(main)
    run("wtype", "-M", "ctrl", "-M", "shift", "-k", "k", "-m", "shift", "-m", "ctrl")
    dev = new_window(before_dev, True)
    time.sleep(.9)
    page = Page(main, dev, host)
    yield page
    # Only close the tab created for this successful pull. Leave failures visible.
    if (current() in (main, dev) and main in windows()
            and " — https://" + host + "/" in windows().get(dev,{}).get("title","")):
        focus(main)
        check_focus(main)
        run("wtype", "-M", "ctrl", "-k", "w", "-m", "ctrl")
        time.sleep(.4)
        if original in windows():
            run("argenctl", "window", "focus", original)
