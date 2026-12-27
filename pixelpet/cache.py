import threading, time
from functools import wraps

def cached(seconds, size=256):
    """Keep results in memory while the server instance stays warm. None is never kept."""
    def wrap(fn):
        items, lock = {}, threading.Lock()

        @wraps(fn)
        def inner(*args):
            hit = items.get(args)
            if hit and hit[0] > time.monotonic():
                return hit[1]
            value = fn(*args)
            if value is not None:
                with lock:
                    if len(items) >= size:
                        items.pop(next(iter(items)))
                    items[args] = (time.monotonic() + seconds, value)
            return value
        return inner
    return wrap
