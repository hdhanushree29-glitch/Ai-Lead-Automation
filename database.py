import os, json, sqlite3
from dotenv import load_dotenv
load_dotenv()
from datetime import datetime, timezone
from contextlib import contextmanager

DB_PATH = os.getenv("DATABASE_PATH", "leads.db")
STATUSES = {"New", "Qualifying", "Scored", "Follow-up Sent", "Handed Over", "Closed", "Opted-out", "Nurture"}

@contextmanager
def conn():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    try:
        yield c
        c.commit()
    finally:
        c.close()

def now():
    return datetime.now(timezone.utc).isoformat()

def init_db():
    with conn() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT, source TEXT NOT NULL,
            external_id TEXT NOT NULL, name TEXT, email TEXT, phone TEXT,
            message TEXT NOT NULL, qualification TEXT NOT NULL DEFAULT '{}',
            score TEXT, reason TEXT, confidence REAL, status TEXT NOT NULL DEFAULT 'New',
            owner TEXT, idempotency_key TEXT UNIQUE, created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL, UNIQUE(source, external_id))""")
        c.execute("""CREATE TABLE IF NOT EXISTS activity (
            id INTEGER PRIMARY KEY AUTOINCREMENT, lead_id INTEGER NOT NULL,
            event TEXT NOT NULL, detail TEXT, created_at TEXT NOT NULL,
            FOREIGN KEY(lead_id) REFERENCES leads(id))""")
        c.execute("""CREATE TABLE IF NOT EXISTS error_queue (
            id INTEGER PRIMARY KEY AUTOINCREMENT, lead_id INTEGER, stage TEXT,
            error TEXT, created_at TEXT NOT NULL, resolved INTEGER DEFAULT 0)""")

def log_activity(c, lead_id, event, detail=""):
    c.execute("INSERT INTO activity(lead_id,event,detail,created_at) VALUES(?,?,?,?)",
              (lead_id, event, detail, now()))

def find_duplicate(c, email, phone):
    if email:
        row = c.execute("SELECT * FROM leads WHERE lower(email)=lower(?) LIMIT 1", (email,)).fetchone()
        if row: return row
    if phone:
        row = c.execute("SELECT * FROM leads WHERE phone=? LIMIT 1", (phone,)).fetchone()
        if row: return row
    return None

def create_or_get_lead(data):
    key = f"{data['source']}:{data['external_id']}"
    with conn() as c:
        existing = c.execute("SELECT * FROM leads WHERE idempotency_key=?", (key,)).fetchone()
        if existing:
            log_activity(c, existing["id"], "Duplicate webhook ignored", key)
            return dict(existing), False, "idempotent"
        duplicate = find_duplicate(c, data.get("email"), data.get("phone"))
        if duplicate:
            log_activity(c, duplicate["id"], "Cross-source duplicate merged", data["source"])
            return dict(duplicate), False, "duplicate"
        stamp = now()
        cur = c.execute("""INSERT INTO leads(source,external_id,name,email,phone,message,
            qualification,status,idempotency_key,created_at,updated_at)
            VALUES(?,?,?,?,?,?, '{}','New',?,?,?)""",
            (data["source"], data["external_id"], data.get("name"), data.get("email"),
             data.get("phone"), data["message"], key, stamp, stamp))
        lead_id = cur.lastrowid
        log_activity(c, lead_id, "Lead captured", data["source"])
        row = c.execute("SELECT * FROM leads WHERE id=?", (lead_id,)).fetchone()
        return dict(row), True, "created"

def update_lead(lead_id, qualification, score, reason, confidence, status, owner=None):
    with conn() as c:
        row = c.execute("SELECT status FROM leads WHERE id=?", (lead_id,)).fetchone()
        if not row: raise ValueError("Lead not found")
        current = row["status"]
        allowed = {
            "New": {"Qualifying", "Handed Over", "Opted-out"},
            "Qualifying": {"Scored", "Handed Over", "Opted-out"},
            "Scored": {"Follow-up Sent", "Handed Over", "Nurture", "Closed", "Opted-out"},
            "Follow-up Sent": {"Handed Over", "Closed", "Opted-out", "Nurture"},
            "Handed Over": {"Closed", "Opted-out"},
            "Nurture": {"Follow-up Sent", "Closed", "Opted-out"},
            "Closed": set(), "Opted-out": set()
        }
        if status != current and status not in allowed.get(current, set()):
            raise ValueError(f"Invalid status transition: {current} -> {status}")
        c.execute("""UPDATE leads SET qualification=?,score=?,reason=?,confidence=?,
                     status=?,owner=?,updated_at=? WHERE id=?""",
                  (json.dumps(qualification), score, reason, confidence, status, owner, now(), lead_id))
        log_activity(c, lead_id, "Qualified and scored", f"{score}: {reason}; status={status}")

def record_error(lead_id, stage, error):
    with conn() as c:
        c.execute("INSERT INTO error_queue(lead_id,stage,error,created_at) VALUES(?,?,?,?)",
                  (lead_id, stage, str(error)[:1000], now()))

def get_leads():
    with conn() as c:
        rows = c.execute("SELECT * FROM leads ORDER BY created_at DESC").fetchall()
        result=[]
        for r in rows:
            d=dict(r); d["qualification"]=json.loads(d["qualification"]); result.append(d)
        return result

def get_activity(lead_id):
    with conn() as c:
        return [dict(r) for r in c.execute("SELECT * FROM activity WHERE lead_id=? ORDER BY id", (lead_id,))]
