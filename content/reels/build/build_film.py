"""Build OpenFilm projects for the trend reels from specs.py.

    python build_film.py [reel_id ...]

For each reel: <reels>/<id>/ gets fonts, theme.css, scene.js, one page per beat and film.html.
Beat lengths follow the voice-over when assets/audio/vo/<NN>.* exists (made with
`openfilm get tts --out NN ...`), else an estimate from word count.
"""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

BUILD = Path(__file__).resolve().parent
REELS = BUILD.parent
FONTS = Path(os.environ["LOCALAPPDATA"]) / "Microsoft/Windows/Fonts"
sys.path.insert(0, str(BUILD))
from specs import REELS as SPECS  # noqa: E402

GAP = 0.15         # silence after each line of VO
SPEED = 1.2        # VO playback speed (OpenFilm `speed`; captions follow it)
WPS = 2.6          # estimate when no VO yet


def vo_file(proj, n):
    d = proj / "assets/audio/vo"
    if not d.exists():
        return None
    for f in sorted(d.glob(f"{n:02d}.*")):
        if f.suffix.lower() in (".mp3", ".wav", ".m4a", ".ogg"):
            return f
    return None


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True).stdout.strip()
    return float(out)


def vtt_words(path):
    """[(start_seconds, word)] from a WebVTT with <hh:mm:ss.mmm> word tags."""
    if not path.exists():
        return []
    words, cue_start = [], 0.0
    ts = lambda s: sum(float(x) * m for x, m in zip(s.split(":")[::-1], (1, 60, 3600)))
    for line in path.read_text(encoding="utf-8").splitlines():
        if "-->" in line:
            cue_start = ts(line.split("-->")[0].strip())
            continue
        if not line.strip() or line.startswith("WEBVTT"):
            continue
        cur = cue_start
        for m in re.finditer(r"(?:<(\d+:\d+:\d+\.\d+|\d+:\d+\.\d+)>)?([^<]+)", line):
            if m.group(1):
                cur = ts(m.group(1))
            for w in m.group(2).split():
                words.append((cur, w))
    return words


def row_times(beat, length, words):
    n = len(beat["rows"])
    if not n:
        return []
    if beat["kind"] == "payoff" and words:
        marks = []
        for key in ("one", "two", "three", "four"):
            hit = next((t for t, w in words if re.sub(r"\W", "", w).lower() == key and t not in marks), None)
            if hit is not None:
                marks.append(hit)
        if len(marks) >= n:
            return [round(max(0.35, m), 2) for m in marks[:n]]
    if beat["kind"] == "hook":
        return [0.45 + 0.25 * i for i in range(n)]
    span = max(0.6, min(length * 0.55, 1.4 * n))
    return [round(0.45 + i * span / n, 2) for i in range(n)]


SAFE_TOP, SAFE_BOTTOM, SAFE_SIDE = 220, 1500, 100   # Instagram's UI covers the top ~220 px and bottom ~420 px


def cap_line(beat):
    """caption box top, as % of 1920 px: inside Instagram's safe area and below the card."""
    rows = len(beat.get("rows", []))
    return 72 if rows <= 3 else 73   # 4-row cards are drawn dense (theme.css .card.dense)


def build(reel_id):
    spec = SPECS[reel_id]
    proj = REELS / reel_id.replace("_", "-", 1).replace("_", "-")
    proj.mkdir(exist_ok=True)
    (proj / "assets/fonts").mkdir(parents=True, exist_ok=True)
    for f in ("Montserrat-ExtraBold.otf", "Montserrat-Bold.otf", "Montserrat-SemiBold.otf"):
        if not (proj / "assets/fonts" / f).exists():
            shutil.copy(FONTS / f, proj / "assets/fonts" / f)
    shutil.copy(BUILD / "theme.css", proj / "theme.css")
    shutil.copy(BUILD / "scene.js", proj / "scene.js")

    beats = spec["beats"]
    plan, t = [], 0.0
    for i, b in enumerate(beats, 1):
        vf = vo_file(proj, i) if b["vo"] else None
        if vf:
            vlen = duration(vf) / SPEED
            words = [(t / SPEED, w) for t, w in vtt_words(vf.with_suffix(".vtt"))]
        else:
            vlen = len(b["vo"].split()) / WPS / SPEED if b["vo"] else 0.0
            words = []
        length = round((b.get("hold", 0) if not b["vo"] else vlen + min(b.get("gap", GAP), 0.5)), 2)
        plan.append(dict(n=i, beat=b, start=round(t, 2), length=length, vo=vf, vlen=vlen, words=words))
        t += length
    total = round(t, 2)

    for p in plan:
        b = p["beat"]
        scene = dict(topic=spec["topic"], kind=b["kind"], headline=b["headline"], tag=b.get("tag", ""),
                     rows=b["rows"], footer=b.get("footer", ("", "")), duration=p["length"],
                     offset=p["start"], total=total, rowAt=row_times(b, p["length"], p["words"]))
        name = f"{p['n']:02d}-{b['kind']}.html"
        (proj / name).write_text(f"""<!doctype html>
<html><head><meta charset="utf-8"><link rel="stylesheet" href="theme.css"></head>
<body>
<script>window.SCENE = {json.dumps(scene, ensure_ascii=False)};</script>
<script type="module" src="scene.js"></script>
</body></html>
""", encoding="utf-8")
        p["page"] = name

    # one caption track on film time, from each beat's word-timed VTT
    def fmt(x):
        h, r = divmod(max(x, 0), 3600); m, s = divmod(r, 60)
        return f"{int(h):02d}:{int(m):02d}:{s:06.3f}"
    cap = ["WEBVTT", "", "STYLE",
           "::cue { font-family: MontX, Montserrat, sans-serif; font-weight: 800; font-size: 46px; line-height: 1.35;"
           " color: #ffffff; background: #111318; padding: 14px 28px; border-radius: 18px; }",
           "::cue(:future) { color: rgba(255,255,255,.42); }", ""]
    for p in plan:
        ws = [(p["start"] + t, w) for t, w in p["words"]]  # already divided by SPEED
        if not ws:
            continue
        beat_end = p["start"] + p["vlen"]
        chunks, cur = [], []
        for i, (t, w) in enumerate(ws):
            cur.append((t, w))
            text = " ".join(x for _, x in cur)
            nxt = ws[i + 1] if i + 1 < len(ws) else None
            if (not nxt or len(cur) >= 4 or w[-1] in ".?!,:" and len(cur) >= 2
                    or len(text + " " + nxt[1]) > 26 or nxt[0] - t > 0.6):
                chunks.append(cur)
                cur = []
        for j, c in enumerate(chunks):
            start = c[0][0]
            nxt_start = chunks[j + 1][0][0] if j + 1 < len(chunks) else beat_end + 0.1
            end = min(nxt_start, c[-1][0] + 0.9) if j + 1 < len(chunks) else nxt_start
            body = " ".join((f"<{fmt(t)}>" if k else "") + w for k, (t, w) in enumerate(c))
            cap += [f"{fmt(start)} --> {fmt(end)} line:{cap_line(p['beat'])}% position:50% align:center size:92%", body, ""]
    has_caps = len(cap) > 6
    if has_caps:
        (proj / "captions.vtt").write_text("\n".join(cap), encoding="utf-8")

    pages = "\n".join(f'  <iframe id="{p["page"][:-5]}" src="{p["page"]}#t=0,{p["length"]}" at="{p["start"]}"></iframe>'
                      for p in plan)
    vos = "\n".join(f'  <audio id="vo-{p["n"]:02d}" src="{p["vo"].relative_to(proj).as_posix()}" at="{p["start"]}" speed="{SPEED}"></audio>'
                    for p in plan if p["vo"])
    music = ""
    beds = sorted((proj / "assets/audio/music").glob("*.*")) if (proj / "assets/audio/music").exists() else []
    if beds:
        bed, blen = beds[0], duration(beds[0])
        clips, at, k = [], 0.0, 1
        while at < total - 0.05:
            seg = round(min(blen, total - at), 3)
            clips.append(f'  <audio id="music-{k}" src="{bed.relative_to(proj).as_posix()}#t=0,{seg}" at="{round(at, 3)}" volume="0.14"></audio>')
            at += seg; k += 1
        music = "<section>\n" + "\n".join(clips) + "\n</section>"
    film = f"""<!doctype html>
<html>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080, height=1920">
<style>@font-face {{ font-family: "MontX"; src: url("assets/fonts/Montserrat-ExtraBold.otf"); font-weight: 800; }}</style>
</head>
<body>
{'<section>' + chr(10) + '  <track kind="captions" src="captions.vtt" srclang="en" label="English">' + chr(10) + '</section>' if has_caps else ''}
<section>
{pages}
</section>
{"<section>" + chr(10) + vos + chr(10) + "</section>" if vos else ""}
{music}
</body>
</html>
"""
    (proj / "film.html").write_text(film, encoding="utf-8")
    print(f"{proj.name}: {len(plan)} beats, {total:.1f}s, VO {'yes' if any(p['vo'] for p in plan) else 'estimated'}")


if __name__ == "__main__":
    ids = sys.argv[1:] or list(SPECS)
    for rid in ids:
        build(rid)
