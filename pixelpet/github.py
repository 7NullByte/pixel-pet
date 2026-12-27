import json, os, urllib.request

def fetch_events(user, pages=3):
    events = []
    path = user if "/" in user else f"users/{user}"
    tail = "/public" if path.startswith("users/") else ""
    for page in range(1, pages + 1):
        req = urllib.request.Request(
            f"https://api.github.com/{path}/events{tail}?per_page=100&page={page}",
            headers={"User-Agent": "pixel-pet", "Accept": "application/vnd.github+json"})
        if os.environ.get("GITHUB_TOKEN"):
            req.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
        with urllib.request.urlopen(req, timeout=30) as r:
            batch = json.load(r)
        events += batch
        if len(batch) < 100:
            break
    return events

LANGUAGES = {"Python": "frog", "JavaScript": "fox", "TypeScript": "cat", "Rust": "bear", "Go": "hamster",
             "Java": "dog", "C": "robot", "C++": "dragon", "C#": "unicorn", "PHP": "koala", "Ruby": "pig",
             "Swift": "rabbit", "Kotlin": "lion", "HTML": "panda", "CSS": "blob", "Lua": "owl", "Shell": "penguin"}

def pet_for_language(user):
    req = urllib.request.Request(f"https://api.github.com/users/{user}/repos?per_page=100&sort=pushed",
                                 headers={"User-Agent": "pixel-pet"})
    if os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    with urllib.request.urlopen(req, timeout=30) as resp:
        langs = [x["language"] for x in json.load(resp) if x["language"] and not x["fork"]]
    return LANGUAGES.get(max(set(langs), key=langs.count), "ghost") if langs else "cat"
