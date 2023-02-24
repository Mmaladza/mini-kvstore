import time
import threading
from typing import Any, Optional


class KVStore:
    """In-memory key-value store with optional TTL."""

    def __init__(self):
        self._data: dict[str, Any]   = {}
        self._expiry: dict[str, float] = {}
        self._lock = threading.RLock()

    # ── write ──────────────────────────────────────────────────────────────

    def set(self, key: str, value: Any, ttl: Optional[float] = None) -> None:
        with self._lock:
            self._data[key] = value
            if ttl is not None:
                self._expiry[key] = time.monotonic() + ttl
            else:
                self._expiry.pop(key, None)

    def delete(self, key: str) -> bool:
        with self._lock:
            existed = key in self._data
            self._data.pop(key, None)
            self._expiry.pop(key, None)
            return existed

    def flush(self) -> int:
        with self._lock:
            n = len(self._data)
            self._data.clear()
            self._expiry.clear()
            return n

    # ── read ───────────────────────────────────────────────────────────────

    def get(self, key: str, default: Any = None) -> Any:
        with self._lock:
            if self._is_expired(key):
                self._evict(key)
                return default
            return self._data.get(key, default)

    def exists(self, key: str) -> bool:
        with self._lock:
            if self._is_expired(key):
                self._evict(key); return False
            return key in self._data

    def ttl(self, key: str) -> Optional[float]:
        with self._lock:
            if key not in self._expiry: return None
            remaining = self._expiry[key] - time.monotonic()
            return max(0.0, remaining)

    def keys(self, pattern: str = "*") -> list[str]:
        import fnmatch
        with self._lock:
            self._evict_expired()
            return [k for k in self._data if fnmatch.fnmatch(k, pattern)]

    def size(self) -> int:
        with self._lock:
            self._evict_expired()
            return len(self._data)

    # ── helpers ────────────────────────────────────────────────────────────

    def _is_expired(self, key: str) -> bool:
        if key in self._expiry:
            return time.monotonic() >= self._expiry[key]
        return False

    def _evict(self, key: str):
        self._data.pop(key, None)
        self._expiry.pop(key, None)

    def _evict_expired(self):
        now  = time.monotonic()
        dead = [k for k, exp in self._expiry.items() if now >= exp]
        for k in dead:
            self._data.pop(k, None)
            self._expiry.pop(k, None)
