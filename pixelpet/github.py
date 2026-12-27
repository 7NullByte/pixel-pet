import json, os, urllib.request

def fetch_events(user, pages=3):
    events = []
    for page in range(1, pages + 1):
        req = urllib.request.Request(
            f"https://api.github.com/users/{user}/events/public?per_page=100&page={page}",
            headers={"User-Agent": "pixel-pet", "Accept": "application/vnd.github+json"})
        if os.environ.get("GITHUB_TOKEN"):
            req.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
        with urllib.request.urlopen(req, timeout=30) as r:
            batch = json.load(r)
        events += batch
        if len(batch) < 100:
            break
    return events
