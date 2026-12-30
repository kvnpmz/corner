# Instagram saved posts

## To add new saved posts

1. Export your saved posts from Instagram (the same data-export that gives
   `saved_posts.html`).
2. Drop the `.html` file into `inbox/`.
3. Run:

   ```
   cd ~/src/reel/instagram_ideas && ./update.sh
   ```

It remembers every link it has ever seen, so re-dropping a file that contains
old posts plus new ones only downloads the new ones.

## Where things live

| Path | What |
|---|---|
| `videos/` | Reels, named `<uploader> - <post_id>.mp4` |
| `images/instagram/<username>/` | Photo posts |
| `saved_links.txt` | Master list of every link ever ingested (source of truth) |
| `archive.txt` | yt-dlp ledger — prevents re-downloading a reel |
| `images/.gallery-dl-archive.txt` | gallery-dl ledger — prevents re-downloading a photo |
| `inbox/` | Drop new exports here |
| `processed/` | Consumed exports, timestamped |
| `to_delete/` | Move files you've reviewed and don't want, then empty it |
| `update.sh` | The one command above |
| `sweep_failed.sh` | Retries reels that failed (dead posts will still fail) |

## Notes

- Uses Firefox cookies for auth (`--cookies-from-browser firefox`).
- ~90s per reel (45s pause per format stream, since each reel has video+audio).
- Dead/deleted posts fail with HTTP 400 and are skipped automatically.

## Reviewing / deleting files

Move anything you don't want into `to_delete/` (videos or images, flat). Once
you're happy, empty it:

```
cd ~/src/reel/instagram_ideas && /usr/bin/rm -rf to_delete/* 
```

Deleted files stay in `archive.txt`, so `update.sh` will **not** re-download
them later.

## Quality / size

Downloads the *smallest native stream* at 720p or below (`-S "+tbr"`), roughly
7x smaller than the 1080p default with no re-encoding. Instagram does not serve
a 480p variant, so 480p means a lossy second re-encode -- and at good quality
settings that comes out *larger* than the 720p low-bitrate stream.

To change it, edit the two `-f` / `-S` lines in `update.sh`:

- Max space: `-S "+tbr"` (current default)
- Max quality: delete both lines (falls back to best 1080p)
- Middle ground: `-S "tbr:600"` to target ~600 kbps

## Grabbing individual videos: `igv`

Put one link per line in `links.txt` (a full URL or just the code), then run
`igv`. Everything lands in `profiles/<handle>/`.

```
# in ~/src/reel/instagram_ideas/links.txt
https://www.instagram.com/reel/Dguo6HsC6wf/
Df4VktwN5Sm
```

```
igv               # reads links.txt
igv other.txt     # reads any other file
```

Blank lines and `#` comments are ignored. Same 720p setting; own archive at
`profiles/.archive.txt`, so re-running never re-downloads. `links.txt` is left
alone after a run -- old lines are simply skipped.

Video posts only -- a photo link will error and be skipped.
