"""ElevenLabs voice-over for the reels, with word timings as WebVTT (OpenFilm's format).

    python tts_eleven.py voices                 # list your voices (free)
    python tts_eleven.py gen <reel_id> [beat_n] # generate VO for each beat with a voice line

Key and settings come from content/reels/.env. Output: <project>/assets/audio/vo/NN.mp3 + NN.vtt
Never prints the key.
"""
import base64
import json
import sys
from pathlib import Path

import requests

BUILD = Path(__file__).resolve().parent
REELS = BUILD.parent
sys.path.insert(0, str(BUILD))
from specs import REELS as SPECS  # noqa: E402

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ENV = {}
for line in (REELS / ".env").read_text(encoding="utf-8").splitlines():
    if "=" in line and not line.strip().startswith("#"):
        k, v = line.split("=", 1)
        ENV[k.strip()] = v.strip()
API = "https://api.elevenlabs.io/v1"
HDR = {"xi-api-key": ENV["ELEVENLABS_API_KEY"]}


def fail(r):
    try:
        detail = r.json().get("detail")
    except Exception:
        detail = r.text[:300]
    raise SystemExit(f"ElevenLabs HTTP {r.status_code}: {detail}")


def cmd_voices():
    r = requests.get(f"{API}/voices", headers=HDR, timeout=60)
    if r.status_code != 200:
        fail(r)
    for v in r.json()["voices"]:
        lab = v.get("labels") or {}
        print(f"{v['voice_id']}  {v['name']:<28} {lab.get('gender','')}/{lab.get('age','')}/{lab.get('accent','')}  "
              f"{lab.get('descriptive') or lab.get('description') or ''} {lab.get('use_case') or ''} [{v.get('category')}]")
    s = requests.get(f"{API}/user/subscription", headers=HDR, timeout=60)
    if s.status_code == 200:
        j = s.json()
        print(f"\ncredits: {j.get('character_count')}/{j.get('character_limit')} used, tier {j.get('tier')}")


def fmt(t):
    h, rem = divmod(max(t, 0), 3600)
    m, s = divmod(rem, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:06.3f}"


def to_vtt(alignment):
    chars = alignment["characters"]
    starts = alignment["character_start_times_seconds"]
    ends = alignment["character_end_times_seconds"]
    words, cur, cs, ce = [], "", None, None
    for ch, s, e in zip(chars, starts, ends):
        if ch.isspace():
            if cur:
                words.append((cs, ce, cur))
            cur, cs = "", None
            continue
        if cs is None:
            cs = s
        cur += ch
        ce = e
    if cur:
        words.append((cs, ce, cur))
    # cues: break at sentence ends, pauses > 0.35s, or ~6 words
    cues, cue = [], []
    for i, w in enumerate(words):
        cue.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        pause = nxt and nxt[0] - w[1] > 0.35
        if not nxt or pause or w[2][-1] in ".?!" or len(cue) >= 6:
            cues.append(cue)
            cue = []
    out = ["WEBVTT", ""]
    for c in cues:
        out.append(f"{fmt(c[0][0])} --> {fmt(c[-1][1])}")
        out.append(" ".join(f"<{fmt(s)}>{w}" for s, _, w in c))
        out.append("")
    return "\n".join(out)


def cmd_gen(reel_id, only=None):
    voice = ENV.get("ELEVENLABS_VOICE_ID")
    if not voice:
        raise SystemExit("Set ELEVENLABS_VOICE_ID in content/reels/.env first (see: python tts_eleven.py voices)")
    beats = SPECS[reel_id]["beats"]
    proj = REELS / reel_id.replace("_", "-")
    out = proj / "assets/audio/vo"
    out.mkdir(parents=True, exist_ok=True)
    lines = [b["vo"] for b in beats]
    for i, b in enumerate(beats, 1):
        if not b["vo"] or (only and i != int(only)):
            continue
        if not only and (out / f"{i:02d}.mp3").exists() and (out / f"{i:02d}.vtt").exists():
            print(f"beat {i:02d} exists, skipped (pass the beat number to redo it)")
            continue
        prev = " ".join(x for x in lines[:i - 1] if x)[-400:]
        nxt = " ".join(x for x in lines[i:] if x)[:400]
        body = {"text": b["vo"], "model_id": ENV.get("ELEVENLABS_MODEL", "eleven_multilingual_v2"),
                "voice_settings": {"stability": 0.45, "similarity_boost": 0.8, "style": 0.25, "use_speaker_boost": True},
                "previous_text": prev, "next_text": nxt}
        r = requests.post(f"{API}/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128",
                          headers=HDR, json=body, timeout=180)
        if r.status_code != 200:
            fail(r)
        j = r.json()
        (out / f"{i:02d}.mp3").write_bytes(base64.b64decode(j["audio_base64"]))
        (out / f"{i:02d}.vtt").write_text(to_vtt(j["alignment"]), encoding="utf-8")
        print(f"beat {i:02d} {b['kind']:<7} {len(b['vo'])} chars -> {out.name}/{i:02d}.mp3")


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "voices":
        cmd_voices()
    elif len(sys.argv) >= 3 and sys.argv[1] == "gen":
        cmd_gen(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    else:
        print(__doc__)
