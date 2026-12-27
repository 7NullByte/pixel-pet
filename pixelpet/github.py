import json, os, urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from .cache import cached

@cached(600)
def fetch_events(user, pages=3):
    path = user if "/" in user else f"users/{user}"
    tail = "/public" if path.startswith("users/") else ""

    def get(page):
        req = urllib.request.Request(
            f"https://api.github.com/{path}/events{tail}?per_page=100&page={page}",
            headers={"User-Agent": "pixel-pet", "Accept": "application/vnd.github+json"})
        if os.environ.get("GITHUB_TOKEN"):
            req.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)

    # with a token the rate limit is high, so ask for all pages at once
    if os.environ.get("GITHUB_TOKEN"):
        with ThreadPoolExecutor(pages) as pool:
            return [event for batch in pool.map(get, range(1, pages + 1)) for event in batch]
    events = []
    for page in range(1, pages + 1):
        batch = get(page)
        events += batch
        if len(batch) < 100:
            break
    return events

LANGUAGES = {"Python": "frog", "JavaScript": "fox", "TypeScript": "cat", "Rust": "bear", "Go": "hamster",
             "Java": "dog", "C": "robot", "C++": "dragon", "C#": "unicorn", "PHP": "koala", "Ruby": "pig",
             "Swift": "rabbit", "Kotlin": "lion", "HTML": "panda", "CSS": "blob", "Lua": "owl", "Shell": "penguin",
             "Dart": "octopus", "Scala": "monkey", "R": "duck", "Elixir": "bee", "Haskell": "turtle", "Dockerfile": "cow"}

@cached(86400)
def pet_for_language(user):
    req = urllib.request.Request(f"https://api.github.com/users/{user}/repos?per_page=100&sort=pushed",
                                 headers={"User-Agent": "pixel-pet"})
    if os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    with urllib.request.urlopen(req, timeout=30) as resp:
        langs = [x["language"] for x in json.load(resp) if x["language"] and not x["fork"]]
    return LANGUAGES.get(Counter(langs).most_common(1)[0][0], "ghost") if langs else "cat"

@cached(600)
def fetch_calendar(user):
    """Contribution calendar of the last year. Needs GITHUB_TOKEN, otherwise returns None."""
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        return None
    query = ("query($u:String!){user(login:$u){contributionsCollection{contributionCalendar"
             "{weeks{contributionDays{date contributionCount}}}}}}")
    req = urllib.request.Request("https://api.github.com/graphql",
                                 json.dumps({"query": query, "variables": {"u": user}}).encode(),
                                 {"Authorization": "Bearer " + token, "User-Agent": "pixel-pet"})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            weeks = json.load(r)["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
        return {date.fromisoformat(d["date"]): d["contributionCount"] for w in weeks for d in w["contributionDays"]}
    except (OSError, ValueError, KeyError, TypeError):
        return None
