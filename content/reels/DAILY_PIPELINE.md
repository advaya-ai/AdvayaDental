# Daily reel pipeline (@advaya__ai)

A scheduled Claude run follows this file once a day. It researches a topic, writes and builds one reel, and puts it in the Instagram queue. The Windows task "AdvayaAI Instagram Daily Post" publishes the oldest queued reel at 6:30 PM.

All paths are relative to `content/reels/`. Run commands from that folder.

## 0. Preflight (stop early if any fails)
- `python build/daily_reel.py next-id` → the number N for today's reel.
- Check that `specs/` has no spec dated today (look at `topics_log.md`). If today's reel already exists, stop and report "already made today".
- Count the files in `../../automations/instagram/queue/*.mp4`. If there are 5 or more, stop and report "queue full". Something is wrong with posting.

## 1. Research (about 15 minutes, web search)
Niche: an AI automation agency selling to small and local businesses (clinics, dental, salons, restaurants, trades, e-commerce). Topics include AI receptionists and voice AI, AI agents, missed-call text-back, booking, follow-up, reviews, lead response time, chatbots, and automation failures and wins.
- Search for news from the **last 7–14 days**: new studies, surveys, case studies, failures and big-brand AI moves. Search for "AI agents small business 2026", "voice AI survey", "AI customer service study", "AI automation fail" and similar, plus the platforms' trend and ad libraries where reachable.
- Pick ONE topic that:
  - is not in `topics_log.md`,
  - has a **real, citable number** from a named source you actually opened,
  - lets the reel end with a practical takeaway (a 3-step test, checklist or rule).
- Hook research: use what is working now for the niche. That means POV, negative or warning hooks, a "big number + twist", or a curiosity gap. The hook is on-screen text, at most 12 words, and specific.
- **Read `HOOK_PLAYBOOK.md` before writing the hook.** Draft three hooks: one N1, one reframe (H1/H2/H9) and one identity or result hook (H3/H5/H6). Pick the strongest. Don't use the same pattern code more than twice in a row (check the last 5 log rows). Never write first-person "I made / I scaled" claims; use a named third party or a study as the subject.
- **Score the hooks with the ig-reel skill** (installed in `../../.claude/skills/ig-reel`; formulas in its `hooks.json`; voice profile in `~/.claude/instagram/voice.md`). Put the three hook lines in a temp file, one per line, and run `python -I ../../.claude/skills/ig-reel/hookscore.py <file>`. Pick the top one if it scores 70 or more. If none reach 70, rewrite (more specific: a number or a name in the first 5 words, and address the owner). Keep the on-screen hook to **9 words or fewer**, because it is read in about 2 seconds. Set the hook beat's `hold` to 2.0–2.4. Note that the scorer kills weak hooks but cannot pick winners: its author measured AUC 0.56 between good hooks. Use judgement between two that both score 70+.
- If `~/.claude/instagram/swipe.md` exists (written by a manual `/ig-viral` research session), read it and prefer formulas it shows over-indexing. Do **not** browse or scrape Instagram in the unattended daily run.
- Never invent statistics, quotes or sources. If a number can't be verified, drop it.

## 2. Script → `specs/<N>_<slug>.json`
Use the structure **Hook → Lock-in → Body 1 → Rehook 1 → Body 2 → Rehook 2 → Payoff (value) → CTA**: exactly 8 beats with kinds `hook, lockin, body, rehook, body, rehook, payoff, cta`. Copy the shape of the REELS entries in `build/specs.py` (reel 101 is the reference). JSON shape:

```json
{"topic": "VOICE AI / FIELD TEST",
 "beats": [
  {"kind": "hook", "headline": "≤12 words", "tag": "LIVE CALL", "rows": [["!", "LABEL", "value", "warn"]], "vo": "", "hold": 2.2, "footer": ["LEFT", "RIGHT"]},
  {"kind": "lockin", "headline": "...", "tag": "...", "rows": [[...], [...]], "vo": "...", "footer": ["...", "..."]},
  {"kind": "rehook", "headline": "...", "tag": "", "rows": [], "vo": "same line as headline", "gap": 0.35},
  {"kind": "payoff", "headline": "The 3-xxx test", "rows": [["01", "..", "..", "blue"], ["02", ..], ["03", .., "ok"]], "vo": "One. ... Two. ... Three. ..."},
  {"kind": "cta", "headline": "Send this to ...", "tag": "ADVAYA AI", "rows": [["♥", "FOLLOW", "@advaya__ai", "blue"], ["✓", "...", "...", "ok"]], "vo": "... follow Advaya AI ...", "footer": ["@ADVAYA__AI", "HIT THE FOLLOW BUTTON"], "gap": 0.8}
 ]}
```

Rules, enforced by `check`:
- The hook is silent (`vo: ""`), with a headline of at most 14 words. Every other beat has vo.
- Each beat has 1–4 rows: [icon, LABEL, value, style], style one of plain|blue|warn|ok, value at most 42 characters. Headlines are at most 80 characters.
- Total VO is at most 1050 characters, which is about 60–65 s.
- The payoff VO says "One." "Two." "Three." so the rows animate on cue.
- The lock-in promises the payoff ("Stay for the … at the end"). Each rehook opens a new loop.
- Put the source in a body footer, e.g. `["SOURCE: UPFIRST 2026", "VOICE AI REPORT"]`. Label illustrative examples "ILLUSTRATIVE".

Caption → `specs/<N>_<slug>.caption.txt` (see `../../automations/instagram/queue/*.txt` for the style). Include:
- the hook line,
- 1–2 lines of context with the stat,
- "01 / 02 / 03" takeaways,
- `Source: …`,
- a follow line,
- **at most 5 hashtags** (Instagram's cap since Dec 2025; tags after the fifth don't count). `check` enforces it.

The first line is the hook and must be 125 characters or fewer, so it shows whole in the feed.

Then lint the caption and time the script with the ig-* tools. Fix every FAIL. Fix WARNs where it's sensible: a source link is fine even though it isn't clickable, and "no call to action" is a false alarm when the follow line is there.
```
python -I ../../.claude/skills/ig-caption/caption.py specs/<N>_<slug>.caption.txt --keywords "<2 search terms, e.g. AI receptionist,missed calls>"
python -I ../../.claude/skills/ig-human/detect.py specs/<N>_<slug>.caption.txt     # want HUMAN SCORE 60+; raise VOICE with contractions and "you"
```
For the VO script, write each beat's `vo` (the hook headline for beat 1) one per line to a temp file and run `python -I ../../.claude/skills/ig-reel/beats.py <file> --target 60 --wpm 190`. Split any single VO line that runs past ~6 s, and keep the loop: the CTA line should echo a word from the hook. Its "nothing concrete" flag doesn't count spelled-out numbers ("sixty-four"), so ignore it when the beat has a stat.

## 3. Build, check, render
```
python build/daily_reel.py check <id>     # fix every SPEC PROBLEM it lists, re-run until "spec ok"
python build/daily_reel.py build <id>     # ElevenLabs voice (Anant) + OpenFilm project
cd <N>-<slug> && openfilm look            # read the contact sheet; check each beat's frame
```
Check every beat's frame. Look for headline overflow, captions covering the card, empty frames and cut-off rows. Fix problems by shortening text in the spec, then `build` again. Voice for existing beats is cached; to regenerate one beat, run `python build/tts_eleven.py gen <id> <beat>`. Then:
```
python build/daily_reel.py render <id>    # ~4–5 min (strips OpenFilm's duplicate auto-caption track first)
python build/daily_reel.py sheet <id>     # 16-frame sheet; the red box is Instagram's safe area
python build/daily_reel.py queue <id>
```
Open `<N>-<slug>/<N>-<slug>.safe.jpg` and look at it before queueing. Headlines, cards, footers and captions must sit inside the red box. Only the small ADVAYA AI brand bar may sit above it. There must be exactly **one** caption line per frame. A second, faint line means OpenFilm re-added its auto-caption track: run `render` again. Stat values count up from 0 automatically (any number of 10 or more in a row value, except years). In the sheet they should land on the spec's final value.

## 4. Log and report
- Append a row to `topics_log.md`: id, date, topic, hook angle (start it with the playbook code and the hookscore, e.g. `H1 reframe, hook 83`), key stat and source.
- Final message: the topic, the hook, the source links, the reel length and the queue contents. Say plainly if any step failed.

## Don'ts
- Do not publish directly. The 6:30 PM task posts from the queue.
- Do not commit, push or change the scheduler, tokens or `.env` files.
- If ElevenLabs fails (quota or key), stop after writing the spec and caption, and report it.
