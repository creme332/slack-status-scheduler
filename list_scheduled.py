#!/usr/bin/env python3
"""Debug helper: list scheduled messages and identify the token's user."""
import datetime
import os
from zoneinfo import ZoneInfo

from dotenv import load_dotenv
from slack_sdk import WebClient

from config import load_config

load_dotenv()
timezone, _ = load_config()
tz = ZoneInfo(timezone)
client = WebClient(token=os.environ["SLACK_TOKEN"])

auth = client.auth_test()
print(f"Token identity: user={auth['user']} (id={auth['user_id']}), team={auth['team']}")
print(f"Times shown in {tz.key}\n")

resp = client.chat_scheduledMessages_list()
msgs = sorted(resp.get("scheduled_messages", []), key=lambda m: m["post_at"])
print(f"{len(msgs)} scheduled message(s):")
for m in msgs:
    local = datetime.datetime.fromtimestamp(m["post_at"], tz).strftime("%Y-%m-%d %H:%M")
    print(f"  id={m['id']}  channel={m['channel_id']}  post_at={local}  text={m['text']!r}")
