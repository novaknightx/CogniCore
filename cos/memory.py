"""Persistent memory: facts, lessons, episodes, sessions (+ profile). Binary BLOBs, redaction & export/import."""
import json, math, os, re, sqlite3, struct, threading, time
from .redact import redact

STOP = set("a an the is are was were to of in on for and or it this that with as at be by i you me my your do does did what how why can could should would please tell about".split())


def tokens(text):
    out = []
    for w in re.findall(r"[a-z0-9]+", text.lower()):
        if w in STOP:
            continue
        if len(w) > 3 and w.endswith("s"):
            w = w[:-1]
        out.append(w)
    return out


def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return dot / (na * nb) if na and nb else 0.0


def pack_vec(vec):
    return struct.pack(f"<{len(vec)}f", *vec) if vec else None


def unpack_vec(raw):
    if raw is None:
        return None
    if isinstance(raw, (bytes, bytearray, memoryview)):
        b = bytes(raw)
        return struct.unpack(f"<{len(b) // 4}f", b)
    if isinstance(raw, str):
        return json.loads(raw)
    return None


class Memory:
    def __init__(self, path="data/cognitiveos.db", embed=None, max_episodes=200):
        d = os.path.dirname(path)
        if d:
            os.makedirs(d, exist_ok=True)
        self._lock = threading.RLock()
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.embed = embed
        self.max_episodes = max_episodes
        with self._lock:
            self.db.execute("""CREATE TABLE IF NOT EXISTS memories(
                id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT, content TEXT,
                emb BLOB, importance REAL, created REAL,
                access_count INTEGER DEFAULT 0, last_accessed REAL)""")
            cols = {r[1] for r in self.db.execute("PRAGMA table_info(memories)").fetchall()}
            if "access_count" not in cols:
                self.db.execute("ALTER TABLE memories ADD COLUMN access_count INTEGER DEFAULT 0")
            if "last_accessed" not in cols:
                self.db.execute("ALTER TABLE memories ADD COLUMN last_accessed REAL")
            self.db.execute("CREATE TABLE IF NOT EXISTS profile(key TEXT PRIMARY KEY, value TEXT)")
            self.db.execute("""CREATE TABLE IF NOT EXISTS profile_history(
                id INTEGER PRIMARY KEY AUTOINCREMENT, key TEXT, old_value TEXT,
                new_value TEXT, created REAL)""")
            self.db.execute("CREATE TABLE IF NOT EXISTS sessions(id TEXT PRIMARY KEY, title TEXT, updated REAL)")
            self.db.execute("""CREATE TABLE IF NOT EXISTS chat_messages(
                id INTEGER PRIMARY KEY AUTOINCREMENT, session_id TEXT, role TEXT,
                content TEXT, trace TEXT, created REAL)""")
            self.db.commit()

    # ---- write ----
    def add(self, kind, content, importance=0.5, dedup_threshold=0.84):
        content = redact(content)
        with self._lock:
            row = self.db.execute("SELECT id, importance FROM memories WHERE kind=? AND content=?",
                                  (kind, content)).fetchone()
            if row:  # repeated knowledge becomes more important
                self.set_importance(row[0], min(1.0, row[1] + 0.1))
                return row[0]
        vec = self.embed(content) if self.embed else None
        blob = pack_vec(vec)
        if vec and kind in ("fact", "lesson", "insight"):
            thr_dedup = 0.92 if kind in ("lesson", "insight") else dedup_threshold
            with self._lock:
                existing = self.db.execute(
                    "SELECT id, emb, importance FROM memories WHERE kind=? AND emb IS NOT NULL",
                    (kind,)).fetchall()
            for mid, raw_emb, imp in existing:
                old_vec = unpack_vec(raw_emb)
                if old_vec and cosine(vec, old_vec) >= thr_dedup:
                    with self._lock:
                        now = time.time()
                        self.db.execute(
                            "UPDATE memories SET content=?, emb=?, importance=?, created=?, last_accessed=? WHERE id=?",
                            (content, blob, min(1.0, max(imp, importance) + 0.05), now, now, mid))
                        self.db.commit()
                    return mid
        with self._lock:
            now = time.time()
            cur = self.db.execute(
                "INSERT INTO memories(kind,content,emb,importance,created,access_count,last_accessed) VALUES(?,?,?,?,?,?,?)",
                (kind, content, blob, importance, now, 0, now),
            )
            self.db.commit()
            mid = cur.lastrowid
            if kind == "episode" and self.max_episodes:
                self._prune_episodes()
            return mid

    def _prune_episodes(self):
        with self._lock:
            count = self.db.execute("SELECT COUNT(*) FROM memories WHERE kind='episode'").fetchone()[0]
            if count > self.max_episodes:
                excess = count - self.max_episodes
                self.db.execute(
                    """DELETE FROM memories WHERE id IN (
                        SELECT id FROM memories WHERE kind='episode'
                        ORDER BY importance ASC, created ASC LIMIT ?
                    )""",
                    (excess,),
                )
                self.db.commit()

    def delete(self, mid):
        with self._lock:
            self.db.execute("DELETE FROM memories WHERE id=?", (mid,))
            self.db.commit()

    def set_importance(self, mid, value):
        with self._lock:
            self.db.execute("UPDATE memories SET importance=? WHERE id=?", (value, mid))
            self.db.commit()

    def decay_unused(self, stale_days=14, factor=0.9, min_imp=0.12):
        """Decay unaccessed older memories and prune stale low-importance episodes."""
        cutoff = time.time() - stale_days * 86400
        with self._lock:
            cur = self.db.execute(
                """UPDATE memories SET importance = MAX(0.05, importance * ?)
                   WHERE kind IN ('episode', 'fact')
                     AND COALESCE(last_accessed, created) < ?
                     AND importance < 0.9""",
                (factor, cutoff),
            )
            decayed = cur.rowcount
            pruned = self.db.execute(
                "DELETE FROM memories WHERE kind='episode' AND importance <= ? AND COALESCE(last_accessed, created) < ?",
                (min_imp, cutoff),
            ).rowcount
            self.db.commit()
        return {"decayed": decayed, "pruned": pruned}

    # ---- read ----
    def recall(self, query, kinds, k=3, min_importance=0.0):
        with self._lock:
            rows = self.db.execute(
                f"SELECT id, content, emb, importance, created, access_count, last_accessed FROM memories WHERE kind IN ({','.join('?' * len(kinds))}) AND importance>?",
                (*kinds, min_importance)).fetchall()
        if not rows:
            return []
        qv = self.embed(query) if self.embed else None
        qt = set(tokens(query))
        scored = []
        now = time.time()
        for mid, content, raw_emb, imp, created, acc, last_acc in rows:
            vec = unpack_vec(raw_emb)
            if qv and vec:
                min_sim = 0.54 if tuple(kinds) == ("lesson",) else (0.48 if tuple(kinds) == ("insight",) else 0.55)
                s, thr = cosine(qv, vec), min_sim
            else:
                ct = set(tokens(content))
                s, thr = (len(qt & ct) / len(qt) if qt else 0.0), 0.34
            if s < thr:
                continue
            ref_time = last_acc or created
            age_days = max(0.0, (now - ref_time) / 86400)
            freq_boost = min(0.15, 0.03 * (acc or 0))
            rank = s * (0.55 + 0.35 * imp + freq_boost) * (0.5 + 0.5 / (1 + age_days / 45))
            scored.append((rank, mid, content))
        scored.sort(reverse=True)
        top = [(mid, content) for _, mid, content in scored[:k]]
        if top:
            with self._lock:
                for mid, _ in top:
                    self.db.execute(
                        "UPDATE memories SET access_count = COALESCE(access_count, 0) + 1, last_accessed = ? WHERE id = ?",
                        (now, mid),
                    )
                self.db.commit()
        return top

    def listing(self, kind, n=10):
        with self._lock:
            return [r[0] for r in self.db.execute(
                "SELECT content FROM memories WHERE kind=? ORDER BY id DESC LIMIT ?", (kind, n))]

    def list_items(self, kind, n=12):
        with self._lock:
            rows = self.db.execute(
                "SELECT id, content, importance FROM memories WHERE kind=? ORDER BY id DESC LIMIT ?", (kind, n)
            ).fetchall()
            return [{"id": r[0], "content": r[1], "importance": round(r[2], 2)} for r in rows]

    def counts(self):
        with self._lock:
            return dict(self.db.execute("SELECT kind, COUNT(*) FROM memories GROUP BY kind").fetchall())

    def clear(self, kinds=("fact", "lesson", "episode", "insight")):
        with self._lock:
            self.db.execute(f"DELETE FROM memories WHERE kind IN ({','.join('?' * len(kinds))})", kinds)
            self.db.commit()

    # ---- portability ----
    def export_json(self):
        with self._lock:
            profile = self.get_profile()
            rows = self.db.execute(
                "SELECT kind, content, importance, created FROM memories ORDER BY id ASC"
            ).fetchall()
        return {
            "version": 1,
            "exported_at": time.time(),
            "profile": profile,
            "memories": [
                {"kind": k, "content": c, "importance": imp, "created": cr}
                for k, c, imp, cr in rows
            ],
        }

    def import_json(self, payload):
        imported = 0
        for k, v in (payload.get("profile") or {}).items():
            if isinstance(k, str) and isinstance(v, str):
                self.set_profile(k, v)
        for item in payload.get("memories") or []:
            kind = item.get("kind")
            content = item.get("content")
            imp = float(item.get("importance", 0.5))
            if kind in ("fact", "lesson", "episode", "insight") and content:
                self.add(kind, content, importance=imp)
                imported += 1
        return imported

    # ---- sessions ----
    def create_session(self, sid, title="New Chat"):
        now = time.time()
        with self._lock:
            self.db.execute(
                "INSERT OR IGNORE INTO sessions(id, title, updated) VALUES(?,?,?)",
                (sid, title[:60], now),
            )
            self.db.commit()

    def list_sessions(self, limit=20):
        with self._lock:
            rows = self.db.execute(
                "SELECT id, title, updated FROM sessions ORDER BY updated DESC LIMIT ?",
                (limit,),
            ).fetchall()
            return [{"id": r[0], "title": r[1], "updated": r[2]} for r in rows]

    def add_message(self, sid, role, content, trace=None, title_hint=None):
        now = time.time()
        with self._lock:
            self.db.execute(
                "INSERT OR IGNORE INTO sessions(id, title, updated) VALUES(?,?,?)",
                (sid, (title_hint or "New Chat")[:60], now),
            )
            if title_hint:
                cur_title = self.db.execute("SELECT title FROM sessions WHERE id=?", (sid,)).fetchone()
                if cur_title and cur_title[0] == "New Chat":
                    self.db.execute("UPDATE sessions SET title=? WHERE id=?", (title_hint[:50], sid))
            self.db.execute("UPDATE sessions SET updated=? WHERE id=?", (now, sid))
            self.db.execute(
                "INSERT INTO chat_messages(session_id, role, content, trace, created) VALUES(?,?,?,?,?)",
                (sid, role, content, json.dumps(trace) if trace is not None else None, now),
            )
            self.db.commit()

    def get_messages(self, sid, limit=60):
        with self._lock:
            rows = self.db.execute(
                "SELECT role, content, trace FROM chat_messages WHERE session_id=? ORDER BY id ASC LIMIT ?",
                (sid, limit),
            ).fetchall()
            return [{"role": r[0], "content": r[1], "trace": json.loads(r[2]) if r[2] else None} for r in rows]

    def delete_session(self, sid):
        with self._lock:
            self.db.execute("DELETE FROM chat_messages WHERE session_id=?", (sid,))
            self.db.execute("DELETE FROM sessions WHERE id=?", (sid,))
            self.db.commit()

    # ---- profile ----
    def set_profile(self, key, value):
        value = redact(value)
        now = time.time()
        with self._lock:
            row = self.db.execute("SELECT value FROM profile WHERE key=?", (key,)).fetchone()
            old_val = row[0] if row else None
            if old_val is not None and old_val != value and key in ("name", "goal", "style", "quiz_accuracy"):
                self.db.execute(
                    "INSERT INTO profile_history(key, old_value, new_value, created) VALUES(?,?,?,?)",
                    (key, old_val, value, now),
                )
            elif old_val is None and value and key in ("goal", "quiz_accuracy"):
                self.db.execute(
                    "INSERT INTO profile_history(key, old_value, new_value, created) VALUES(?,?,?,?)",
                    (key, "", value, now),
                )
            self.db.execute("INSERT OR REPLACE INTO profile(key,value) VALUES(?,?)", (key, value))
            self.db.commit()

    def get_history(self, limit=25):
        with self._lock:
            rows = self.db.execute(
                "SELECT key, old_value, new_value, created FROM profile_history ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()
            return [{"key": r[0], "old": r[1], "new": r[2], "created": r[3]} for r in rows]

    def get_profile(self):
        with self._lock:
            return dict(self.db.execute("SELECT key, value FROM profile").fetchall())
