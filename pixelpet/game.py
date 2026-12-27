from datetime import datetime, timedelta

XP = {"PushEvent": 10, "PullRequestEvent": 25, "IssuesEvent": 8, "PullRequestReviewEvent": 15,
      "ReleaseEvent": 40, "CreateEvent": 5, "IssueCommentEvent": 3}
STAGES = [(1, "egg"), (2, "baby"), (5, "adult"), (10, "legend")]
ACHIEVEMENTS = {
    "hatched": lambda s: s["level"] >= 2,
    "streak7": lambda s: s["streak"] >= 7,
    "streak30": lambda s: s["streak"] >= 30,
    "xp1000": lambda s: s["xp"] >= 1000,
    "releaser": lambda s: s["releases"] >= 1,
    "night": lambda s: s.get("night", 0) >= 10,
    "weekend": lambda s: s.get("weekend", 0) >= 20,
    "explorer": lambda s: s.get("repos", 0) >= 5,
}

def new_state():
    return {"xp": 0, "level": 1, "stage": "egg", "mood": "ok", "week": 0, "streak": 0,
            "releases": 0, "seen": [], "achievements": []}

def parse(ts):
    return datetime.fromisoformat(ts.replace("Z", "+00:00"))

def refresh(state):
    state["level"] = 1 + int((state["xp"] / 50) ** 0.5)
    state["stage"] = [name for lvl, name in STAGES if state["level"] >= lvl][-1]
    for key, check in ACHIEVEMENTS.items():
        if key not in state["achievements"] and check(state):
            state["achievements"].append(key)
    return state

def update(state, events, cfg, now):
    seen = set(state["seen"])
    for e in events:
        if e["id"] not in seen:
            state["xp"] += XP.get(e["type"], 1)
            state["releases"] += e["type"] == "ReleaseEvent"
    state["seen"] = ([e["id"] for e in events] + state["seen"])[:600]
    times = [parse(e["created_at"]) for e in events]
    state["week"] = sum(now - t <= timedelta(days=7) for t in times)
    days, day, streak = {t.date() for t in times}, now.date(), 0
    if day not in days:
        day -= timedelta(days=1)
    while day in days:
        streak, day = streak + 1, day - timedelta(days=1)
    state["streak"] = streak
    state["night"] = sum(t.hour < 5 for t in times)
    state["weekend"] = sum(t.weekday() >= 5 for t in times)
    state["repos"] = len({e["repo"]["name"] for e in events if "repo" in e})
    state["mood"] = next((m for m, need in sorted(cfg["mood_thresholds"].items(), key=lambda x: -x[1])
                          if state["week"] >= need), "sleep")
    return refresh(state)
