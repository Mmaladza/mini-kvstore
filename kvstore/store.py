import time, threading, fnmatch
from typing import Any, Optional


class KVStore:
    def __init__(self):
        self._data:   dict = {}
        self._expiry: dict = {}
        self._lock = threading.RLock()

    # ── string / generic ──────────────────────────────────────────────────
    def set(self, key, value, ttl=None):
        with self._lock:
            self._data[key] = value
            if ttl is not None: self._expiry[key] = time.monotonic() + ttl
            else: self._expiry.pop(key, None)

    def get(self, key, default=None):
        with self._lock:
            if self._is_expired(key): self._evict(key); return default
            return self._data.get(key, default)

    def delete(self, key):
        with self._lock:
            existed = key in self._data
            self._data.pop(key, None); self._expiry.pop(key, None)
            return existed

    def exists(self, key):
        with self._lock:
            if self._is_expired(key): self._evict(key); return False
            return key in self._data

    def ttl(self, key):
        with self._lock:
            if key not in self._expiry: return None
            return max(0.0, self._expiry[key] - time.monotonic())

    def keys(self, pattern="*"):
        with self._lock:
            self._evict_expired()
            return [k for k in self._data if fnmatch.fnmatch(k, pattern)]

    def flush(self):
        with self._lock:
            n = len(self._data); self._data.clear(); self._expiry.clear(); return n

    # ── counter ───────────────────────────────────────────────────────────
    def incr(self, key, amount=1):
        with self._lock:
            val = int(self._data.get(key, 0)) + amount
            self._data[key] = val; return val

    def decr(self, key, amount=1): return self.incr(key, -amount)

    # ── list ──────────────────────────────────────────────────────────────
    def lpush(self, key, *values):
        with self._lock:
            lst = self._data.setdefault(key, [])
            for v in values: lst.insert(0, v)
            return len(lst)

    def rpush(self, key, *values):
        with self._lock:
            lst = self._data.setdefault(key, [])
            lst.extend(values); return len(lst)

    def lrange(self, key, start=0, end=-1):
        with self._lock:
            lst = self._data.get(key, [])
            return lst[start: None if end == -1 else end + 1]

    def llen(self, key):
        with self._lock: return len(self._data.get(key, []))

    # ── hash ──────────────────────────────────────────────────────────────
    def hset(self, key, field, value):
        with self._lock:
            self._data.setdefault(key, {})[field] = value

    def hget(self, key, field, default=None):
        with self._lock: return self._data.get(key, {}).get(field, default)

    def hgetall(self, key):
        with self._lock: return dict(self._data.get(key, {}))

    def hdel(self, key, field):
        with self._lock:
            h = self._data.get(key, {})
            return h.pop(field, None) is not None

    # ── internal ──────────────────────────────────────────────────────────
    def _is_expired(self, key):
        return key in self._expiry and time.monotonic() >= self._expiry[key]

    def _evict(self, key):
        self._data.pop(key, None); self._expiry.pop(key, None)

    def _evict_expired(self):
        now  = time.monotonic()
        dead = [k for k, e in self._expiry.items() if now >= e]
        for k in dead: self._data.pop(k, None); self._expiry.pop(k, None)

    def size(self):
        with self._lock: self._evict_expired(); return len(self._data)
