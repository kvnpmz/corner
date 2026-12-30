#!/usr/bin/env bash
# update.sh -- drop Instagram "Saved posts" HTML exports into inbox/, then run this.
# Adds only links never seen before, then downloads new reels (yt-dlp) and photos (gallery-dl).
set -uo pipefail
BASE="$HOME/src/reel/instagram_ideas"
cd "$BASE" || exit 1

INBOX="$BASE/inbox"
mkdir -p "$INBOX" "$BASE/processed" "$BASE/videos" "$BASE/images"

if pgrep -f 'sbin/[y]t-dlp .*saved_links.txt' >/dev/null 2>&1; then
  echo "Another download is running -- try again when it finishes."
  exit 1
fi

shopt -s nullglob
files=("$INBOX"/*.html)
if [ ${#files[@]} -eq 0 ]; then
  echo "inbox/ is empty -- drop your exported 'Saved posts' .html in there, then re-run."
  exit 0
fi

python3 - "$BASE" <<'PY'
import re, os, sys, glob
base = sys.argv[1]
inbox = os.path.join(base, 'inbox')
master = os.path.join(base, 'saved_links.txt')

URL_RE = re.compile(r'https://www\.instagram\.com/(?:reel|p)/[A-Za-z0-9_-]+')

def norm(u):
    return u.rstrip('/') + '/'

# Read the master list by extracting URLs, not by line. This self-heals any
# line that was mangled by a missing trailing newline in an earlier version.
known = []
if os.path.exists(master):
    raw_master = open(master, encoding='utf-8', errors='replace').read()
    for u in URL_RE.findall(raw_master):
        n = norm(u)
        if n not in known:
            known.append(n)

seen = set(known)
new = []
for path in sorted(glob.glob(os.path.join(inbox, '*.html'))):
    html = open(path, encoding='utf-8', errors='replace').read()
    for raw in URL_RE.findall(html):
        u = norm(raw)
        if u not in seen:
            seen.add(u)
            new.append(u)

reels = [u for u in new if '/reel/' in u]
posts = [u for u in new if '/p/' in u]

if known or new:
    with open(master, 'w') as f:
        for u in known + new:
            f.write(u + '\n')

open(os.path.join(base, 'new_reels.txt'), 'w').write('\n'.join(reels) + ('\n' if reels else ''))
open(os.path.join(base, 'new_posts.txt'), 'w').write('\n'.join(posts) + ('\n' if posts else ''))

print("links in export(s): %d | already known: %d | NEW: %d (%d reels, %d posts)"
      % (len(seen), len(seen) - len(new), len(new), len(reels), len(posts)))
PY

if [ -s new_reels.txt ]; then
  echo "--- downloading $(grep -c . new_reels.txt) new reel(s) ---"
  yt-dlp --cookies-from-browser firefox \
    -a new_reels.txt \
    -o "%(uploader)s - %(id)s.%(ext)s" \
    -P "$BASE/videos" \
    -f "bv*[width<=720]+ba/bv*[height<=720]+ba/bv*+ba/b" \
    -S "res,+tbr" \
    --download-archive "$BASE/archive.txt" \
    --sleep-interval 45 \
    --newline --no-overwrites --ignore-errors \
    --retries 3 --fragment-retries 3 \
    --merge-output-format mp4
fi

if [ -s new_posts.txt ]; then
  echo "--- downloading $(grep -c . new_posts.txt) new photo post(s) ---"
  gallery-dl --cookies-from-browser firefox \
    -d "$BASE/images" \
    --download-archive "$BASE/images/.gallery-dl-archive.txt" \
    --sleep 3-6 \
    -i new_posts.txt
fi

ts=$(date +%Y%m%d-%H%M%S)
for f in "${files[@]}"; do
  mv "$f" "processed/${ts}_$(basename "$f")"
done

echo "--- done. videos: $(ls -1 videos | grep -vE 'fdash|\.m4a$|\.part$' | grep -c .) | images: $(find images -name '*.jpg' | wc -l) ---"
