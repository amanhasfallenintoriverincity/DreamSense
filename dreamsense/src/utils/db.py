"""꿈 저장소: 파일 하나짜리 SQLite. 본인만 읽을 수 있게 권한을 좁힌다."""

import json
import os
import sqlite3
import threading
from pathlib import Path

COLUMNS = ("id", "date", "content", "clarity", "lucid", "nightmare", "recurring", "demo", "created_at", "analysis",
           "feeling")
BOOLS = ("lucid", "nightmare", "recurring", "demo")


def _with_feeling(analysis: dict, feeling: str) -> dict:
    """본인이 고른 감정을 분석 위에 덮는다. 저장된 자동 분석은 그대로 둔다."""
    return {
        **analysis,
        "auto_primary": analysis.get("primary"),
        "primary": feeling,
        "intensity": analysis.get("intensity") or 0.6,
        "families": {f: float(f == feeling) for f in analysis.get("families", {})},
        "basis": "user",
    }


class DreamStore:
    def __init__(self, path):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._db = sqlite3.connect(path, check_same_thread=False)
        self._db.row_factory = sqlite3.Row
        self._db.execute("PRAGMA secure_delete = ON")  # 지운 꿈이 파일에 남지 않게
        with self._db:
            self._db.execute(
                "CREATE TABLE IF NOT EXISTS dreams (id TEXT PRIMARY KEY, date TEXT NOT NULL, content TEXT NOT NULL,"
                " clarity INTEGER NOT NULL, lucid INTEGER NOT NULL, nightmare INTEGER NOT NULL,"
                " recurring INTEGER NOT NULL, demo INTEGER NOT NULL, created_at TEXT NOT NULL, analysis TEXT NOT NULL,"
                " feeling TEXT)"
            )
            if "feeling" not in {row["name"] for row in self._db.execute("PRAGMA table_info(dreams)")}:
                self._db.execute("ALTER TABLE dreams ADD COLUMN feeling TEXT")
        try:
            os.chmod(path, 0o600)
        except OSError:
            pass

    def close(self):
        with self._lock:
            self._db.close()

    @staticmethod
    def _load(row) -> dict:
        dream = dict(row)
        dream["analysis"] = json.loads(dream["analysis"])
        for key in BOOLS:
            dream[key] = bool(dream[key])
        if dream["feeling"]:
            dream["analysis"] = _with_feeling(dream["analysis"], dream["feeling"])
        return dream

    def add(self, dream: dict) -> bool:
        """같은 id가 이미 있으면 건드리지 않고 False."""
        values = [json.dumps(dream[c], ensure_ascii=False) if c == "analysis" else dream.get(c) for c in COLUMNS]
        with self._lock, self._db:
            cursor = self._db.execute(
                f"INSERT OR IGNORE INTO dreams ({', '.join(COLUMNS)}) VALUES ({', '.join('?' * len(COLUMNS))})", values)
            return cursor.rowcount == 1

    def replace(self, dream: dict) -> bool:
        """고친 꿈을 저장한다. 그 사이 지워졌으면 되살리지 않고 False. 고른 감정은 그대로 둔다."""
        keys = [c for c in COLUMNS if c not in ("id", "feeling")]
        values = [json.dumps(dream[c], ensure_ascii=False) if c == "analysis" else dream[c] for c in keys]
        with self._lock, self._db:
            cursor = self._db.execute(
                f"UPDATE dreams SET {', '.join(f'{c} = ?' for c in keys)} WHERE id = ?", [*values, dream["id"]])
            return cursor.rowcount == 1

    def set_feeling(self, ident: str, feeling: str | None) -> bool:
        with self._lock, self._db:
            return self._db.execute("UPDATE dreams SET feeling = ? WHERE id = ?", (feeling, ident)).rowcount == 1

    def get(self, ident: str):
        with self._lock:
            row = self._db.execute("SELECT * FROM dreams WHERE id = ?", (ident,)).fetchone()
        return self._load(row) if row else None

    def all(self) -> list:
        """최신 꿈부터."""
        with self._lock:
            rows = self._db.execute("SELECT * FROM dreams ORDER BY date DESC, created_at DESC, id DESC").fetchall()
        return [self._load(r) for r in rows]

    def update_analysis(self, ident: str, content: str, analysis: dict) -> None:
        """본문이 그대로일 때만 분석을 갈아 끼운다(그 사이 고친 꿈은 건드리지 않음)."""
        with self._lock, self._db:
            self._db.execute("UPDATE dreams SET analysis = ? WHERE id = ? AND content = ?",
                             (json.dumps(analysis, ensure_ascii=False), ident, content))

    def delete(self, ident: str) -> bool:
        with self._lock, self._db:
            return self._db.execute("DELETE FROM dreams WHERE id = ?", (ident,)).rowcount == 1

    def delete_where_demo(self) -> int:
        with self._lock, self._db:
            return self._db.execute("DELETE FROM dreams WHERE demo = 1").rowcount

    def delete_all(self) -> int:
        with self._lock:
            with self._db:
                count = self._db.execute("DELETE FROM dreams").rowcount
            self._db.execute("VACUUM")
        return count
