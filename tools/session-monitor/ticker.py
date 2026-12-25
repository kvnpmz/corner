"""Posts ticks into a phone chat from inside the phone's Goose server.

Grouse draws the strip but passes none of its requests on, so a strip on the
phone can never post. The extension knows which chat started it and holds its
server's key, so it sends the tick itself, as a second client of that server.
Goose streams a turn only to the client that sent it: the phone shows a tick
when it reloads the chat.
"""
import json
import ssl
import threading
import time

POLL_SECONDS = 30
MATERIAL_GAP_SECONDS = 60
REPOST_AFTER_SECONDS = 120
CONNECT_SECONDS = 30
TURN_SECONDS = 600


class Busy(Exception):
    """The chat is mid-turn, so the tick was not sent."""


def server_address(argv):
    """Where the Goose server that started us listens, read from its command line."""
    if "serve" not in argv:
        return None

    def option(name, default=None):
        return argv[argv.index(name) + 1] if name in argv[:-1] else default

    host = option("--host", "127.0.0.1")
    if host in ("0.0.0.0", "::"):
        host = "127.0.0.1"
    return {"host": host, "port": int(option("--port", "3284")),
            "tls": "--tls" in argv, "cert": option("--tls-cert-path")}


def tls_context(cert):
    """Trust exactly the certificate the server was started with."""
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.check_hostname = False
    if cert:
        context.load_verify_locations(cafile=cert)
        context.verify_flags |= ssl.VERIFY_X509_PARTIAL_CHAIN
        context.verify_flags &= ~ssl.VERIFY_X509_STRICT
    else:
        context.verify_mode = ssl.CERT_NONE
    return context


def introduction(host):
    """ACP initialize params that match the client that opened the chat.

    host is what Goose told our own extension in MCP initialize: that client's
    name, version and panel abilities. A prompt from a client that differs in
    any of them makes Goose restart the chat's extensions, this ticker included.
    """
    capabilities = {}
    panels = (host.get("capabilities") or {}).get("extensions")
    if panels:
        capabilities["_meta"] = {"goose": {"mcpHostCapabilities": {"extensions": panels}}}
    return {"protocolVersion": 1, "clientInfo": host["clientInfo"],
            "clientCapabilities": capabilities}


class GooseClient:
    """One short conversation with the Goose server."""

    def __init__(self, address, secret):
        import websocket

        host = address["host"]
        shown = f"[{host}]" if ":" in host else host
        options = {}
        if address["tls"]:
            options["sslopt"] = {"context": tls_context(address.get("cert"))}
        scheme = "wss" if address["tls"] else "ws"
        self.socket = websocket.create_connection(
            f"{scheme}://{shown}:{address['port']}/acp", timeout=CONNECT_SECONDS,
            header=[f"X-Secret-Key: {secret}"], http_no_proxy=[host], suppress_origin=True,
            **options)
        self.last_id = 0

    def request(self, method, params, seconds):
        self.last_id += 1
        mine = self.last_id
        self.send({"id": mine, "method": method, "params": params})
        deadline = time.monotonic() + seconds
        while True:
            left = deadline - time.monotonic()
            if left <= 0:
                raise TimeoutError(method)
            self.socket.settimeout(left)
            raw = self.socket.recv()
            if not raw:
                raise ConnectionError(f"server closed during {method}")
            message = json.loads(raw)
            if "method" in message:
                if "id" in message:
                    self.send({"id": message["id"],
                               "error": {"code": -32601, "message": "not supported"}})
            elif message.get("id") == mine:
                if "error" in message:
                    raise RuntimeError(f"{method}: {json.dumps(message['error'])}")
                return message.get("result")

    def send(self, message):
        self.socket.send(json.dumps(dict(message, jsonrpc="2.0")))

    def close(self):
        self.socket.close()


def post(address, secret, chat, text, host):
    """Send one tick into a chat and wait for the reply to finish.

    The server that runs us already holds the chat, so it is not loaded again.
    """
    client = GooseClient(address, secret)
    try:
        client.request("initialize", introduction(host), CONNECT_SECONDS)
        try:
            return client.request("session/prompt", {
                "sessionId": chat, "prompt": [{"type": "text", "text": text}]}, TURN_SECONDS)
        except RuntimeError as err:
            if "active run" in str(err):
                raise Busy(str(err)) from err
            raise
    finally:
        client.close()


class Schedule:
    """When a tick is due, by the same rules as the strip in board.html."""

    def __init__(self):
        self.last_post = 0.0
        self.awaiting = False
        self.first = True

    def reason(self, data, now):
        settings = data.get("settings") or {}
        routine = max(1, int(settings.get("routine_minutes") or 5)) * 60
        first, self.first = self.first, False
        if not data.get("pending_digest") or now - self.last_post > REPOST_AFTER_SECONDS:
            self.awaiting = False
        if not (data.get("changed") or data.get("material")):
            return ""
        if settings.get("paused") or not data.get("pending_digest") or self.awaiting:
            return ""
        reported = data.get("last_digest_ts")
        if first and (not reported or data["now"] - reported >= routine):
            return "catch-up"
        if data.get("material") and now - self.last_post >= MATERIAL_GAP_SECONDS:
            return "material"
        if now - self.last_post >= routine:
            return "routine"
        return ""

    def sent(self, now):
        self.awaiting = True
        self.last_post = now


def tick_text(data, reason, now):
    rows = data.get("sessions") or []
    changed = sum(1 for row in rows if row.get("changed"))
    names = "; ".join(entry["name"] for entry in data.get("waiting") or [])
    return (f"monitor tick {time.strftime('%H:%M', time.localtime(now))}"
            f"{' (catch-up)' if reason == 'catch-up' else ''}: {changed} changed, "
            + (f"waiting on you: {names}" if names else "nothing waiting on you"))


class Ticker(threading.Thread):
    """Check for news on a timer and post a tick when one is due.

    live() says whether this is still the chat to tick, poll() returns
    collect.poll() data or None to sit this round out, send(text) posts.
    """

    def __init__(self, live, poll, send, log, every=POLL_SECONDS, chat=""):
        super().__init__(name="session-monitor-ticker", daemon=True)
        self.live, self.poll, self.send, self.log = live, poll, send, log
        self.chat = chat
        self.every = every
        self.stopped = threading.Event()

    def run(self):
        schedule = Schedule()
        while not self.stopped.wait(self.every):
            try:
                if not self.live():
                    break
                data = self.poll()
                reason = schedule.reason(data, time.time()) if data else ""
                if not reason:
                    continue
                text = tick_text(data, reason, time.time())
                try:
                    self.send(text)
                except Busy:
                    continue
                except Exception as err:
                    self.log("TICK failed", repr(err))
                else:
                    self.log("TICK sent", self.chat, text)
                schedule.sent(time.time())
            except (Exception, SystemExit) as err:
                self.log("TICK check failed", repr(err))
        self.log("TICKER stopped", self.chat)
