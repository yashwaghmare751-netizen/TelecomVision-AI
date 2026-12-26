import hashlib, hmac, json, os, sqlite3
from datetime import datetime

db = sqlite3.connect("telecomvision.db")
db.executescript("""
CREATE TABLE IF NOT EXISTS users(company TEXT, name TEXT, salt BLOB, hash BLOB, role TEXT,
                                 PRIMARY KEY(company, name));
CREATE TABLE IF NOT EXISTS records(id INTEGER PRIMARY KEY, company TEXT, data TEXT);
CREATE TABLE IF NOT EXISTS audit(time TEXT, company TEXT, name TEXT, action TEXT);
""")


def _hash(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000)


def log(company, name, action):
    with db:
        db.execute("INSERT INTO audit VALUES(?,?,?,?)",
                   (datetime.now().isoformat(timespec="seconds"), company, name, action))


def add_user(company, name, password, role):
    if not company or not name or len(password) < 8:
        raise ValueError("Enter company, username and a password of 8+ characters.")
    if db.execute("SELECT 1 FROM users WHERE company=? AND name=?", (company, name)).fetchone():
        raise ValueError("That username already exists.")
    salt = os.urandom(16)
    with db:
        db.execute("INSERT INTO users VALUES(?,?,?,?,?)",
                   (company, name, salt, _hash(password, salt), role))


def register_company(company, name, password):
    if db.execute("SELECT 1 FROM users WHERE company=?", (company,)).fetchone():
        raise ValueError("Company already registered. Ask its admin for an account.")
    add_user(company, name, password, "admin")


def login(company, name, password):
    row = db.execute("SELECT salt, hash, role FROM users WHERE company=? AND name=?",
                     (company, name)).fetchone()
    if row and hmac.compare_digest(row[1], _hash(password, row[0])):
        log(company, name, "login")
        return row[2]
    raise ValueError("Wrong company, username or password.")


def save_records(company, rows):
    with db:
        db.executemany("INSERT INTO records(company, data) VALUES(?,?)",
                       [(company, json.dumps(r, default=str)) for r in rows])


def load_records(company, limit=5000):
    found = db.execute("SELECT data FROM records WHERE company=? ORDER BY id DESC LIMIT ?",
                       (company, limit)).fetchall()
    return [json.loads(d) for (d,) in reversed(found)]


def audit_log(company):
    return db.execute("SELECT time, name, action FROM audit WHERE company=? "
                      "ORDER BY rowid DESC LIMIT 100", (company,)).fetchall()
