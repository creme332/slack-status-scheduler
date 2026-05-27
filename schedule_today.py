#!/usr/bin/env python3
"""
schedule_today.py
-----------------
Run this once each morning you are working to schedule your 4 daily
Slack status messages for today.
"""

import datetime
import os
import sys
from zoneinfo import ZoneInfo

from dotenv import load_dotenv
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError

load_dotenv()

SLACK_TOKEN = os.environ.get("SLACK_TOKEN")
CHANNEL_ID = os.environ.get("CHANNEL_ID")
TIMEZONE = os.environ.get("TIMEZONE")

MESSAGES = [
    ("10:48", "`IN`"),
    ("12:30", "`BREAK`"),
    ("13:30", "`BACK FROM BREAK`"),
    ("17:30", "`OUT`"),
]


def build_timestamps(tz_name: str) -> list[tuple[int, str, str]]:
    tz = ZoneInfo(tz_name)
    today = datetime.date.today()
    result = []
    for time_str, text in MESSAGES:
        hour, minute = map(int, time_str.split(":"))
        dt = datetime.datetime(today.year, today.month, today.day,
                               hour, minute, tzinfo=tz)
        result.append((int(dt.timestamp()), text, time_str))
    return result


def schedule_messages():
    missing = [name for name, val in
               (("SLACK_TOKEN", SLACK_TOKEN), ("CHANNEL_ID", CHANNEL_ID), ("TIMEZONE", TIMEZONE))
               if not val]
    if missing:
        print(f"[ERROR] Missing environment variables: {', '.join(missing)}")
        print("Copy .env.example to .env and fill in the values.")
        sys.exit(1)

    now = datetime.datetime.now(ZoneInfo(TIMEZONE))
    client = WebClient(token=SLACK_TOKEN)
    scheduled = []
    skipped = []

    for ts, text, label in build_timestamps(TIMEZONE):
        if ts <= now.timestamp():
            skipped.append(label)
            continue
        try:
            resp = client.chat_scheduleMessage(
                channel=CHANNEL_ID,
                text=text,
                post_at=ts,
            )
            scheduled.append((label, resp["scheduled_message_id"]))
        except SlackApiError as e:
            print(f"[ERROR] Could not schedule {label!r}: {e.response['error']}")
            sys.exit(1)

    if skipped:
        print(f"Skipped (already past): {', '.join(skipped)}")

    if not scheduled:
        print("Nothing was scheduled (all times are in the past).")
        return

    print(f"Scheduled {len(scheduled)} message(s) for today ({now.strftime('%A %d %B %Y')}):")
    for label, msg_id in scheduled:
        print(f"  {label}  ->  id={msg_id}")
    print("\nDone. Have a good day.")


if __name__ == "__main__":
    schedule_messages()
