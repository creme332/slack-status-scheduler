#!/usr/bin/env python3
"""
schedule_today.py
-----------------
Run this once each morning you are working to schedule your 4 daily
Slack status messages for today.
"""

import datetime
import os
import random
import sys
from zoneinfo import ZoneInfo

from dotenv import load_dotenv
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError

from config import load_config

load_dotenv()

SLACK_TOKEN = os.environ.get("SLACK_TOKEN")
CHANNEL_ID = os.environ.get("CHANNEL_ID")

CONFIG = load_config()


def build_timestamps(tz_name: str, messages: list[tuple[str, str]],
                     jitter_minutes: int = 0) -> list[tuple[int, str, str]]:
    tz = ZoneInfo(tz_name)
    today = datetime.date.today()
    result = []
    for time_str, text in messages:
        hour, minute = map(int, time_str.split(":"))
        dt = datetime.datetime(today.year, today.month, today.day,
                               hour, minute, tzinfo=tz)
        if jitter_minutes:
            offset = random.randint(-jitter_minutes * 60, jitter_minutes * 60)
            dt += datetime.timedelta(seconds=offset)
        # Label reflects the actual (jittered) time so the output is truthful.
        result.append((int(dt.timestamp()), text, dt.strftime("%H:%M")))
    return result


def schedule_messages():
    missing = [name for name, val in
               (("SLACK_TOKEN", SLACK_TOKEN), ("CHANNEL_ID", CHANNEL_ID))
               if not val]
    if missing:
        print(f"[ERROR] Missing environment variables: {', '.join(missing)}")
        print("Copy .env.example to .env and fill in the values.")
        sys.exit(1)

    now = datetime.datetime.now(ZoneInfo(CONFIG.timezone))
    client = WebClient(token=SLACK_TOKEN)
    scheduled = []
    skipped = []

    for ts, text, label in build_timestamps(CONFIG.timezone, CONFIG.messages,
                                            CONFIG.jitter_minutes):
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
