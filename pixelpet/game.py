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
    """calendar: {date: contributions}, the same numbers as the profile graph."""
    state["week"] = sum(n for d, n in calendar.items() if 0 <= (today - d).days < 7)
    state["streak"] = count_streak({d for d, n in calendar.items() if n}, today)
    state["mood"] = mood_for(state["week"], cfg)
    return refresh(state)

def update(state, events, cfg, now):
    seen = set(state["seen"])
    for e in events:
        if e["id"] not in seen:
            state["xp"] += XP.get(e["type"], 1)
    state["seen"] = ([e["id"] for e in events] + state["seen"])[:600]
    times = [parse(e["created_at"]).astimezone(now.tzinfo) for e in events]
    state["week"] = sum(now - t <= timedelta(days=7) for t in times)
    state["streak"] = count_streak({t.date() for t in times}, now.date())
    state["mood"] = mood_for(state["week"], cfg)
    return refresh(state)
