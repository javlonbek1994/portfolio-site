"""
Bazaga ulanish.

DATABASE_URL (Neon, Postgres) berilsa, ma'lumot o'sha yerda doimiy saqlanadi.
Berilmasa, avvalgidek SQLite: DB_PATH yoki database.db. Qolgan kod ikkalasida
bir xil ishlaydi: SQL SQLite uslubida yoziladi, bu yerda Postgres'ga moslanadi.
"""
import os
import re
import sqlite3

from flask import g, has_app_context

_m = re.search(r"postgres(?:ql)?://[^\s'\"]+", os.environ.get("DATABASE_URL", ""))
PG_URL = _m[0] if _m else None
SQLITE = os.environ.get("DB_PATH") or "database.db"
DOIMIY = bool(PG_URL or os.environ.get("DB_PATH"))
YUBORISH = bool(DOIMIY and os.environ.get("ADMIN_PASSWORD"))

_VAQT = "TEXT DEFAULT to_char(now() AT TIME ZONE 'Asia/Tashkent', 'YYYY-MM-DD HH24:MI:SS')"
_pool = None
_pid = None
_yaratilgan = set()


class Qator(tuple):
    """sqlite3.Row kabi: r["name"] ham, r[0] ham ishlaydi."""
    def __new__(cls, qiymat, ustun):
        q = super().__new__(cls, qiymat)
        q._ustun = ustun
        return q

    def __getitem__(self, k):
        return super().__getitem__(self._ustun[k] if isinstance(k, str) else k)

    def keys(self):
        return list(self._ustun)


def _qator_yasa(cur):
    ustun = {c.name: i for i, c in enumerate(cur.description or ())}
    return lambda qiymat: Qator(qiymat, ustun)


def _sql(s):
    s = s.replace("INTEGER PRIMARY KEY AUTOINCREMENT", "SERIAL PRIMARY KEY")
    s = re.sub(r"TIMESTAMP DEFAULT (CURRENT_TIMESTAMP|\(datetime\('now', '\+5 hours'\)\))", lambda m: _VAQT, s)
    return s.replace("?", "%s")


def _par(p):
    return tuple(x.replace("\x00", "") if isinstance(x, str) else x for x in p)


class _Bosh:
    lastrowid = None

    def fetchone(self):
        return None

    def fetchall(self):
        return []


class PgUlanish:
    def __init__(self, conn):
        self._c = conn

    def execute(self, sql, par=()):
        if "CREATE TABLE" in sql:
            if sql in _yaratilgan:
                return _Bosh()
            self._c.execute(_sql(sql))
            self._c.commit()
            _yaratilgan.add(sql)
            return _Bosh()
        return self._c.execute(_sql(sql), _par(par) or None)

    def executemany(self, sql, qatorlar):
        with self._c.cursor() as cur:
            cur.executemany(_sql(sql), [_par(q) for q in qatorlar])

    def oxirgi_id(self):
        return self._c.execute("SELECT lastval()").fetchone()[0]

    def commit(self):
        self._c.commit()

    def rollback(self):
        self._c.rollback()

    def close(self):
        if self._c is not None:
            c, self._c = self._c, None
            if not c.closed:
                c.rollback()
            _pool.putconn(c)


class LiteUlanish(sqlite3.Connection):
    def oxirgi_id(self):
        return self.execute("SELECT last_insert_rowid()").fetchone()[0]


def get_db():
    global _pool, _pid
    if not PG_URL:
        conn = sqlite3.connect(SQLITE, factory=LiteUlanish)
        conn.row_factory = sqlite3.Row
        return conn
    if _pool is None or _pid != os.getpid():  # har bir gunicorn jarayoniga alohida
        from psycopg_pool import ConnectionPool
        _pid = os.getpid()
        _pool = ConnectionPool(PG_URL, min_size=0, max_size=5, max_idle=240, timeout=20, open=True,
                               check=ConnectionPool.check_connection,
                               kwargs={"row_factory": _qator_yasa, "prepare_threshold": None, "connect_timeout": 15})
    conn = PgUlanish(_pool.getconn())
    if has_app_context():
        g.setdefault("ulanishlar", []).append(conn)
    return conn


def yopish(_xato=None):
    """So'rov xato bilan tugasa ham ulanish qaytariladi."""
    for conn in g.pop("ulanishlar", []):
        conn.close()
