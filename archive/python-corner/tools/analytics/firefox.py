"""Headless Firefox bridge to the owner's signed-in profile."""
import base64
import configparser
import json
import os
import re
import shutil
import socket
import sqlite3
import struct
import subprocess
import tempfile
import time
import urllib.error
import urllib.request
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import urlsplit


class Unavailable(RuntimeError):
    pass


class SignIn(Unavailable):
    pass


class _DriverError(RuntimeError):
    pass


SIGNIN_PATTERN = r"login/|/challenge/|captcha|sign in - google|/checkpoint/|log in to"
SIGNIN = re.compile(SIGNIN_PATTERN, re.I)
SIGNIN_DOM = r"verify (you are|your identity)|complete the puzzle|security check required"
PRELOAD = "() => { Object.defineProperty(Navigator.prototype, 'webdriver', {get: () => false, configurable: true}); }"
_DOWNLOADS = None


def run(*args):
    return subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                          check=True, text=True, timeout=20).stdout


def focus(wid, dev_host=None):
    return None


def check_focus(wid, dev_host=None):
    return True


def wait_for(fn, timeout=16, interval=.45, message="Dashboard did not load"):
    deadline = time.monotonic() + timeout
    while True:
        result = fn()
        if result:
            return result
        if time.monotonic() >= deadline:
            raise Unavailable(message)
        time.sleep(interval)


def downloads():
    if _DOWNLOADS is None:
        raise Unavailable("No active browser download directory")
    return _DOWNLOADS


def _executable(name, extra=()):
    found = shutil.which(name)
    if found:
        return found
    for item in (Path.home() / '.local' / 'bin' / name, *(Path(p) for p in extra)):
        if item.is_file() and os.access(item, os.X_OK):
            return str(item)
    return None


def _geckodriver():
    found = _executable('geckodriver', ('/usr/bin/geckodriver', '/usr/local/bin/geckodriver'))
    if not found:
        raise Unavailable("Missing geckodriver")
    return found


def _firefox():
    found = _executable('firefox', ('/usr/sbin/firefox', '/usr/lib/firefox/firefox'))
    if not found:
        raise Unavailable("Missing firefox")
    return found


def _profile(name='kevin'):
    override = os.environ.get('REEL_ANALYTICS_PROFILE')
    if override:
        path = Path(override).expanduser()
        if path.is_dir():
            return path
        raise Unavailable("Firefox profile not found: " + str(path))
    base = Path.home() / '.mozilla' / 'firefox'
    config = base / 'profiles.ini'
    if not config.is_file():
        raise Unavailable("Firefox profile directory not found")
    parser = configparser.RawConfigParser()
    parser.read(config)
    for section in parser.sections():
        if parser.get(section, 'Name', fallback=None) != name:
            continue
        raw = parser.get(section, 'Path', fallback=None)
        if not raw:
            continue
        path = Path(raw)
        if parser.get(section, 'IsRelative', fallback='1') == '1':
            path = base / path
        if path.is_dir():
            return path
    raise Unavailable("Firefox profile " + name + " not found")


def _cookie_snapshot(source, dest):
    for attempt in range(4):
        for suffix in ('', '-wal', '-shm'):
            item = source / ('cookies.sqlite' + suffix)
            if item.exists():
                shutil.copy2(item, dest / ('cookies.sqlite' + suffix))
        try:
            conn = sqlite3.connect(str(dest / 'cookies.sqlite'))
            try:
                conn.execute('select count(*) from moz_cookies').fetchone()
            finally:
                conn.close()
            return
        except sqlite3.Error:
            for suffix in ('', '-wal', '-shm'):
                (dest / ('cookies.sqlite' + suffix)).unlink(missing_ok=True)
            if attempt == 3:
                raise Unavailable("Could not snapshot Firefox login data")
            time.sleep(.2)


def _clone_profile(source, dest):
    _cookie_snapshot(source, dest)
    for name in ('storage.sqlite', 'permissions.sqlite', 'content-prefs.sqlite'):
        item = source / name
        if item.exists():
            shutil.copy2(item, dest / name)
    origins = ('https+++studio.youtube.com', 'https+++www.instagram.com',
               'https+++www.tiktok.com', 'https+++www.youtube.com')
    for origin in origins:
        item = source / 'storage' / 'default' / origin
        if item.is_dir():
            target = dest / 'storage' / 'default' / origin
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(item, target, ignore=shutil.ignore_patterns('cache'))


def _free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(('127.0.0.1', 0))
        return sock.getsockname()[1]


class _Bidi:
    def __init__(self, url, timeout=30):
        self.sock = None
        self.ready = False
        address = urlsplit(url)
        if address.scheme != 'ws' or address.hostname not in ('127.0.0.1', 'localhost'):
            raise _DriverError('bidi', 'unexpected address')
        self.buffer = b''
        self.next_id = 0
        key = base64.b64encode(os.urandom(16)).decode()
        path = address.path + ('?' + address.query if address.query else '')
        request = (
            'GET ' + path + ' HTTP/1.1\r\n'
            'Host: ' + address.hostname + ':' + str(address.port or 80) + '\r\n'
            'Upgrade: websocket\r\nConnection: Upgrade\r\n'
            'Sec-WebSocket-Key: ' + key + '\r\nSec-WebSocket-Version: 13\r\n\r\n'
        )
        try:
            self.sock = socket.create_connection((address.hostname, address.port or 80), timeout=timeout)
            self.sock.settimeout(timeout)
            self.sock.sendall(request.encode())
            head = b''
            while b'\r\n\r\n' not in head:
                chunk = self.sock.recv(4096)
                if not chunk or len(head) > 65536:
                    raise _DriverError('bidi', 'closed during handshake')
                head += chunk
            status, _, rest = head.partition(b'\r\n\r\n')
            if not status.startswith(b'HTTP/1.1 101'):
                raise _DriverError('bidi', 'rejected control connection')
            self.buffer = rest
            self.ready = True
        except (OSError, _DriverError) as exc:
            self.close()
            if isinstance(exc, _DriverError):
                raise
            raise _DriverError('bidi', str(exc))

    def _read(self, size):
        while len(self.buffer) < size:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise _DriverError('bidi', 'control connection closed')
            self.buffer += chunk
        data, self.buffer = self.buffer[:size], self.buffer[size:]
        return data

    def _send(self, payload, opcode=1):
        mask = os.urandom(4)
        size = len(payload)
        header = bytearray([0x80 | opcode])
        if size < 126:
            header.append(0x80 | size)
        elif size < 65536:
            header.append(0x80 | 126)
            header.extend(struct.pack('!H', size))
        else:
            header.append(0x80 | 127)
            header.extend(struct.pack('!Q', size))
        header.extend(mask)
        masked = bytes(value ^ mask[index % 4] for index, value in enumerate(payload))
        try:
            self.sock.sendall(bytes(header) + masked)
        except OSError as exc:
            raise _DriverError('bidi', str(exc))

    def _frame(self):
        first, second = self._read(2)
        size = second & 127
        if size == 126:
            size = struct.unpack('!H', self._read(2))[0]
        elif size == 127:
            size = struct.unpack('!Q', self._read(8))[0]
        if size > 16000000:
            raise _DriverError('bidi', 'oversized control frame')
        mask = self._read(4) if second & 128 else None
        data = self._read(size)
        if mask:
            data = bytes(value ^ mask[index % 4] for index, value in enumerate(data))
        return bool(first & 128), first & 15, data

    def _receive(self):
        parts = []
        while True:
            try:
                final, opcode, data = self._frame()
            except (OSError, TimeoutError) as exc:
                raise _DriverError('bidi', str(exc))
            if opcode == 9:
                self._send(data, 10)
                continue
            if opcode == 10:
                continue
            if opcode == 8:
                raise _DriverError('bidi', 'control connection closed')
            if opcode in (1, 2):
                parts = [data]
            elif opcode == 0:
                parts.append(data)
            else:
                continue
            if final:
                return b''.join(parts).decode()

    def call(self, method, params=None):
        self.next_id += 1
        ident = self.next_id
        payload = json.dumps({'id': ident, 'method': method, 'params': params or {}}).encode()
        self._send(payload)
        try:
            while True:
                message = json.loads(self._receive())
                if message.get('id') != ident:
                    continue
                if 'error' in message or message.get('type') == 'error':
                    detail = str(message.get('message', '')).splitlines()[0][:160] if message.get('message') else ''
                    raise _DriverError('bidi', detail or 'command failed')
                return message.get('result', {})
        except (ValueError, UnicodeDecodeError) as exc:
            raise _DriverError('bidi', str(exc))

    def close(self):
        if self.sock is None:
            return
        if self.ready:
            try:
                self._send(b'', 8)
            except _DriverError:
                pass
        try:
            self.sock.close()
        except OSError:
            pass
        self.sock = None


class _Driver:
    def __init__(self, port):
        self.base = f"http://127.0.0.1:{port}"

    def call(self, path, payload=None, method=None, timeout=60):
        data = json.dumps(payload).encode() if payload is not None else None
        request = urllib.request.Request(
            self.base + path, data=data, method=method or ('POST' if data is not None else 'GET'),
            headers={'Content-Type': 'application/json'})
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                raw = response.read()
        except urllib.error.HTTPError as exc:
            raw = exc.read()
            try:
                parsed = json.loads(raw.decode())
                value = parsed.get('value') if isinstance(parsed, dict) else None
            except (ValueError, UnicodeDecodeError):
                value = None
            if isinstance(value, dict) and value.get('error'):
                raise _DriverError(str(value.get('error')), str(value.get('message', ''))[:300])
            raise _DriverError('http ' + str(exc.code), raw[:200].decode(errors='replace'))
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            raise _DriverError('connection', str(exc))
        try:
            return json.loads(raw.decode())
        except (ValueError, UnicodeDecodeError) as exc:
            raise _DriverError('response', str(exc))


class Page:
    def __init__(self, driver, session, host, folder):
        self.driver = driver
        self.session = session
        self.host = host
        self.folder = Path(folder)
        self.main = 'headless'

    def _looks_signed_out(self, href, title):
        address = urlsplit(href or '')
        if (address.hostname or '').endswith('accounts.google.com'):
            return True
        return bool(SIGNIN.search((href or '') + ' ' + (title or '')))

    def _location(self):
        try:
            href = self.driver.call(f'/session/{self.session}/url')['value']
            title = self.driver.call(f'/session/{self.session}/title')['value']
            return href, title
        except (_DriverError, KeyError, TypeError):
            return None, None

    def read(self, expression):
        script = """return (()=>{
        if(location.origin!==%s)return {error:'origin'};
        if(new RegExp(%s,'i').test(location.href+' '+document.title))return {error:'signin'};
        const b=document.body?document.body.innerText.slice(0,500):'';
        if(document.querySelector('input[type=password],iframe[src*="captcha"]')
        || new RegExp(%s,'i').test(b))
        return {error:'signin'};
        try{return {data:(%s)}}catch(e){return {error:e.name||'error'}}
        })()""" % (json.dumps('https://' + self.host), json.dumps(SIGNIN_PATTERN),
                   json.dumps(SIGNIN_DOM), expression)
        try:
            result = self.driver.call(
                f'/session/{self.session}/execute/sync',
                {'script': script, 'args': []}, timeout=120)['value']
        except (_DriverError, KeyError, TypeError) as exc:
            name = exc.args[0] if getattr(exc, 'args', None) else 'error'
            raise Unavailable("Could not read dashboard (" + str(name) + ")")
        if not isinstance(result, dict):
            raise Unavailable("Could not read dashboard (invalid response)")
        error = result.get('error')
        if error == 'signin':
            raise SignIn("Sign-in or verification required in Firefox.")
        if error == 'origin':
            href, title = self._location()
            if self._looks_signed_out(href, title):
                raise SignIn("Sign-in or verification required in Firefox.")
            raise Unavailable("Could not read dashboard (origin)")
        if error:
            raise Unavailable("Could not read dashboard (" + str(error) + ")")
        if 'data' not in result:
            raise Unavailable("Could not read dashboard (missing value)")
        return result['data']

    def go(self, path):
        if not path.startswith("/") or urlsplit(path).netloc or "\\" in path:
            raise ValueError("Expected dashboard path")
        try:
            self.driver.call(f'/session/{self.session}/url',
                             {'url': 'https://' + self.host + path}, timeout=120)
        except _DriverError as exc:
            raise Unavailable("Dashboard did not load (" + str(exc.args[0]) + ")")
        time.sleep(2.3)
        self.read('true')
        time.sleep(.7)

    def wait(self, expression, timeout=24, message="Expected dashboard data missing"):
        def once():
            value = self.read(expression)
            if not value:
                focus(self.main)
            return value
        return wait_for(once, timeout, 1, message)

    def pointer_click(self, x, y):
        actions = [dict(type='pointer', id='reel-mouse',
                        parameters=dict(pointerType='mouse'),
                        actions=[dict(type='pointerMove', duration=120, origin='viewport',
                                      x=float(x), y=float(y)),
                                 dict(type='pointerDown', button=0),
                                 dict(type='pointerUp', button=0)])]
        try:
            self.driver.call(f'/session/{self.session}/actions', {'actions': actions}, timeout=30)
        except _DriverError as exc:
            raise Unavailable("Click failed (" + str(exc.args[0]) + ")")
        finally:
            try:
                self.driver.call(f'/session/{self.session}/actions', method='DELETE', timeout=10)
            except _DriverError:
                pass


def _wait_driver(driver, process, timeout=20):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise Unavailable("geckodriver exited early")
        try:
            driver.call('/status', timeout=2)
            return
        except _DriverError:
            time.sleep(.15)
    raise Unavailable("geckodriver did not start")


@contextmanager
def browser(url):
    global _DOWNLOADS
    host = urlsplit(url).hostname
    if host not in ("www.tiktok.com", "www.instagram.com", "studio.youtube.com"):
        raise ValueError("Unknown dashboard")
    gecko, firefox = _geckodriver(), _firefox()
    source = _profile()
    work = Path(tempfile.mkdtemp(prefix='reel-analytics-'))
    os.chmod(work, 0o700)
    profile, folder = work / 'profile', work / 'downloads'
    profile.mkdir(mode=0o700)
    folder.mkdir(mode=0o700)
    log = open(work / 'geckodriver.log', 'w')
    process = driver = session = bidi = None
    try:
        _clone_profile(source, profile)
        port = _free_port()
        process = subprocess.Popen([gecko, '--host', '127.0.0.1', '--port', str(port)],
                                   stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT)
        driver = _Driver(port)
        _wait_driver(driver, process)
        prefs = {
            'browser.download.folderList': 2,
            'browser.download.dir': str(folder),
            'browser.download.useDownloadDir': True,
            'browser.download.always_ask_before_handling_new_types': False,
            'browser.download.manager.showWhenStarting': False,
            'browser.download.alwaysOpenPanel': False,
            'browser.download.start_downloads_in_tmp_dir': False,
            'browser.helperApps.neverAsk.saveToDisk':
                'application/zip,application/x-zip-compressed,text/csv,application/octet-stream',
            'browser.startup.page': 0,
            'browser.startup.homepage': 'about:blank',
            'browser.sessionstore.resume_from_crash': False,
            'intl.accept_languages': 'en-US,en',
            'dom.ipc.processCount': 2,
            'datareporting.policy.dataSubmissionEnabled': False,
            'toolkit.telemetry.enabled': False,
        }
        payload = {'capabilities': {'alwaysMatch': {
            'browserName': 'firefox',
            'pageLoadStrategy': 'eager',
            'webSocketUrl': True,
            'moz:firefoxOptions': {
                'binary': firefox,
                'args': ['-headless', '-profile', str(profile)],
                'prefs': prefs,
            },
        }}}
        try:
            response = driver.call('/session', payload, timeout=120)
            session = response['value']['sessionId']
        except (_DriverError, KeyError, TypeError) as exc:
            reason = exc.args[0] if getattr(exc, 'args', None) else 'error'
            raise Unavailable("Could not start Firefox (" + str(reason) + ")")
        try:
            driver.call(f'/session/{session}/window/rect', {'width': 1440, 'height': 900}, timeout=10)
        except _DriverError:
            pass
        try:
            bidi = _Bidi(response['value']['capabilities']['webSocketUrl'])
            bidi.call('script.addPreloadScript', {'functionDeclaration': PRELOAD})
        except (_DriverError, KeyError, TypeError) as exc:
            detail = exc.args[1] if getattr(exc, 'args', None) and len(exc.args) > 1 else 'error'
            raise Unavailable("Could not prepare background browser (" + str(detail) + ")")
        page = Page(driver, session, host, folder)
        _DOWNLOADS = folder
        try:
            driver.call(f'/session/{session}/url', {'url': url}, timeout=120)
        except _DriverError as exc:
            raise Unavailable("Dashboard did not load (" + str(exc.args[0]) + ")")
        time.sleep(2.5)
        page.read('true')
        yield page
    finally:
        _DOWNLOADS = None
        if bidi is not None:
            bidi.close()
        if driver is not None and session:
            try:
                driver.call(f'/session/{session}', method='DELETE', timeout=20)
            except _DriverError:
                pass
        if process is not None:
            try:
                process.terminate()
                process.wait(timeout=5)
            except (OSError, subprocess.TimeoutExpired):
                try:
                    process.kill()
                except OSError:
                    pass
        log.close()
        shutil.rmtree(work, ignore_errors=True)
