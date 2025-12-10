import sqlite3
conn = sqlite3.connect("emails.db")
cur = conn.cursor()
cur.execute("SELECT count(*) FROM sqlite_master WHERE type='table' AND name='emails'")
if cur.fetchone()[0]==0:
    print("No emails table found.")
else:
    cur.execute("SELECT count(*) FROM emails")
    print("Emails in DB:", cur.fetchone()[0])
    cur.execute("SELECT id, sender, subject, received_at FROM emails ORDER BY received_at DESC LIMIT 5")
    for r in cur.fetchall():
        print(r)
conn.close()