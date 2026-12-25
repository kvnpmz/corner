"""The phone ticker: when a tick is due and how it reaches the Goose server.

The server here is a small stand-in that speaks just enough WebSocket and ACP.

  python3 -m unittest test_ticker
"""
import base64
import hashlib
import json
import socket
import threading
import time
import unittest

import ticker

PHONE_ARGV = ["goose", "serve", "--platform", "desktop", "--host", "172.17.0.2", "--port",
              "3284", "--tls", "--tls-cert-path", "/certs/server.pem"]
PANELS = {"io.modelcontextprotocol/ui": {"mimeTypes": ["text/html;profile=mcp-app"]}}
PHONE_HOST = {"protocolVersion": "2025-11-25", "clientInfo": {"name": "grouse", "version": "0.4"},
              "capabilities": {"extensions": PANELS, "elicitation": {"form": {}}}}


def news(**over):
    data = {"now": 1000000.0, "changed": True, "material": False, "pending_digest": True,
            "last_digest_ts": 1000000.0 - 10, "settings": {"routine_minutes": 5},
            "sessions": [{"name": "Builder", "changed": True}], "waiting": []}
    data.update(over)
    return data


class FakeGoose:
    def __init__(self, prompt_error=None):
        self.prompt_error = prompt_error
        self.requests = []
        self.head = ""
        self.listener = socket.socket()
        self.listener.bind(("127.0.0.1", 0))
        self.listener.listen()
        self.address = {"host": "127.0.0.1", "port": self.listener.getsockname()[1],
                        "tls": False, "cert": None}
        self.thread = threading.Thread(target=self.serve, daemon=True)
        self.thread.start()

    def serve(self):
        conn, _ = self.listener.accept()
        with conn, conn.makefile("rb") as stream:
            while not self.head.endswith("\r\n\r\n"):
                self.head += stream.readline().decode()
            key = next(line.split(":", 1)[1].strip() for line in self.head.splitlines()
                       if line.lower().startswith("sec-websocket-key"))
            accept = base64.b64encode(hashlib.sha1(
                (key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()).digest()).decode()
            conn.sendall(("HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\n"
                          "Connection: Upgrade\r\nSec-WebSocket-Accept: "
                          f"{accept}\r\n\r\n").encode())
            while True:
                first = stream.read(2)
                if len(first) < 2 or first[0] & 0x0F == 8:
                    return
                size = first[1] & 0x7F
                if size == 126:
                    size = int.from_bytes(stream.read(2), "big")
                mask = stream.read(4)
                body = bytes(b ^ mask[i % 4] for i, b in enumerate(stream.read(size)))
                self.answer(conn, json.loads(body))

    def answer(self, conn, message):
        self.requests.append(message)
        method = message.get("method")
        if not method:
            return
        if method == "session/prompt":
            self.say(conn, {"method": "session/update", "params": {}})
            self.say(conn, {"id": "ask", "method": "session/request_permission", "params": {}})
            if self.prompt_error:
                self.say(conn, {"id": message["id"], "error": {"message": self.prompt_error}})
                return
        self.say(conn, {"id": message["id"], "result": {"stopReason": "end_turn"}})

    def say(self, conn, message):
        body = json.dumps(dict(message, jsonrpc="2.0")).encode()
        size = (bytes([len(body)]) if len(body) < 126
                else bytes([126]) + len(body).to_bytes(2, "big"))
        conn.sendall(b"\x81" + size + body)

    def finish(self):
        self.thread.join(5)
        self.listener.close()


class TickerTests(unittest.TestCase):
    def test_address_comes_from_the_server_command_line(self):
        self.assertEqual(ticker.server_address(PHONE_ARGV), {
            "host": "172.17.0.2", "port": 3284, "tls": True, "cert": "/certs/server.pem"})
        self.assertEqual(ticker.server_address(["goose", "serve", "--host", "0.0.0.0"]), {
            "host": "127.0.0.1", "port": 3284, "tls": False, "cert": None})
        self.assertIsNone(ticker.server_address(["goose", "session"]))

    def test_nothing_new_or_paused_posts_nothing(self):
        for data in (news(changed=False), news(pending_digest=False),
                     news(settings={"paused": True})):
            self.assertEqual(ticker.Schedule().reason(data, 1000000.0), "")

    def test_first_look_catches_up_an_old_record(self):
        schedule = ticker.Schedule()
        self.assertEqual(schedule.reason(news(last_digest_ts=None), 1000000.0), "catch-up")

    def test_routine_waits_its_minutes_and_urgent_news_waits_one(self):
        schedule = ticker.Schedule()
        schedule.reason(news(), 1000000.0)
        schedule.sent(1000000.0)
        schedule.reason(news(pending_digest=False), 1000001.0)
        self.assertEqual(schedule.reason(news(), 1000030.0), "")
        self.assertEqual(schedule.reason(news(material=True), 1000030.0), "")
        self.assertEqual(schedule.reason(news(material=True), 1000060.0), "material")
        self.assertEqual(schedule.reason(news(), 1000299.0), "")
        self.assertEqual(schedule.reason(news(), 1000300.0), "routine")

    def test_an_unread_tick_is_not_repeated_for_two_minutes(self):
        schedule = ticker.Schedule()
        schedule.sent(1000000.0)
        self.assertEqual(schedule.reason(news(material=True), 1000090.0), "")
        self.assertEqual(schedule.reason(news(material=True), 1000121.0), "material")

    def test_tick_names_who_is_waiting(self):
        clock = time.strftime("%H:%M", time.localtime(1000000.0))
        data = news(waiting=[{"name": "Cleanup"}, {"name": "Part 11"}])
        self.assertEqual(ticker.tick_text(data, "routine", 1000000.0),
                         f"monitor tick {clock}: 1 changed, waiting on you: Cleanup; Part 11")
        self.assertEqual(ticker.tick_text(news(), "catch-up", 1000000.0),
                         f"monitor tick {clock} (catch-up): 1 changed, nothing waiting on you")

    def test_loop_retries_a_busy_chat_and_stops_when_replaced(self):
        lives = [True, True, True, False]
        sent, held = [], [None]

        def send(text):
            sent.append(text)
            if len(sent) == 1:
                raise ticker.Busy("active run")

        loop = ticker.Ticker(lambda: lives.pop(0), lambda: held.pop() if held else news(
            material=True, last_digest_ts=None), send, lambda *parts: None, every=0.01)
        loop.start()
        loop.join(5)
        self.assertFalse(loop.is_alive())
        self.assertEqual(len(sent), 2)

    def test_post_sends_the_tick_with_the_key_and_never_reloads_the_chat(self):
        goose = FakeGoose()
        ticker.post(goose.address, "secret-1", "20261225_7", "monitor tick 09:00", PHONE_HOST)
        goose.finish()
        self.assertIn("X-Secret-Key: secret-1", goose.head)
        self.assertNotIn("Origin:", goose.head)
        calls = [m for m in goose.requests if "method" in m]
        self.assertEqual([m["method"] for m in calls],
                         ["initialize", "session/prompt"])
        self.assertEqual(calls[0]["params"]["clientInfo"], {"name": "grouse", "version": "0.4"})
        self.assertEqual(calls[0]["params"]["clientCapabilities"], {
            "_meta": {"goose": {"mcpHostCapabilities": {"extensions": PANELS}}}})
        self.assertEqual(calls[1]["params"]["sessionId"], "20261225_7")
        self.assertEqual(calls[1]["params"]["prompt"][0]["text"], "monitor tick 09:00")
        refused = [m for m in goose.requests if m.get("id") == "ask"]
        self.assertEqual(refused[0]["error"]["code"], -32601)

    def test_post_into_a_busy_chat_says_so(self):
        goose = FakeGoose(prompt_error="session already has active run")
        with self.assertRaises(ticker.Busy):
            ticker.post(goose.address, "k", "20261225_7", "monitor tick", PHONE_HOST)
        goose.finish()


if __name__ == "__main__":
    unittest.main()
