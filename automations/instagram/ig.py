"""Instagram Graph API helper for @advaya__ai.

Reads credentials from automations/instagram/.env. Never prints tokens.

Usage:
    python ig.py check                 # verify token, derive non-expiring Page token
    python ig.py posts [n]             # list recent posts
    python ig.py publish <image_url> <caption>
    python ig.py reel <video_path> <caption>   # upload local video as Reel
    python ig.py conversations         # list recent DM threads
    python ig.py messages <conv_id>    # show messages in a thread
    python ig.py reply <igsid> <text>  # send a DM reply (24h window rule applies)
"""
import json
import mimetypes
import sys
import time
from pathlib import Path

import requests

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

HERE = Path(__file__).resolve().parent
ENV_PATH = HERE / ".env"
GRAPH = "https://graph.facebook.com"


def load_env():
    env = {}
    for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip()
    return env


def save_env_value(key, value):
    lines = ENV_PATH.read_text(encoding="utf-8").splitlines()
    out, done = [], False
    for line in lines:
        if line.split("=", 1)[0].strip() == key:
            out.append(f"{key}={value}")
            done = True
        else:
            out.append(line)
    if not done:
        out.append(f"{key}={value}")
    ENV_PATH.write_text("\n".join(out) + "\n", encoding="utf-8")


ENV = load_env()
VER = ENV.get("GRAPH_VERSION", "v21.0")


def api(method, path, token, **params):
    params["access_token"] = token
    url = f"{GRAPH}/{VER}/{path}"
    r = requests.request(method, url, params=params if method == "GET" else None,
                         data=params if method != "GET" else None, timeout=60)
    data = r.json()
    if "error" in data:
        err = data["error"]
        raise SystemExit(f"Graph error {err.get('code')}: {err.get('message')}")
    return data


def page_token():
    tok = ENV.get("FB_PAGE_TOKEN")
    if tok:
        return tok
    user = ENV.get("META_USER_TOKEN")
    if not user:
        raise SystemExit("META_USER_TOKEN is empty in .env - paste the extended token first.")
    acc = api("GET", "me/accounts", user, fields="id,name,access_token")
    page = next((p for p in acc.get("data", []) if p["id"] == ENV["FB_PAGE_ID"]), None)
    if not page:
        raise SystemExit("Page not found for this token.")
    save_env_value("FB_PAGE_TOKEN", page["access_token"])
    ENV["FB_PAGE_TOKEN"] = page["access_token"]
    return page["access_token"]


def cmd_check():
    tok = page_token()
    dbg = api("GET", "debug_token", tok, input_token=tok)["data"]
    exp = dbg.get("expires_at", 0)
    print("valid:", dbg.get("is_valid"))
    print("type:", dbg.get("type"))
    print("expires:", "never" if not exp else time.strftime("%Y-%m-%d %H:%M", time.localtime(exp)))
    print("scopes:", ", ".join(dbg.get("scopes", [])))
    me = api("GET", ENV["IG_USER_ID"], tok, fields="username,followers_count,media_count")
    print("instagram:", json.dumps(me))


def cmd_posts(n="5"):
    tok = page_token()
    d = api("GET", f"{ENV['IG_USER_ID']}/media", tok,
            fields="id,caption,media_type,timestamp,permalink,like_count,comments_count", limit=n)
    for m in d.get("data", []):
        cap = (m.get("caption") or "").replace("\n", " ")[:80]
        print(f"{m['timestamp']}  {m['media_type']:<14} likes={m.get('like_count')} comments={m.get('comments_count')}  {m['permalink']}  {cap}")


def cmd_publish(image_url, caption):
    tok = page_token()
    c = api("POST", f"{ENV['IG_USER_ID']}/media", tok, image_url=image_url, caption=caption)
    cid = c["id"]
    for _ in range(30):
        st = api("GET", cid, tok, fields="status_code")["status_code"]
        if st == "FINISHED":
            break
        if st == "ERROR":
            raise SystemExit("Media container failed to process.")
        time.sleep(2)
    p = api("POST", f"{ENV['IG_USER_ID']}/media_publish", tok, creation_id=cid)
    link = api("GET", p["id"], tok, fields="permalink")["permalink"]
    print("published:", link)


def wait_container(cid, tok, tries=90, delay=5):
    for _ in range(tries):
        d = api("GET", cid, tok, fields="status_code,status")
        st = d.get("status_code")
        if st == "FINISHED":
            return
        if st == "ERROR":
            raise SystemExit(f"Media processing failed: {d.get('status')}")
        time.sleep(delay)
    raise SystemExit("Timed out waiting for media processing.")


def temp_public_url(path):
    """Host a local file temporarily (tmpfiles.org, auto-deletes after ~60 min) so Instagram
    can fetch it. Meta's resumable rupload endpoint rejects this app, so video_url is used."""
    with open(path, "rb") as f:
        r = requests.post("https://tmpfiles.org/api/v1/upload",
                          files={"file": (Path(path).name, f, mimetypes.guess_type(path)[0] or "application/octet-stream")}, timeout=600)
    try:
        page = r.json()["data"]["url"]
    except Exception:
        raise SystemExit(f"Temp hosting failed: HTTP {r.status_code} {r.text[:200]}")
    # The share page embeds a tokenized direct link (tmpfiles.org/dl/<token>/<id>/<name>)
    page = page.replace("http://", "https://")
    html = requests.get(page, timeout=60).text
    import re
    m = re.search(r'https://tmpfiles\.org/dl/[^"\'\s<>]+', html)
    if not m:
        raise SystemExit("Could not find tmpfiles direct link.")
    direct = m.group(0)
    head = requests.get(direct, stream=True, timeout=60)
    if not head.headers.get("content-type", "").startswith(("video/", "image/")):
        raise SystemExit(f"tmpfiles link not serving media: {head.headers.get('content-type')}")
    head.close()
    return direct


def cmd_reel(video, caption, share_to_feed="true"):
    """Publish a Reel from a local file path or a public https URL."""
    tok = page_token()
    if video.startswith("https://"):
        url = video
    else:
        if not Path(video).is_file():
            raise SystemExit(f"File not found: {video}")
        url = temp_public_url(video)
        print("temp-hosted on tmpfiles.org for Instagram fetch (~60 min)")
    c = api("POST", f"{ENV['IG_USER_ID']}/media", tok, media_type="REELS",
            video_url=url, caption=caption, share_to_feed=share_to_feed)
    cid = c["id"]
    print("container created, processing...")
    wait_container(cid, tok)
    p = api("POST", f"{ENV['IG_USER_ID']}/media_publish", tok, creation_id=cid)
    link = api("GET", p["id"], tok, fields="permalink")["permalink"]
    print("published reel:", link)


def cmd_conversations():
    tok = page_token()
    d = api("GET", f"{ENV['FB_PAGE_ID']}/conversations", tok, platform="instagram",
            fields="id,updated_time,participants", limit=20)
    for c in d.get("data", []):
        who = [p.get("username") or p.get("name") for p in c.get("participants", {}).get("data", [])]
        print(c["updated_time"], c["id"], who)


def cmd_messages(conv_id):
    tok = page_token()
    d = api("GET", conv_id, tok, fields="messages.limit(20){from,message,created_time}")
    for m in reversed(d.get("messages", {}).get("data", [])):
        frm = m.get("from", {})
        print(m["created_time"], frm.get("username") or frm.get("id"), ":", m.get("message"))


def cmd_reply(igsid, text):
    tok = page_token()
    r = requests.post(f"{GRAPH}/{VER}/{ENV['FB_PAGE_ID']}/messages",
                      params={"access_token": tok},
                      json={"recipient": {"id": igsid}, "message": {"text": text}}, timeout=60).json()
    if "error" in r:
        raise SystemExit(f"Graph error {r['error'].get('code')}: {r['error'].get('message')}")
    print("sent:", r.get("message_id"))


if __name__ == "__main__":
    cmds = {"check": cmd_check, "posts": cmd_posts, "publish": cmd_publish, "reel": cmd_reel,
            "conversations": cmd_conversations, "messages": cmd_messages, "reply": cmd_reply}
    if len(sys.argv) < 2 or sys.argv[1] not in cmds:
        print(__doc__)
        sys.exit(1)
    cmds[sys.argv[1]](*sys.argv[2:])
