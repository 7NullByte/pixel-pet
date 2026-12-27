from datetime import datetime, timedelta

XP = {"PushEvent": 10, "PullRequestEvent": 25, "IssuesEvent": 8, "PullRequestReviewEvent": 15,
      "ReleaseEvent": 40, "CreateEvent": 5, "IssueCommentEvent": 3}
STAGES = [(1, "egg"), (2, "baby"), (5, "adult"), (10, "legend")]
def new_state():
    return {"xp": 0, "level": 1, "stage": "egg", "mood": "ok", "week": 0, "streak": 0,
            "seen": []}

def parse(ts):
    return datetime.fromisoformat(ts.replace("Z", "+00:00"))

def refresh(state):
    state["level"] = 1 + int((state["xp"] / 50) ** 0.5)
    state["stage"] = [name for lvl, name in STAGES if state["level"] >= lvl][-1]
    return state

def count_streak(days, today):
    day = today if today in days else today - timedelta(days=1)
    streak = 0
    while day in days:
        streak, day = streak + 1, day - timedelta(days=1)
    return streak

def mood_for(week, cfg):
    return next((m for m, need in sorted(cfg["mood_thresholds"].items(), key=lambda x: -x[1]) if week >= need), "sleep")

def use_calendar(state, calendar, cfg, today):
    state["week"] = sum(n for d, n in calendar.items() if 0 <= (today - d).days < 7)
    state["streak"] = count_streak({d for d, n in calendar.items() if n}, today)
    state["mood"] = mood_for(state["week"], cfg)
    return refresh(state)

def update(state, events, cfg, now):
    """Apply a GitHub event batch once, ignoring malformed and future events."""
    known = state.get("seen", [])
    known = [value for value in known if isinstance(value, (str, int))] if isinstance(known, list) else []
    seen = {str(value) for value in known}
    batch_ids = set()
    times = []
    new_ids = []

    for event in events:
        if not isinstance(event, dict):
            continue
        event_id = event.get("id")
        if not isinstance(event_id, (str, int)) or not str(event_id):
            continue
        event_id = str(event_id)
        if event_id in batch_ids:
            continue
        batch_ids.add(event_id)

        try:
            created = parse(event["created_at"]).astimezone(now.tzinfo)
        except (KeyError, TypeError, ValueError, AttributeError):
            continue
        # A future-dated event must not inflate activity or grant XP.
        if created > now:
            continue

        times.append(created)
        if event_id not in seen:
            state["xp"] += XP.get(event.get("type"), 1)
            new_ids.append(event_id)

    state["seen"] = (new_ids + [str(value) for value in known if str(value) not in new_ids])[:600]
    state["week"] = sum(t >= now - timedelta(days=7) for t in times)
    state["streak"] = count_streak({t.date() for t in times}, now.date())
    state["mood"] = mood_for(state["week"], cfg)
    return refresh(state)
