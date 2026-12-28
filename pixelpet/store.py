import json, os, urllib.request

KEEP_SECONDS = 180 * 86400

class StoreError(OSError):
    pass

def env(*names):
    for name in names:
        value = os.environ.get(name, "").strip().strip("\"'").strip()
        if value:
            return value
    return ""

def credentials():
    return (env("UPSTASH_REDIS_REST_URL", "KV_REST_API_URL"),
            env("UPSTASH_REDIS_REST_TOKEN", "KV_REST_API_TOKEN"))

def request(path, payload, name):
    url, token = credentials()
    if not url or not token:
        return None
    try:
        req = urllib.request.Request(url.rstrip("/") + path, json.dumps(payload).encode(),
                                     {"Authorization": "Bearer " + token, "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=5) as r:
            return json.load(r)
    except (OSError, ValueError) as e:
        reason = str(getattr(e, "code", "") or type(e).__name__)
        detail = e.read()[:200] if hasattr(e, "read") else e
        print("redis", name, reason, detail)
        raise StoreError(reason)

def command(*args):
    reply = request("", args, args[0])
    return None if reply is None else reply.get("result")

def pipeline(*commands):
    reply = request("/pipeline", commands, "PIPELINE")
    if reply is None:
        return [None] * len(commands)
    for item in reply:
        if "error" in item:
            print("redis", item["error"])
            raise StoreError("command")
    return [item.get("result") for item in reply]

def load(key):
    # A failed read raises StoreError, so it is never mistaken for a new pet.
    value = command("GET", "pet:" + key.lower())
    return json.loads(value) if value else None

def save(key, state):
    try:
        command("SET", "pet:" + key.lower(), json.dumps(state), "EX", KEEP_SECONDS)
    except StoreError:
        pass
