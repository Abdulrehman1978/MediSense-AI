"""Thread-safe SQLite TTL cache for external biomedical API responses."""

import hashlib
import json
import sqlite3
import threading
import time
from pathlib import Path
from typing import Any


def default_cache_path() -> Path:
    """Return the default user cache database path."""
    return Path.home() / ".cache" / "medisense" / "cache.sqlite"


def make_cache_key(namespace: str, params: dict[str, Any]) -> str:
    """Create a deterministic SHA-256 key from namespace and sorted parameters."""
    payload = json.dumps({"ns": namespace, "params": params}, sort_keys=True, default=str)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


class SQLiteTTLCache:
    """Persistent key-value JSON cache backed by SQLite with TTL expiration."""

    def __init__(self, db_path: str | Path | None = None) -> None:
        self._lock = threading.Lock()
        self._is_memory = str(db_path) == ":memory:"
        if db_path is None:
            resolved = default_cache_path()
            resolved.parent.mkdir(parents=True, exist_ok=True)
            self._conn = sqlite3.connect(str(resolved), check_same_thread=False)
        elif self._is_memory:
            self._conn = sqlite3.connect(":memory:", check_same_thread=False)
        else:
            resolved = Path(db_path)
            resolved.parent.mkdir(parents=True, exist_ok=True)
            self._conn = sqlite3.connect(str(resolved), check_same_thread=False)

        with self._lock:
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS api_cache (
                    cache_key TEXT PRIMARY KEY,
                    namespace TEXT NOT NULL,
                    value_json TEXT NOT NULL,
                    created_at REAL NOT NULL,
                    expires_at REAL NOT NULL
                )
                """
            )
            self._conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_api_cache_expires ON api_cache(expires_at)"
            )
            self._conn.commit()

    def get(self, cache_key: str) -> Any | None:
        """Return cached JSON value if present and unexpired, else None."""
        now = time.time()
        with self._lock:
            row = self._conn.execute(
                "SELECT value_json, expires_at FROM api_cache WHERE cache_key = ?",
                (cache_key,),
            ).fetchone()
            if row is None:
                return None
            value_json, expires_at = row
            if expires_at <= now:
                self._conn.execute("DELETE FROM api_cache WHERE cache_key = ?", (cache_key,))
                self._conn.commit()
                return None
            return json.loads(value_json)

    def set(self, cache_key: str, namespace: str, value: Any, ttl_seconds: int = 86400) -> None:
        """Store a JSON-serializable payload with a TTL in seconds."""
        now = time.time()
        expires_at = now + max(1, ttl_seconds)
        serialized = json.dumps(value, ensure_ascii=False)
        with self._lock:
            self._conn.execute(
                """
                INSERT INTO api_cache (cache_key, namespace, value_json, created_at, expires_at)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(cache_key) DO UPDATE SET
                    namespace = excluded.namespace,
                    value_json = excluded.value_json,
                    created_at = excluded.created_at,
                    expires_at = excluded.expires_at
                """,
                (cache_key, namespace, serialized, now, expires_at),
            )
            self._conn.commit()

    def purge_expired(self) -> int:
        """Remove all expired entries and return deleted row count."""
        now = time.time()
        with self._lock:
            cur = self._conn.execute("DELETE FROM api_cache WHERE expires_at <= ?", (now,))
            self._conn.commit()
            return cur.rowcount

    def stats(self) -> dict[str, int]:
        """Return active entry count."""
        now = time.time()
        with self._lock:
            total = self._conn.execute("SELECT COUNT(*) FROM api_cache").fetchone()[0]
            active = self._conn.execute(
                "SELECT COUNT(*) FROM api_cache WHERE expires_at > ?", (now,)
            ).fetchone()[0]
            return {"total_entries": int(total), "active_entries": int(active)}

    def close(self) -> None:
        """Close the underlying SQLite connection."""
        with self._lock:
            self._conn.close()
