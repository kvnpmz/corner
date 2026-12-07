# goose-thinking-proxy — container persistence

Container reality (verified 2026-12-07):

| | |
| --- | --- |
| `/workspace` | **host ext4 → survives rebuild** |
| `/` (overlay) | **dies on rebuild** |

Everything the installer writes lives on `/`:

```
/root/.config/goose/thinking-proxy/      # code
/root/.config/goose/custom_providers/    # provider configs
/etc/sv/goose-thinking-proxy/            # runit unit
/usr/local/bin/goose-effort              # CLI
```

So a **rebuild** erases the install. A **restart** of the same container keeps it
(the overlay persists), but nothing re-launches the proxy — `runsvdir` is not running
in this image, and PID 1 is `/bin/sh`, not `runit-init`.

## After a container rebuild

```sh
cd /workspace/goose-thinking-proxy && ./install.sh
```

That is the whole recovery. It re-copies code, re-points both providers, reinstalls
the runit unit and CLI, and starts the proxy.

## After a plain container restart

```sh
/workspace/goose-thinking-proxy/ensure.sh
```

Or make it automatic — add one line to `/etc/rc.local` (run by runit stage 2,
see `/etc/runit/2`):

```sh
[ -x /workspace/goose-thinking-proxy/ensure.sh ] && /workspace/goose-thinking-proxy/ensure.sh
```

## Checking state

```sh
/workspace/goose-thinking-proxy/ensure.sh          # idempotent, starts if needed
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8890/health
SVDIR=/etc/service sv status goose-thinking-proxy
```

## If the version in this repo looks stale

The live copy under `/root/.config/goose/thinking-proxy/` is what Goose talks to.
If you edit code, edit it here (`/workspace`, persistent) and re-run `install.sh`
to push it into place.
