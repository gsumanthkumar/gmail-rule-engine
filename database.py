# database.py
import sqlite3
from typing import Optional, Dict, Any, List

DB_PATH = "emails.db"

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS emails (
    id TEXT PRIMARY KEY,
    thread_id TEXT,
    sender TEXT,
    receiver TEXT,
    subject TEXT,
    body TEXT,
    received_at TEXT,
    labels TEXT,
    processed INTEGER DEFAULT 0
);
"""

def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = connect()
    cur = conn.cursor()
    cur.execute(CREATE_TABLE_SQL)
    conn.commit()
    conn.close()

def insert_email(email: Dict[str, Any]):
    """
    email dict should contain: id, thread_id, sender, receiver, subject, body, received_at, labels
    """
    conn = connect()
    cur = conn.cursor()
    cur.execute("""
        INSERT OR IGNORE INTO emails (id, thread_id, sender, receiver, subject, body, received_at, labels)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        email.get("id"),
        email.get("thread_id"),
        email.get("sender"),
        email.get("receiver"),
        email.get("subject"),
        email.get("body"),
        email.get("received_at"),
        ",".join(email.get("labels", [])) if email.get("labels") else None
    ))
    conn.commit()
    conn.close()

def get_all_emails(limit: Optional[int] = None) -> List[sqlite3.Row]:
    conn = connect()
    cur = conn.cursor()
    q = "SELECT * FROM emails ORDER BY received_at DESC"
    if limit:
        q += f" LIMIT {int(limit)}"
    cur.execute(q)
    rows = cur.fetchall()
    conn.close()
    return rows

def mark_processed(email_id: str):
    conn = connect()
    cur = conn.cursor()
    cur.execute("UPDATE emails SET processed = 1 WHERE id = ?", (email_id,))
    conn.commit()
    conn.close()
