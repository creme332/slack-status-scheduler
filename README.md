# Slack Daily Status Scheduler

A small Python script that schedules four Slack status messages for the current day:

| Time  | Message           |
|-------|-------------------|
| 09:00 | `IN`              |
| 12:30 | `BREAK`           |
| 13:30 | `BACK FROM BREAK` |
| 17:30 | `OUT`             |

Run it once each morning you are working. On days off, do not run it.

The times, messages, and timezone above are the defaults; edit `schedule.toml`
to change them (see [Configuring the schedule](#configuring-the-schedule)).

---

## Prerequisites

- Python 3.9 or later (required for `zoneinfo`)
- A Slack **user token** (`xoxp-…`) with the `chat:write` scope

### Creating the Slack app and getting the token

1. Go to <https://api.slack.com/apps> and click **Create New App** → **From scratch**.
2. Name it (e.g. `Daily Status Scheduler`) and pick your workspace.
3. In the sidebar, open **OAuth & Permissions**.
4. Under **User Token Scopes**, add `chat:write`.
5. Click **Install to Workspace** at the top of the same page and approve.
6. Copy the **User OAuth Token** (starts with `xoxp-…`). This is your `SLACK_TOKEN`.

### Finding the channel ID

In Slack: right-click the target channel → **Copy link**. The last path segment of the URL is the channel ID (e.g. `C0123456789`).

---

## Setup

```bash
git clone <this-repo> slack-scheduler
cd slack-scheduler

# create a virtual environment (uv shown; venv works too)
uv venv
source .venv/bin/activate

# install dependencies
uv pip install -r requirements.txt

# configure secrets
cp .env.example .env
# then edit .env with your real SLACK_TOKEN and CHANNEL_ID
```

`.env` is git-ignored. Never commit it.

---

## Configuring the schedule

The timezone, times, and messages live in `schedule.toml` — no code changes
needed to adjust them:

```toml
timezone = "Indian/Mauritius"

[[messages]]
time = "09:00"
text = "`IN`"

[[messages]]
time = "12:30"
text = "`BREAK`"
```

- `timezone` is an IANA name (e.g. `Indian/Mauritius`, `Europe/London`); all
  times are interpreted in it.
- Each `[[messages]]` block is one status update. `time` is 24h `"HH:MM"`,
  `text` is the Slack message (backticks render as inline code).
- Add, remove, or reorder blocks freely — each is scheduled by its own time,
  so order in the file doesn't matter.

### Time jitter (optional)

By default messages are scheduled at exactly the configured times. To make them
look less robotic, set `jitter_minutes` to shift each time by a random amount in
`[-jitter_minutes, +jitter_minutes]`:

```toml
jitter_minutes = 5   # 0 (default) = off; e.g. 09:00 lands anywhere 08:55–09:05
```

The jitter is re-rolled each run, and the script's output shows the actual
(jittered) times it scheduled.

---

## Daily usage

```bash
python schedule_today.py
```

Output:

```
Scheduled 4 message(s) for today (Wednesday 27 May 2026):
  09:00  ->  id=Q0123456789
  12:30  ->  id=Q0123456790
  13:30  ->  id=Q0123456791
  17:30  ->  id=Q0123456792

Done. Have a good day.
```

If you run it after some of the times have passed, those are skipped:

```
Skipped (already past): 09:00
Scheduled 3 message(s) for today ...
```

---

## Listing scheduled messages

To see what's currently queued in Slack (useful for debugging when the UI doesn't show what you expect):

```bash
python list_scheduled.py
```

Prints the token's identity (so you can confirm the messages are scheduled under the right user) and every scheduled message with its id, channel, post time, and text.

---

## Cancelling scheduled messages

If you ran the script twice by accident or your plans change, clear the queue:

```bash
python cancel_today.py
```

This deletes **every** scheduled message in the configured `CHANNEL_ID` sent under your token — not just today's. Since `CHANNEL_ID` is your status channel that's usually what you want, but be aware if you also schedule unrelated messages there manually.

You can also cancel individually from Slack: click your avatar → **Drafts & sent** → **Scheduled** → hover a message → delete.

---

## One-click triggering (optional)

### Shell alias

Add to `~/.zshrc` or `~/.bashrc`:

```bash
alias slack-day='cd ~/repos/slack-schedule && .venv/bin/python schedule_today.py'
```
---

## Notes

- Token type is a **user token** (`xoxp-…`) so messages appear as sent by you, not a bot.
- Slack accepts scheduled times up to 120 days in the future.
- Timestamps are computed in the timezone set in `schedule.toml` and converted to Unix epoch before sending.
