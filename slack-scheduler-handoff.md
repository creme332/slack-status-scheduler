# Slack Daily Status Scheduler — Project Handoff

## Goal

Build and ship a production-ready Python script the user runs each morning they are working. It schedules four Slack messages for that day via the Slack API. On days off, the user simply does not run it.

---

## Context

The user sends the following messages every workday to a specific Slack channel:

| Time  | Message           |
|-------|-------------------|
| 09:00 | `IN`              |
| 12:30 | `BREAK`           |
| 13:30 | `BACK FROM BREAK` |
| 17:30 | `OUT`             |

These need to be scheduled automatically after a single manual trigger each morning. Slack's built-in workflow automation was rejected because it runs on all weekdays without per-day opt-in control.

---

## Deliverables

### 1. Repository structure

```
slack-scheduler/
├── schedule_today.py     # main script — the user runs this each morning
├── .env.example          # template for secrets
├── .env                  # git-ignored, holds actual secrets
├── .gitignore
├── requirements.txt
├──  ..
└── README.md
```

### 2. `schedule_today.py` — reference implementation

A working version of this script already exists. Use it as the starting point:

```python
#!/usr/bin/env python3
"""
schedule_slack.py
-----------------
Run this once each morning you are working to schedule your 4 daily
Slack status messages for today.

Setup
-----
1. pip install slack_sdk
2. Set the two constants below: SLACK_TOKEN and CHANNEL_ID
3. Run:  python schedule_slack.py
   Or double-click it / add it to a desktop shortcut.
"""

import datetime
import sys
from zoneinfo import ZoneInfo   # Python 3.9+; use pytz if older

from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError

# ── Configuration ─────────────────────────────────────────────────────────────

SLACK_TOKEN = "xoxp-your-user-token-here"   # xoxp-… user token from api.slack.com
CHANNEL_ID  = "C0123456789"                 # right-click channel → Copy link → last segment
TIMEZONE    = "Europe/Paris"                # change to your local timezone

MESSAGES = [
    ("09:00", "IN"),
    ("12:30", "BREAK"),
    ("13:30", "BACK FROM BREAK"),
    ("17:30", "OUT"),
]

# ── Helpers ───────────────────────────────────────────────────────────────────

def build_timestamps(tz_name: str) -> list[tuple[int, str]]:
    tz    = ZoneInfo(tz_name)
    today = datetime.date.today()
    result = []
    for time_str, text in MESSAGES:
        hour, minute = map(int, time_str.split(":"))
        dt = datetime.datetime(today.year, today.month, today.day,
                               hour, minute, tzinfo=tz)
        result.append((int(dt.timestamp()), text, time_str))
    return result


def schedule_messages():
    now = datetime.datetime.now(ZoneInfo(TIMEZONE))
    client = WebClient(token=SLACK_TOKEN)
    scheduled = []
    skipped   = []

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


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    schedule_messages()
```

Migrate the hardcoded `SLACK_TOKEN`, `CHANNEL_ID`, and `TIMEZONE` constants to environment variables loaded from a `.env` file using `python-dotenv`.

---

## Technical Specification

### Language and runtime
- Python 3.9 or later (required for `zoneinfo`)
- Create a virtual environment maybe using uv

### Dependencies (`requirements.txt`)
```
slack_sdk
python-dotenv
```

### Environment variables (`.env`)
```
SLACK_TOKEN=xoxp-...
CHANNEL_ID=C0123456789
TIMEZONE= ...
```

### Slack API details
- Endpoint: `chat.scheduleMessage`
- Token type: **user token** (`xoxp-…`) so messages appear as sent by the user, not a bot
- Required OAuth scope: `chat:write`
- Messages can be scheduled up to 120 days in advance
- Timestamps must be Unix epoch integers in the future at call time

### Timezone handling
- The timezone of the user is UTC+04:00 Port Louis
- Use Python's built-in `zoneinfo.ZoneInfo` (Python 3.9+)
- All four message times are local times in the user's timezone
- Convert to UTC Unix timestamps before sending to the API

### Behavior
- On run, calculate timestamps for today's four messages
- Skip any message whose scheduled time is already in the past (user ran the script late)
- Print a confirmation line for each successfully scheduled message
- Exit with a non-zero code and a clear error message on any API failure

---

## Repo Setup Steps for the AI Agent

1. `git init`
2. Create the file structure listed above
3. Populate `schedule_today.py` using the reference implementation, migrating secrets to `.env`
4. Write `.env.example` with placeholder values and comments
5. Write `.gitignore` that excludes `.env`, `__pycache__`, and `.DS_Store`
6. Write `requirements.txt`
7. Write `README.md` covering:
   - Prerequisites (Python 3.9+, a Slack user token)
   - How to create the Slack app and get the token (api.slack.com/apps → OAuth & Permissions → add `chat:write` scope → install to workspace → copy `xoxp-…` token)
   - How to find the channel ID (right-click channel in Slack → Copy link → last path segment)
   - Setup steps
   - Daily usage: `python schedule_today.py`
   - Optional: how to create a desktop shortcut or shell alias for one-click triggering

---

## Out of Scope

- No web UI, no server, no daemon, no cron job
- No automatic daily scheduling — the user's morning run is the intentional opt-in
- No cancellation UI (Slack's own scheduled messages list can be used to delete if needed)
- No support for Python < 3.9
