# goose-thinking-proxy

Makes the Goose desktop **thinking-effort dropdown actually work** for `engine: openai` custom providers.

## The bug

Goose sends the UI's choice as `thinking_effort`. DeepSeek reads `reasoning_effort`.
Different key, so the setting is **silently ignored** — no error, thinking stays on.

Worse, the two providers spell "off" differently, and each rejects the other's spelling
without complaint:

| UI choice | CommandCode expects | OpenCode Go expects |
| --------- | ------------------- | ------------------- |
| off       | `off`               | `none`              |

So even a hand-written config could only ever fix one provider at a time.

## The fix

A local mailroom on `127.0.0.1:8890` between Goose and the providers.
Both provider `base_url`s point at it. It relabels each request body
(`thinking_effort` → `reasoning_effort`, remapped per provider) and streams the
response back untouched.

```
Goose ──► 127.0.0.1:8890 ──► api.commandcode.ai  (/cc/...)
                        └──► opencode.ai/zen/go/v1 (/oc/...)
```

Behaviour worth knowing:

- **Streams.** Forwards SSE chunks as they arrive (`read1(4096)` loop). No added latency.
- **UI wins.** If the body carries no effort, it reads `agent-session-id` from the
  headers and looks up what you picked in the dropdown, from Goose's own session DB.
- **Per-model exceptions.** `deepseek/deepseek-v4-flash-fast` *rejects* `off` with a
  400, so it is silently downgraded to `low`.
- **Transparent on error.** Upstream status and body pass straight through.

## Install

```sh
sudo /workspace/tools/goose-thinking-proxy/install.sh
```

This deploys into the **container layer** (`/root`, `/etc`, `/usr/local`) - not
`/workspace`, which is a host bind mount and would be lost by `docker commit`.
See `PERSISTENCE.md`.

Then **restart the Goose app** so it picks up the new provider URLs.

## Usage

Three ways to set effort, all equivalent:

1. **The Goose UI dropdown** — off / low / medium / high / max
2. **`goose-effort low`** — sets the default for both providers
3. **`goose-effort`** with no argument — shows current state

Default is `medium`, which is what DeepSeek uses when you send nothing.

## Verifying it works

```sh
curl -s http://127.0.0.1:8890/health          # 200
tail -f translations.jsonl                    # {"in":"off","out":"off","provider":"cc"}
SVDIR=/etc/service sv status goose-thinking-proxy
```

Reasoning tokens at `off` should be exactly `0` on both providers.

## Layout

| Path | Why |
| --- | --- |
| `proxy.py` | the translator (~230 lines) |
| `session_effort.py` | reads the dropdown choice from Goose's session DB |
| `config.json` | port, routes, default effort |
| `install.sh` | wires up providers + runit service + `goose-effort` |
| `translations.jsonl` | runtime log (gitignored) |

## Caveats

- **This is a shim around a Goose bug.** The real fix belongs upstream: `engine: openai`
  providers should translate `thinking_effort` → `reasoning_effort`, the way OpenRouter
  already does. Until then this is the workaround.
- **runit, not systemd.** `systemctl` does not exist in this container. The service is
  `/etc/sv/goose-thinking-proxy/run`, symlinked into `/etc/service`.
- **`sv` needs `SVDIR`.** The live service dir is not where `sv` looks by default, so
  `sv status` fails while `SVDIR=/etc/service sv status` works.
- **Bound to loopback only.** Do not expose port 8890; it forwards your API keys.
