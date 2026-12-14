from pathlib import Path
import sqlite3
from datetime import datetime, timezone

DEFAULT_DB = Path(__file__).resolve().parent.parent / "data" / "biliz.db"

def connect(db_path=DEFAULT_DB):
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db(db_path=DEFAULT_DB):
    with connect(db_path) as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS sources (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL, url TEXT DEFAULT '', publisher TEXT DEFAULT '',
            published_at TEXT DEFAULT '', source_type TEXT DEFAULT 'Article',
            content TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS claims (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            statement TEXT NOT NULL, topic TEXT DEFAULT '', created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS claim_sources (
            claim_id INTEGER NOT NULL REFERENCES claims(id) ON DELETE CASCADE,
            source_id INTEGER NOT NULL REFERENCES sources(id) ON DELETE CASCADE,
            note TEXT DEFAULT '', PRIMARY KEY (claim_id, source_id)
        );
        """)
        con.commit()

def add_source(title, content, url="", publisher="", published_at="", source_type="Article", db_path=DEFAULT_DB):
    if not title.strip() or not content.strip():
        raise ValueError("Source title and content are required.")
    with connect(db_path) as con:
        cur = con.execute(
            """INSERT INTO sources(title,url,publisher,published_at,source_type,content,created_at)
               VALUES(?,?,?,?,?,?,?)""",
            (title.strip(), url.strip(), publisher.strip(), published_at.strip(),
             source_type, content.strip(), datetime.now(timezone.utc).isoformat()))
        con.commit()
        return cur.lastrowid

def add_claim(statement, topic="", db_path=DEFAULT_DB):
    if not statement.strip():
        raise ValueError("Claim cannot be empty.")
    with connect(db_path) as con:
        cur = con.execute("INSERT INTO claims(statement,topic,created_at) VALUES(?,?,?)",
                          (statement.strip(), topic.strip(), datetime.now(timezone.utc).isoformat()))
        con.commit()
        return cur.lastrowid

def link_claim_source(claim_id, source_id, note="", db_path=DEFAULT_DB):
    with connect(db_path) as con:
        con.execute("INSERT OR REPLACE INTO claim_sources(claim_id,source_id,note) VALUES(?,?,?)",
                    (claim_id, source_id, note.strip()))
        con.commit()

def list_sources(db_path=DEFAULT_DB):
    with connect(db_path) as con:
        return [dict(r) for r in con.execute("SELECT * FROM sources ORDER BY id DESC")]

def list_claims(db_path=DEFAULT_DB):
    with connect(db_path) as con:
        return [dict(r) for r in con.execute("SELECT * FROM claims ORDER BY id DESC")]

def get_claim_sources(claim_id, db_path=DEFAULT_DB):
    with connect(db_path) as con:
        return [dict(r) for r in con.execute("""
            SELECT s.*, cs.note AS relation_note FROM sources s
            JOIN claim_sources cs ON cs.source_id=s.id
            WHERE cs.claim_id=? ORDER BY s.id DESC""", (claim_id,))]

def delete_source(source_id, db_path=DEFAULT_DB):
    with connect(db_path) as con:
        con.execute("DELETE FROM sources WHERE id=?", (source_id,))
        con.commit()
