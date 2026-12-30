#!/usr/bin/env bash
# Retry reels that the main run failed on, using Firefox cookies for auth.
# Safe to re-run. Refuses to run while the main downloader is active.
set -u
BASE="$HOME/src/reel/instagram_ideas"
cd "$BASE/videos" || exit 1

if pgrep -f 'sbin/[y]t-dlp -a .*saved_links.txt' >/dev/null 2>&1; then
  echo "REFUSING: main downloader still running (would collide on .part files)."
  exit 1
fi

python3 - "$BASE" > "$BASE/failed_links.txt" <<'PY'
import re, sys, os
base = sys.argv[1]
links = [l.strip() for l in open(os.path.join(base,'saved_links.txt')) if l.strip()]
arch = set()
ap = os.path.join(base,'archive.txt')
if os.path.exists(ap):
    for line in open(ap):
        p = line.split()
        if len(p) >= 2: arch.add(p[1])
out = []
for u in links:
    if '/p/' in u:          # photo posts handled by gallery-dl -> images/
        continue
    m = re.search(r'/(?:reel|p)/([A-Za-z0-9_-]{5,})', u)
    if m and m.group(1) not in arch:
        out.append(u)
print('\n'.join(out))
PY

COUNT=$(grep -c . "$BASE/failed_links.txt" 2>/dev/null || echo 0)
echo "reels needing retry: $COUNT"
[ "$COUNT" -eq 0 ] && { echo "nothing to do"; exit 0; }

exec yt-dlp \
  --cookies-from-browser firefox \
  -a "$BASE/failed_links.txt" \
  -o "%(uploader)s - %(id)s.%(ext)s" \
  --download-archive "$BASE/archive.txt" \
  --sleep-interval 45 \
  --newline \
  --no-overwrites \
  --ignore-errors \
  --retries 3 \
  --fragment-retries 3 \
  --merge-output-format mp4
