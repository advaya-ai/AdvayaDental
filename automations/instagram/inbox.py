"""Instagram DM inbox checker with keyword auto-replies for @advaya__ai.

    python inbox.py            # check new DMs; auto-reply if templates.json enabled=true
    python inbox.py --dry-run  # show what would be sent, send nothing

- Reads conversations via the Page token (ig.py).
- Only replies to the latest incoming message if it is newer than the last check
  and within Meta's 24-hour messaging window.
- Each template is sent at most once per conversation.
- Messages that match no template are appended to inbox/flagged.txt for a human.
State: inbox/state.json   Log: inbox/log.txt
"""
import datetime as dt
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ig  # noqa: E402

BOX = HERE / "inbox"
STATE = BOX / "state.json"
LOG = BOX / "log.txt"
FLAGGED = BOX / "flagged.txt"
TEMPLATES = HERE / "templates.json"


def log(msg, path=LOG):
    BOX.mkdir(exist_ok=True)
    line = f"{dt.datetime.now():%Y-%m-%d %H:%M:%S}  {msg}"
    print(line)
    with path.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def load_state():
    if STATE.exists():
        return json.loads(STATE.read_text(encoding="utf-8"))
    return {"seen": {}, "sent": {}}


def match(text, templates):
    t = (text or "").lower()
    for tpl in templates:
        for kw in tpl["keywords"]:
            if re.search(r"(?<!\w)" + re.escape(kw.lower()) + r"(?!\w)", t):
                return tpl
    return None


def parse_time(s):
    return dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%S%z")


def main():
    dry = "--dry-run" in sys.argv
    cfg = json.loads(TEMPLATES.read_text(encoding="utf-8"))
    send_enabled = cfg.get("enabled") and not dry
    state = load_state()
    tok = ig.page_token()
    me = ig.ENV["IG_USER_ID"]
    now = dt.datetime.now(dt.timezone.utc)

    convs = ig.api("GET", f"{ig.ENV['FB_PAGE_ID']}/conversations", tok, platform="instagram",
                   fields="id,updated_time,messages.limit(5){id,from,message,created_time}",
                   limit=25).get("data", [])
    new_count = 0
    for c in convs:
        msgs = c.get("messages", {}).get("data", [])
        incoming = [m for m in msgs if m.get("from", {}).get("id") != me]
        if not incoming:
            continue
        last = incoming[0]  # newest first
        if state["seen"].get(c["id"]) == last["id"]:
            continue
        new_count += 1
        who = last["from"].get("username") or last["from"].get("id")
        text = last.get("message") or "[attachment]"
        tpl = match(text, cfg["templates"])
        age_h = (now - parse_time(last["created_time"])).total_seconds() / 3600
        sent_for_conv = state["sent"].setdefault(c["id"], [])

        if tpl and tpl["name"] not in sent_for_conv and age_h < 24:
            if send_enabled:
                ig.cmd_reply(last["from"]["id"], tpl["reply"])
                sent_for_conv.append(tpl["name"])
                log(f"REPLIED [{tpl['name']}] to @{who}: {text[:80]!r}")
            else:
                log(f"WOULD REPLY [{tpl['name']}] to @{who}: {text[:80]!r}")
        else:
            reason = "no template match" if not tpl else ("template already sent" if tpl["name"] in sent_for_conv else "outside 24h window")
            log(f"FLAG @{who} ({reason}): {text}", FLAGGED)
        if not dry:
            state["seen"][c["id"]] = last["id"]

    if not dry:
        BOX.mkdir(exist_ok=True)
        STATE.write_text(json.dumps(state, indent=1), encoding="utf-8")
    print(f"checked {len(convs)} conversations, {new_count} new incoming; sending {'ON' if send_enabled else 'OFF'}")


if __name__ == "__main__":
    main()
