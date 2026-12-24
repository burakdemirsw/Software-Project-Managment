"""Database connection layer.

Two engines are supported:
- "mssql" (default): Microsoft SQL Server via pyodbc. Default target is
  (localdb)\\MSSQLLocalDB, database "ClinicAppointmentDB". Change it with the
  environment variables CLINIC_DB_SERVER and CLINIC_DB_NAME.
- "sqlite": a single SQLite file (used for the online demo and CI). Set
  CLINIC_DB_ENGINE=sqlite. The file is instance/<DB_NAME>.sqlite3 unless
  CLINIC_SQLITE_PATH is set. The SQL in the modules is written for SQL Server;
  _sqlite_sql() translates the few SQL Server-only parts.

Every request opens one connection (stored in flask.g) and closes it at the
end of the request. Rows are returned as Python dicts.
"""
import os
import re
import sqlite3
from datetime import date, datetime
from pathlib import Path

import click
from flask import current_app, g

try:
    import pyodbc
except ImportError:          # the SQLite demo does not need the ODBC driver
    pyodbc = None

DB_DIR = Path(__file__).resolve().parent.parent / "database"
IntegrityError = (sqlite3.IntegrityError,) + ((pyodbc.IntegrityError,) if pyodbc else ())
DbError = (sqlite3.Error,) + ((pyodbc.Error,) if pyodbc else ())

# SQLite: store dates as ISO text and read DATE / DATETIME2 columns back as Python objects,
# so the rest of the code gets the same types as with pyodbc.
sqlite3.register_adapter(date, lambda d: d.isoformat())
sqlite3.register_adapter(datetime, lambda d: d.isoformat(" "))
sqlite3.register_converter("DATE", lambda b: date.fromisoformat(b.decode()))
sqlite3.register_converter("DATETIME2", lambda b: datetime.fromisoformat(b.decode()))

_WEEKDAYS = "Sunday Monday Tuesday Wednesday Thursday Friday Saturday".split()


def _sqlite_sql(sql):
    """Translate the SQL Server-only parts used in this app into SQLite."""
    sql = re.sub(r"\s*OUTPUT INSERTED\.id", "", sql)
    sql = sql.replace("SYSDATETIME()", "datetime('now', 'localtime')")
    # DATEPART(weekday, x): Sunday = 1 ... Saturday = 7 (SQL Server default)
    sql = re.sub(r"DATEPART\(weekday, ([\w.]+)\)", r"(CAST(strftime('%w', \1) AS INTEGER) + 1)", sql)
    sql = re.sub(r"DATENAME\(weekday, ([\w.]+)\)",
                 lambda m: "CASE strftime('%w', {0}) ".format(m.group(1))
                 + " ".join(f"WHEN '{i}' THEN '{n}'" for i, n in enumerate(_WEEKDAYS)) + " END", sql)
    sql = re.sub(r"LEFT\(([\w.]+), (\d+)\) \+ ('[^']*')", r"substr(\1, 1, \2) || \3", sql)
    sql = re.sub(r"LEFT\(([\w.]+), (\d+)\)", r"substr(\1, 1, \2)", sql)
    top = re.match(r"\s*SELECT TOP (\d+) ", sql)
    if top:
        sql = "SELECT " + sql[top.end():] + f" LIMIT {top.group(1)}"
    return sql


def _sqlite_script(text):
    """Turn a SQL Server data script (seed.sql) into a SQLite script."""
    text = re.sub(r"^\s*GO\s*$", "", text, flags=re.MULTILINE | re.IGNORECASE)
    text = text.replace("dbo.", "")
    return re.sub(r"\bN'", "'", text)


def _engine():
    return current_app.config.get("DB_ENGINE", "mssql").lower()


def _sqlite_path():
    cfg = current_app.config
    if cfg.get("SQLITE_PATH"):
        return Path(cfg["SQLITE_PATH"])
    return Path(current_app.instance_path) / f"{_db_name()}.sqlite3"


class _SqliteConnection:
    """Small wrapper so SQLite looks like the pyodbc connection the modules expect."""

    def __init__(self, path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.raw = sqlite3.connect(path, detect_types=sqlite3.PARSE_DECLTYPES)
        self.raw.execute("PRAGMA foreign_keys = ON")
        self.last_id = None

    def cursor(self):
        return _SqliteCursor(self)

    def commit(self):
        self.raw.commit()

    def rollback(self):
        self.raw.rollback()

    def close(self):
        self.raw.close()


class _SqliteCursor:
    def __init__(self, conn):
        self.conn = conn
        self.cur = conn.raw.cursor()
        self.returning_id = False

    def execute(self, sql, params=()):
        self.returning_id = "OUTPUT INSERTED.id" in sql
        self.cur.execute(_sqlite_sql(sql), params)
        return self

    @property
    def description(self):
        return self.cur.description

    @property
    def rowcount(self):
        return self.cur.rowcount

    def fetchone(self):
        if self.returning_id:          # emulate "OUTPUT INSERTED.id"
            self.returning_id = False
            return (self.cur.lastrowid,)
        return self.cur.fetchone()

    def fetchall(self):
        return self.cur.fetchall()


def _driver():
    installed = pyodbc.drivers()
    for name in ("ODBC Driver 17 for SQL Server", "ODBC Driver 18 for SQL Server", "SQL Server"):
        if name in installed:
            return name
    raise RuntimeError("No SQL Server ODBC driver found. Install 'ODBC Driver 17 for SQL Server'.")


def connection_string(server, database):
    if pyodbc is None:
        raise RuntimeError("pyodbc is not installed. Install it, or set CLINIC_DB_ENGINE=sqlite.")
    driver = _driver()
    extra = "Encrypt=no;" if driver.endswith("18 for SQL Server") else ""
    return (f"Driver={{{driver}}};Server={server};Database={database};"
            f"Trusted_Connection=yes;{extra}")


def _connect(database=None):
    cfg = current_app.config
    if _engine() == "sqlite":
        return _SqliteConnection(_sqlite_path())
    return pyodbc.connect(connection_string(cfg["DB_SERVER"], database or cfg["DB_NAME"]),
                          autocommit=database == "master")


def get_db():
    """Return the connection for the current request (open it if needed)."""
    if "db" not in g:
        g.db = _connect()
    return g.db


def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


# ------------------------------------------------------------------ helpers
def query_all(sql, params=()):
    cur = get_db().cursor().execute(sql, params)
    cols = [c[0] for c in cur.description]
    return [dict(zip(cols, r)) for r in cur.fetchall()]


def query_one(sql, params=()):
    rows = query_all(sql, params)
    return rows[0] if rows else None


def scalar(sql, params=()):
    return get_db().cursor().execute(sql, params).fetchone()[0]


def execute(sql, params=()):
    """Run INSERT/UPDATE/DELETE and commit. Returns the number of changed rows."""
    db = get_db()
    try:
        count = db.cursor().execute(sql, params).rowcount
        db.commit()
        return count
    except DbError:
        db.rollback()
        raise


def insert(sql, params=()):
    """Run an INSERT that has 'OUTPUT INSERTED.id'. Returns the new id."""
    db = get_db()
    try:
        new_id = db.cursor().execute(sql, params).fetchone()[0]
        db.commit()
        return new_id
    except DbError:
        db.rollback()
        raise


# ------------------------------------------------------------------ setup
def run_script(path):
    """Run a .sql file that uses GO as batch separator."""
    db = get_db()
    text = Path(path).read_text(encoding="utf-8")
    if _engine() == "sqlite":
        db.raw.executescript(_sqlite_script(text))
        db.commit()
        return
    for batch in re.split(r"^\s*GO\s*$", text, flags=re.MULTILINE | re.IGNORECASE):
        if batch.strip():
            db.cursor().execute(batch)
    db.commit()


def _db_name():
    name = current_app.config["DB_NAME"]
    if not re.fullmatch(r"\w+", name):
        raise ValueError("Invalid database name")
    return name


def create_database():
    """Create the database on the server if it does not exist."""
    name = _db_name()
    if _engine() == "sqlite":
        return                       # the file is created on first connect
    master = _connect("master")
    master.cursor().execute(f"IF DB_ID('{name}') IS NULL CREATE DATABASE [{name}]")
    master.close()


def drop_database():
    """Delete the database (used by the automated tests)."""
    close_db()
    name = _db_name()
    if _engine() == "sqlite":
        path = _sqlite_path()
        if path.exists():
            path.unlink()
        return
    master = _connect("master")
    master.cursor().execute(
        f"IF DB_ID('{name}') IS NOT NULL BEGIN "
        f"ALTER DATABASE [{name}] SET SINGLE_USER WITH ROLLBACK IMMEDIATE; "
        f"DROP DATABASE [{name}]; END")
    master.close()


def init_db():
    """Create the database and all tables (old data is deleted)."""
    close_db()
    create_database()
    run_script(DB_DIR / ("schema_sqlite.sql" if _engine() == "sqlite" else "schema.sql"))


def seed_db():
    run_script(DB_DIR / "seed.sql")


@click.command("init-db")
@click.option("--seed", is_flag=True, help="Also insert sample data.")
def init_db_command(seed):
    """Create the database tables."""
    init_db()
    cfg = current_app.config
    where = _sqlite_path() if _engine() == "sqlite" else cfg["DB_SERVER"]
    click.echo(f"Database '{cfg['DB_NAME']}' created on {where}.")
    if seed:
        seed_db()
        click.echo("Sample data inserted.")


def auto_init_sqlite(app):
    """Online demo: create and seed the SQLite file on start-up if it does not exist yet."""
    with app.app_context():
        if _engine() == "sqlite" and not _sqlite_path().exists():
            init_db()
            seed_db()
            close_db()


def init_app(app):
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
    if os.environ.get("CLINIC_AUTO_INIT") == "1" and not app.config.get("TESTING"):
        auto_init_sqlite(app)
