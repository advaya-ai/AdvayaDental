"""Daily Instagram poster for @advaya__ai.

Drop files into automations/instagram/queue/:
    001_my_reel.mp4   + 001_my_reel.txt   (caption, UTF-8)
    002_photo.jpg     + 002_photo.txt     (images need a public URL host; videos are temp-hosted)

Each run posts the FIRST item (alphabetical) that has a caption file, then moves both files
to posted/. Posts at most once per calendar day. Items without a caption .txt are skipped
(never posted uncaptioned). Log: automations/instagram/posted/log.txt

    python daily.py            # post next item (if not already posted today)
    python daily.py --dry-run  # show what would be posted
    python daily.py --force    # ignore the once-per-day guard
"""
import datetime as dt
import shutil
import sys
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
QUEUE = HERE / "queue"
POSTED = HERE / "posted"
LOG = POSTED / "log.txt"
VIDEO = {".mp4", ".mov"}
IMAGE = {".jpg", ".jpeg", ".png"}

sys.path.insert(0, str(HERE))


def log(msg):
    POSTED.mkdir(exist_ok=True)
    line = f"{dt.datetime.now():%Y-%m-%d %H:%M:%S}  {msg}"
    print(line)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def posted_today():
    if not LOG.exists():
        return False
    today = f"{dt.date.today():%Y-%m-%d}"
    return any(l.startswith(today) and "PUBLISHED" in l
               for l in LOG.read_text(encoding="utf-8").splitlines())


def next_item():
    QUEUE.mkdir(exist_ok=True)
    for media in sorted(QUEUE.iterdir()):
        ext = media.suffix.lower()
        if ext not in VIDEO | IMAGE:
            continue
        cap = media.with_suffix(".txt")
        if not cap.exists():
            log(f"SKIP {media.name}: no caption file {cap.name}")
            continue
        return media, cap.read_text(encoding="utf-8").strip()
    return None, None


def main():
    dry = "--dry-run" in sys.argv
    force = "--force" in sys.argv
    if posted_today() and not force:
        print("Already posted today; nothing to do.")
        return
    media, caption = next_item()
    if not media:
        log("QUEUE EMPTY: nothing posted")
        return
    if dry:
        print(f"Would post: {media.name}\n---\n{caption}\n---")
        return

    import ig
    try:
        if media.suffix.lower() in VIDEO:
            ig.cmd_reel(str(media), caption)
        else:
            url = ig.temp_public_url(str(media))
            ig.cmd_publish(url, caption)
    except SystemExit as e:
        log(f"FAILED {media.name}: {e}")
        sys.exit(1)
    except Exception:
        log(f"FAILED {media.name}: {traceback.format_exc(limit=1).strip()}")
        sys.exit(1)

    POSTED.mkdir(exist_ok=True)
    stamp = f"{dt.date.today():%Y%m%d}_"
    shutil.move(str(media), POSTED / (stamp + media.name))
    shutil.move(str(media.with_suffix(".txt")), POSTED / (stamp + media.with_suffix(".txt").name))
    log(f"PUBLISHED {media.name}")


if __name__ == "__main__":
    main()
