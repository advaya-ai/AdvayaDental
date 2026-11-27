"""One-command build for a daily reel whose spec is in content/reels/specs/<reel_id>.json.

    python build/daily_reel.py next-id            # print the next free number (e.g. 104)
    python build/daily_reel.py check <reel_id>    # validate the spec + caption, no API calls
    python build/daily_reel.py build <reel_id>    # voice-over + OpenFilm project (then `openfilm look` in it)
    python build/daily_reel.py render <reel_id>   # render the MP4 at -14 LUFS
    python build/daily_reel.py sheet <reel_id>    # contact sheet of the MP4 with Instagram's safe area in red
    python build/daily_reel.py queue <reel_id>    # copy the MP4 + caption into the Instagram queue

Caption for Instagram lives next to the spec: specs/<reel_id>.caption.txt
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

BUILD = Path(__file__).resolve().parent
REELS = BUILD.parent
SPECS_DIR = REELS / "specs"
QUEUE = REELS.parent.parent / "automations/instagram/queue"
PY = sys.executable
KINDS = ["hook", "lockin", "body", "rehook", "body", "rehook", "payoff", "cta"]
STYLES = {"plain", "blue", "warn", "ok"}


def proj_dir(rid):
    return REELS / rid.replace("_", "-")


def next_id():
    nums = [int(m.group(1)) for p in list(REELS.iterdir()) + list(SPECS_DIR.glob("*.json"))
            if (m := re.match(r"(\d{3})[_-]", p.name))]
    return max(nums + [103]) + 1


def check(rid):
    sys.path.insert(0, str(BUILD))
    from specs import REELS as SPECS
    errs = []
    if rid not in SPECS:
        raise SystemExit(f"no spec: {SPECS_DIR / (rid + '.json')}")
    if not re.fullmatch(r"\d{3}_[a-z0-9_]+", rid):
        errs.append("reel_id must look like 104_short_slug")
    beats = SPECS[rid]["beats"]
    kinds = [b["kind"] for b in beats]
    if kinds != KINDS:
        errs.append(f"beat kinds must be {KINDS}, got {kinds}")
    for i, b in enumerate(beats, 1):
        if b["kind"] == "hook":
            if b.get("vo"):
                errs.append("hook beat must have empty vo (silent text hook)")
            if len(b["headline"].split()) > 14:
                errs.append(f"hook headline too long ({len(b['headline'].split())} words, max 14)")
        elif not b.get("vo"):
            errs.append(f"beat {i} ({b['kind']}) needs vo")
        if b["kind"] != "rehook" and not b.get("rows"):
            errs.append(f"beat {i} ({b['kind']}) needs rows")
        if len(b.get("rows", [])) > 4:
            errs.append(f"beat {i} has {len(b['rows'])} rows, max 4")
        for r in b.get("rows", []):
            if len(r) != 4 or r[3] not in STYLES:
                errs.append(f"beat {i} row {r} must be [icon, label, value, style in {sorted(STYLES)}]")
            elif len(r[2]) > 42:
                errs.append(f"beat {i} row value too long (max 42 chars): {r[2]}")
        if len(b["headline"]) > 80:
            errs.append(f"beat {i} headline too long (max 80 chars)")
    payoff = next(b for b in beats if b["kind"] == "payoff") if "payoff" in kinds else None
    if payoff and not all(re.search(rf"\b{w}\b", payoff["vo"], re.I) for w in ("one", "two", "three")[:len(payoff["rows"])]):
        errs.append("payoff vo must say 'One.' 'Two.' 'Three.' so rows appear on cue")
    chars = sum(len(b.get("vo", "")) for b in beats)
    if chars > 1050:
        errs.append(f"voice-over is {chars} chars, keep it under 1050 (~65 s at 1.2x)")
    cap = SPECS_DIR / f"{rid}.caption.txt"
    if not cap.exists():
        errs.append(f"missing caption file {cap.name}")
    else:
        tags = re.findall(r"(?<!\w)#\w+", cap.read_text(encoding="utf-8"))
        if not tags:
            errs.append("caption has no hashtags")
        elif len(tags) > 5:
            errs.append(f"caption has {len(tags)} hashtags, Instagram counts only 5 (cap since Dec 2025)")
    if errs:
        raise SystemExit("SPEC PROBLEMS:\n- " + "\n- ".join(errs))
    print(f"{rid}: spec ok, {len(beats)} beats, {chars} VO chars")


def run(args, cwd=None):
    print("$", " ".join(map(str, args)), flush=True)
    r = subprocess.run(args, cwd=cwd, shell=(sys.platform == "win32" and args[0] == "openfilm"))
    if r.returncode:
        raise SystemExit(f"step failed ({r.returncode}): {' '.join(map(str, args))}")


def build(rid):
    check(rid)
    proj = proj_dir(rid)
    music = proj / "assets/audio/music"
    music.mkdir(parents=True, exist_ok=True)
    if not any(music.iterdir()):
        for f in (BUILD / "music").glob("*.mp3"):
            shutil.copy(f, music / f.name)
            break
    run([PY, str(BUILD / "tts_eleven.py"), "gen", rid])
    run([PY, str(BUILD / "build_film.py"), rid])
    print(f"built {proj} -- now check it: cd there and run `openfilm look`")


def strip_extra_captions(proj):
    """OpenFilm Studio sometimes adds its own auto-caption track (captions/captions.vtt) next to ours,
    which draws a second, faint caption line under Instagram's UI. Keep only our captions.vtt."""
    film = proj / "film.html"
    html = film.read_text(encoding="utf-8")
    fixed = re.sub(r'<section>\s*<track kind="captions" src="captions/[^"]*"[^>]*>\s*</section>\s*', "", html)
    if fixed != html:
        film.write_text(fixed, encoding="utf-8")
        print("removed OpenFilm's extra caption track from film.html")


def render(rid):
    proj = proj_dir(rid)
    strip_extra_captions(proj)
    run(["openfilm", "render", "--loudness=-14"], cwd=proj)
    mp4 = proj / f"{proj.name}.mp4"
    if not mp4.exists():
        raise SystemExit(f"render produced no {mp4.name}")
    print(f"rendered {mp4}")


def sheet(rid, video=None):
    """contact sheet of the rendered MP4, one frame per second-ish, with Instagram's safe area in red.
    Anything outside the red frame (top ~220 px, bottom ~420 px, 100 px sides) sits under Instagram's UI."""
    proj = proj_dir(rid)
    mp4 = Path(video) if video else proj / f"{proj.name}.mp4"
    if not mp4.exists():
        raise SystemExit(f"no video: {mp4} (render first)")
    out = proj / f"{proj.name}.safe.jpg"
    W, H, n, cols = 1080, 1920, 16, 8
    tw, th = 270, 480
    k = tw / W
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp4)],
                               capture_output=True, text=True).stdout.strip())
    box = (f"drawbox=x={100 * k:.0f}:y={220 * k:.0f}:w={(W - 200) * k:.0f}:h={(1500 - 220) * k:.0f}:color=red@0.8:t=2")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp4), "-vf",
                    f"fps={n / dur:.5f},scale={tw}:{th},{box},tile={cols}x{n // cols}", "-frames:v", "1", str(out)],
                   check=True)
    print(f"safe-area sheet: {out}")


def queue(rid):
    proj = proj_dir(rid)
    mp4 = proj / f"{proj.name}.mp4"
    cap = SPECS_DIR / f"{rid}.caption.txt"
    if not mp4.exists() or not cap.exists():
        raise SystemExit("build first (need the MP4 and the caption)")
    QUEUE.mkdir(parents=True, exist_ok=True)
    shutil.copy(mp4, QUEUE / f"{rid}.mp4")
    shutil.copy(cap, QUEUE / f"{rid}.txt")
    print("queued:", sorted(p.name for p in QUEUE.glob("*.mp4")))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["next-id"]:
        print(next_id())
    elif len(a) == 2 and a[0] in ("check", "build", "render", "sheet", "queue"):
        {"check": check, "build": build, "render": render, "sheet": sheet, "queue": queue}[a[0]](a[1])
    elif len(a) == 3 and a[0] == "sheet":
        sheet(a[1], a[2])
    else:
        raise SystemExit(__doc__)
