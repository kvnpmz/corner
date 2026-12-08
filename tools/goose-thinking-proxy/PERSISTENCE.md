# Persistence — `docker commit` model

## The mount facts

```
/workspace  ->  /dev/nvme0n1p3  (host bind mount)   NOT captured by docker commit
/           ->  overlay                              CAPTURED by docker commit
```

So the rule is inverted from what you'd assume:

- **`/workspace` is NOT where this should live.** It is a host mount; committing the
  container produces an image that does not contain it.
- **`/root`, `/etc`, `/usr/local` ARE captured.** That is where the working install
  belongs, and that is where `install.sh` puts it.

The repo in `/workspace/tools/goose-thinking-proxy` is the **source for regenerating**
the install, not the install itself.

## What lives where

| Path | Layer | Captured by commit |
| --- | --- | --- |
| `/root/.config/goose/thinking-proxy/` | overlay | yes |
| `/root/.config/goose/custom_providers/*.json` | overlay | yes |
| `/etc/sv/goose-thinking-proxy/run` | overlay | yes |
| `/etc/service/goose-thinking-proxy` (symlink) | overlay | yes |
| `/etc/rc.local` (boot hook) | overlay | yes |
| `/usr/local/bin/goose-effort` | overlay | yes |
| `/workspace/tools/goose-thinking-proxy/` | host mount | **no** |

## Workflow

Deploy the repo into the container layer:

```sh
sudo /workspace/tools/goose-thinking-proxy/install.sh
```

Then commit the image:

```sh
docker commit <container> <image>:<tag>
```

The committed image now carries the proxy, both provider configs and the boot hook.
After a rebuild from that image the proxy starts by itself via `/etc/rc.local`
(`/etc/runit/2` executes it during stage 2).

## Verify a committed image

```sh
docker run --rm <image>:<tag> sh -c '
  curl -s -o /dev/null -w "health=%{http_code}\n" http://127.0.0.1:8890/health
  grep -c ensure.sh /etc/rc.local
'
```

`health=200` and `1` mean the commit captured everything.

## If you ever lose the install

`/workspace` survives, so the repo is still there:

```sh
sudo /workspace/tools/goose-thinking-proxy/install.sh
```

## Two things that do NOT survive a commit

- **The running process.** `docker commit` captures a filesystem, not processes.
  `rc.local` handles startup — that is exactly what the hook is for.
- **`/root/.commandcode-key`, `/root/.opencode-key`, `~/.config/goose/secrets.yaml`**
  DO live on the overlay, so they *are* captured. **A committed image will contain
  your API keys.** Treat the image as a secret, or move the keys to environment
  variables injected at run time.
