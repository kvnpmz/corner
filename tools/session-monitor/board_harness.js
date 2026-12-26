"use strict";
const fs = require("fs");
const path = require("path");
const vm = require("vm");

const frames = JSON.parse(process.argv[2]);
const html = fs.readFileSync(path.join(__dirname, "board.html"), "utf8");
let script = html.match(/<script>([\s\S]*)<\/script>/)[1];
if (frames[0].on_phone) script = script.replace("var ON_PHONE = false;", "var ON_PHONE = true;");

const start = new Date(2026, 11, 25, 12, 0, 0).getTime();
let now = start;
let timers = [];
let timerId = 0;
let served = 0;
let consumed = false;
const listeners = [];
const storage = new Map();
const line = { textContent: html.match(/<div id="line">([^<]*)<\/div>/)[1], title: "", className: "" };
const seen = { requests: [], messages: [], modes: null, sizes: [] };
const rootStyle = { background: "" };

function deliver(message) {
  queueMicrotask(() => listeners.forEach(
    (listen) => listen({ data: { jsonrpc: "2.0", ...message } })));
}

function poll() {
  const frame = frames[served++];
  const changed = !consumed && !!frame.changed;
  const pending = changed || (!consumed && !!frame.material);
  consumed = false;
  const data = {
    now: now / 1000,
    changed,
    material: pending && !!frame.material,
    pending_digest: pending,
    last_digest_ts: null,
    server_started_ts: start / 1000,
    superseded: !!frame.superseded,
    settings: { routine_minutes: frame.routine_minutes || 5, paused: !!frame.paused },
    sessions: frame.sessions || (changed ? [{ name: "Builder", status: "running", changed }] : []),
    waiting: (frame.waiting || []).map((name) => ({ name })),
  };
  if (frame.old_server) delete data.waiting;
  if (frame.host_change) {
    deliver({ method: "ui/notifications/host-context-changed", params: frame.host_change });
  }
  return { structuredContent: data };
}

function postMessage(msg) {
  seen.requests.push(msg.method);
  if (msg.method === "ui/notifications/size-changed") seen.sizes.push(msg.params.height);
  if (msg.id === undefined) return;
  let result = {};
  if (msg.method === "ui/initialize") {
    seen.modes = msg.params.appCapabilities.availableDisplayModes;
    result = { hostContext: { displayMode: "inline",
                              availableDisplayModes: ["inline", "fullscreen", "pip"],
                              ...frames[0].host } };
  } else if (msg.method === "tools/call") {
    result = poll();
    if (frames[served - 1].no_app_calls) result = {};
  } else if (msg.method === "ui/message") {
    seen.messages.push({ at: (now - start) / 1000, text: msg.params.content[0].text });
    consumed = true;
  }
  deliver({ id: msg.id, result });
}

class Clock extends Date {
  constructor(...args) { super(...(args.length ? args : [now])); }
  static now() { return now; }
}

vm.runInNewContext(script, {
  Date: Clock,
  window: { parent: { postMessage }, addEventListener: (_, listen) => listeners.push(listen) },
  document: {
    getElementById: () => line,
    body: { getBoundingClientRect: () => (
      { height: now - start < (frames[0].hidden_for || 0) ? 0 : 24 }) },
    documentElement: { style: rootStyle },
    addEventListener() {},
  },
  localStorage: {
    getItem: (key) => storage.get(key) ?? null,
    setItem: (key, value) => storage.set(key, value),
    removeItem: (key) => storage.delete(key),
  },
  setTimeout: (run, delay) => {
    timers.push({ id: ++timerId, at: now + delay, run });
    return timerId;
  },
  clearTimeout: (id) => { timers = timers.filter((t) => t.id !== id); },
});

(async () => {
  for (;;) {
    await new Promise(setImmediate);
    if (served >= frames.length || !timers.length) break;
    timers.sort((a, b) => a.at - b.at);
    const next = timers.shift();
    now = next.at;
    next.run();
  }
  process.stdout.write(JSON.stringify(
    { ...seen, line: line.textContent, polls: served, background: rootStyle.background }));
})();
