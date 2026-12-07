"""디스코드 대화를 읽어서 구글 시트(Apps Script 웹앱)로 보내는 스크립트.
GitHub Actions에서 하루 한 번 실행됩니다.
필요한 GitHub Secrets:
  DISCORD_TOKEN  - 디스코드 봇 토큰
  SHEET_WEBHOOK  - 구글 시트 Apps Script 웹앱 주소(키 포함)
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

API = "https://discord.com/api/v10"
KST = timezone(timedelta(hours=9))
TOKEN = os.environ["DISCORD_TOKEN"].strip()
WEBHOOK = os.environ["SHEET_WEBHOOK"].strip()
UA = "DiscordBot (https://github.com/alphalotus0514-rgb/jw-project, 1.0)"


def discord(path):
    for _ in range(6):
        req = urllib.request.Request(
            API + path, headers={"Authorization": "Bot " + TOKEN, "User-Agent": UA}
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")
            if e.code == 429:
                wait = json.loads(body).get("retry_after", 2)
                time.sleep(float(wait) + 0.5)
                continue
            raise RuntimeError(f"Discord {e.code} on {path.split('?')[0]}: {body[:200]}")
    raise RuntimeError("Discord rate limit")


def webhook(payload=None):
    data = None if payload is None else json.dumps(payload).encode()
    req = urllib.request.Request(
        WEBHOOK, data=data, headers={"Content-Type": "application/json"},
        method="POST" if data else "GET",
    )
    with urllib.request.urlopen(req, timeout=60) as r:  # follows Apps Script redirect
        return json.load(r)


def fetch_channel(ch_id, after):
    if not after:
        return discord(f"/channels/{ch_id}/messages?limit=100")
    out, cursor = [], after
    for _ in range(50):
        page = discord(f"/channels/{ch_id}/messages?limit=100&after={cursor}")
        if not page:
            break
        out += page
        cursor = max(page, key=lambda m: int(m["id"]))["id"]
        if len(page) < 100:
            break
    return out


def main():
    state = webhook().get("last", {})
    rows, last = [], {}
    for g in discord("/users/@me/guilds"):
        for ch in discord(f"/guilds/{g['id']}/channels"):
            if ch["type"] not in (0, 2, 5):
                continue
            try:
                msgs = fetch_channel(ch["id"], state.get(ch["id"]))
            except RuntimeError as e:
                print(f"skip #{ch['name']}: {e}")
                continue
            if not msgs:
                continue
            msgs.sort(key=lambda m: int(m["id"]))
            for m in msgs:
                if m["type"] not in (0, 19):
                    continue
                text = m.get("content") or "\n".join(
                    " ".join(x for x in (e.get("title"), e.get("description"), e.get("url")) if x)
                    for e in m.get("embeds", [])
                )
                author = m["author"]
                ts = datetime.fromisoformat(m["timestamp"]).astimezone(KST)
                rows.append([
                    ts.strftime("%Y-%m-%d %H:%M:%S"),
                    "#" + ch["name"],
                    (m.get("member") or {}).get("nick") or author.get("global_name") or author["username"],
                    text,
                    "\n".join(a["url"] for a in m.get("attachments", [])),
                    m["id"],
                ])
            last[ch["id"]] = msgs[-1]["id"]
            print(f"#{ch['name']}: {len(msgs)} messages")
    rows.sort(key=lambda r: r[0])
    res = webhook({"rows": rows, "last": last})
    print("sheet:", res)
    if not res.get("ok"):
        sys.exit(1)


if __name__ == "__main__":
    main()
