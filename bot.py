"""Morning Message Bot — posts the daily Market Wave messages to Discord.

Runs once and exits (no always-on server needed). Scheduled by GitHub Actions.

Two ways to post (set ONE in GitHub Secrets):
  A) DISCORD_WEBHOOK_URL                 — simplest, no bot token needed
  B) DISCORD_BOT_TOKEN + DISCORD_CHANNEL_ID — reuses your existing "Morning Message Bot" identity

Env set by the workflow:
  SLOT=HH:MM which time slot this run is for (e.g. 07:00 or 08:05)
Optional env:
  FORCE=1    post now, skip the time / weekday check (for testing)
             (with SLOT=all, sends every enabled message)
  DRY_RUN=1  print what would be sent, send nothing
"""
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

TZ = ZoneInfo("America/Chicago")
HERE = Path(__file__).parent


def should_post_now(slot: str) -> bool:
    """GitHub fires each slot twice (one UTC hour apart, for daylight saving).
    Only the run whose Central-time hour matches the slot's hour posts."""
    now = datetime.now(TZ)
    print(f"Central time now: {now:%a %Y-%m-%d %H:%M}  slot: {slot}")
    return now.weekday() < 5 and now.hour == int(slot.split(":")[0])


def apply_mentions(text: str, mentions: dict) -> str:
    for name, id_ in mentions.items():
        if not id_:
            continue
        tag = f"<#{id_}>" if name.startswith("#") else f"<@{id_}>"
        text = re.sub(re.escape(name) + r"(?![\w-])", tag, text)
    return text


def send(url: str, payload: dict, headers: dict) -> None:
    body = json.dumps(payload).encode()
    for attempt in range(3):
        req = urllib.request.Request(url, data=body, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                print(f"  sent (HTTP {r.status})")
                return
        except urllib.error.HTTPError as e:
            if e.code == 429:  # rate limited
                wait = float(json.loads(e.read() or b"{}").get("retry_after", 2))
                print(f"  rate limited, waiting {wait}s")
                time.sleep(wait)
                continue
            print(f"  ERROR HTTP {e.code}: {e.read().decode(errors='replace')}")
            raise
    raise RuntimeError("Gave up after 3 attempts")


def main() -> int:
    force = os.getenv("FORCE") == "1"
    dry = os.getenv("DRY_RUN") == "1"

    slot = os.getenv("SLOT", "all")

    if not force and (slot == "all" or not should_post_now(slot)):
        print("Not the scheduled time on a weekday in Central time — skipping.")
        return 0

    cfg = json.loads((HERE / "messages.json").read_text(encoding="utf-8"))
    mentions = cfg.get("mentions", {})
    messages = [
        m for m in cfg["messages"]
        if m.get("enabled", True) and (slot == "all" or m["time"] == slot)
    ]
    if not messages:
        print(f"No enabled messages for slot {slot}.")
        return 0
    headers = {
        "Content-Type": "application/json",
        "User-Agent": "MorningMessageBot (https://github.com, 1.0)",
    }

    webhook = os.getenv("DISCORD_WEBHOOK_URL")
    token = os.getenv("DISCORD_BOT_TOKEN")
    channel = os.getenv("DISCORD_CHANNEL_ID")

    if webhook:
        url = webhook
    elif token and channel:
        url = f"https://discord.com/api/v10/channels/{channel}/messages"
        headers["Authorization"] = f"Bot {token}"
    elif dry:
        url = "(dry run)"
    else:
        print("Missing secrets: set DISCORD_WEBHOOK_URL, or DISCORD_BOT_TOKEN + DISCORD_CHANNEL_ID")
        return 1

    for i, msg in enumerate(messages, 1):
        raw = json.dumps({k: v for k, v in msg.items() if k not in ("time", "enabled")},
                         ensure_ascii=False)
        msg = json.loads(apply_mentions(raw, mentions))
        if not msg.get("content"):
            msg.pop("content", None)
        msg["allowed_mentions"] = {"parse": ["everyone", "users"]}  # lets @everyone / @user ping
        print(f"Message {i}: {msg['embeds'][0]['title']}")
        if dry:
            print(json.dumps(msg, indent=2, ensure_ascii=False))
            continue
        send(url, msg, headers)
        time.sleep(1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
