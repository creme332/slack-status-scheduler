#!/usr/bin/env python3
"""Debug helper: list scheduled messages and identify the token's user."""
import os
from dotenv import load_dotenv
from slack_sdk import WebClient

load_dotenv()
client = WebClient(token=os.environ["SLACK_TOKEN"])

auth = client.auth_test()
print(f"Token identity: user={auth['user']} (id={auth['user_id']}), team={auth['team']}")
print()

resp = client.chat_scheduledMessages_list()
msgs = resp.get("scheduled_messages", [])
print(f"{len(msgs)} scheduled message(s):")
for m in msgs:
    print(f"  id={m['id']}  channel={m['channel_id']}  post_at={m['post_at']}  text={m['text']!r}")
