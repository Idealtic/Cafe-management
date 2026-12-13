"""Tầng Infrastructure / Database connection & bootstrap (SQLite3 ACID & Read-only)."""
from __future__ import annotations

import os
import sqlite3
from pathlib import Path
from typing import Optional

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def get_database_dir() -> Path:
    env_dir = os.environ.get("CAFE_DATABASE_DIR")
    if env_dir:
        return Path(env_dir)
    return PROJECT_ROOT / "database"


def get_db_path(db_path: Optional[str | Path] = None) -> Path:
    if db_path is not None:
        return Path(db_path)
    env_path = os.environ.get("CAFE_DB_PATH")
    if env_path:
        return Path(env_path)
    return PROJECT_ROOT / "demo" / "db" / "cafe_pos.db"


def get_connection(db_path: Optional[str | Path] = None) -> sqlite3.Connection:
    """Mở kết nối SQLite chuẩn cho request (bật foreign_keys=ON & busy_timeout=5000)."""
    path = get_db_path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path), check_same_thread=False, timeout=5.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA busy_timeout = 5000;")
    return conn


def get_readonly_connection(db_path: Optional[str | Path] = None) -> sqlite3.Connection:
    """Kết nối CHỈ ĐỌC (Read-only, NFR-02) dành riêng cho ReadOnlyAnalyticsRepository."""
    path = get_db_path(db_path).resolve()
    uri = f"file:{path.as_posix()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True, check_same_thread=False, timeout=5.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only = ON;")
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(db_path: Optional[str | Path] = None, seed: bool = True, force_reset: bool = False) -> Path:
    """Khởi tạo CSDL từ database/schema.sql (+ seed_cafe.sql) khi DB chưa tồn tại."""
    path = get_db_path(db_path)
    db_dir = get_database_dir()
    schema_file = db_dir / "schema.sql"
    seed_file = db_dir / "seed_cafe.sql"

    needs_init = force_reset or (not path.exists()) or (path.stat().st_size == 0)
    if not needs_init:
        conn = get_connection(path)
        try:
            row = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='employees'"
            ).fetchone()
            needs_init = row is None
        finally:
            conn.close()

    if needs_init:
        path.parent.mkdir(parents=True, exist_ok=True)
        conn = get_connection(path)
        try:
            conn.executescript(schema_file.read_text(encoding="utf-8"))
            if seed and seed_file.exists():
                conn.executescript(seed_file.read_text(encoding="utf-8"))
            conn.commit()
        finally:
            conn.close()
    return path
