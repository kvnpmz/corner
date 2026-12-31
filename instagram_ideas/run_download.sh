#!/usr/bin/env bash
set -u
BASE="$HOME/src/reel/instagram_ideas"
cd "$BASE/videos" || exit 1
exec yt-dlp \
  --cookies-from-browser firefox \
  -a "$BASE/saved_links.txt" \
  -o "%(uploader)s - %(id)s.%(ext)s" \
  --download-archive "$BASE/archive.txt" \
  --sleep-interval 45 \
  --newline \
  --no-overwrites \
  --ignore-errors \
  --retries 3 \
  --fragment-retries 3 \
  --merge-output-format mp4
