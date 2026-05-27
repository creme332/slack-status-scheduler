#!/usr/bin/env python3
"""
cancel_today.py
---------------
Cancel every scheduled message in the configured Slack channel.

Run this if you scheduled the day twice by accident, or if your plans
changed and you need to clear the queue.
"""

import os
import sys

from dotenv import load_dotenv
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError

load_dotenv()

SLACK_TOKEN = os.environ.get("SLACK_TOKEN")
CHANNEL_ID = os.environ.get("CHANNEL_ID")

if not SLACK_TOKEN or not CHANNEL_ID:
    print("[ERROR] SLACK_TOKEN and CHANNEL_ID must be set in .env")
    sys.exit(1)

client = WebClient(token=SLACK_TOKEN)

resp = client.chat_scheduledMessages_list(channel=CHANNEL_ID)
msgs = resp.get("scheduled_messages", [])

if not msgs:
    print("No scheduled messages to cancel.")
    sys.exit(0)

print(f"Cancelling {len(msgs)} scheduled message(s) in channel {CHANNEL_ID}:")
failed = 0
for m in msgs:
    try:
        client.chat_deleteScheduledMessage(
            channel=m["channel_id"],
            scheduled_message_id=m["id"],
        )
        print(f"  cancelled {m['id']}  text={m['text']!r}")
    except SlackApiError as e:
        failed += 1
        print(f"  [ERROR] {m['id']}: {e.response['error']}")

if failed:
    sys.exit(1)
print("\nDone.")
