"""Project-only PostgreSQL server for local development (D-068).

Runs a separate cluster in `.pgdata/` on port 5433, using the PostgreSQL binaries already
installed on this machine. It never touches any other server or database.

Usage (from the project folder):
    .venv\\Scripts\\python scripts\\db\\localpg.py init     # once: create cluster, user and database
    .venv\\Scripts\\python scripts\\db\\localpg.py start
    .venv\\Scripts\\python scripts\\db\\localpg.py stop
    .venv\\Scripts\\python scripts\\db\\localpg.py status
"""

from __future__ import annotations

import os
import secrets
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / ".pgdata"
ENV_FILE = ROOT / ".env"
PORT = "5433"
ADMIN_USER = "vg_admin"
APP_USER = "vibegalaxy"
APP_DB = "vibegalaxy_dev"
BIN = Path(os.environ.get("VG_PG_BIN", r"S:\PostgreSQL\17\bin"))


def tool(name: str) -> str:
    exe = BIN / (name + ".exe" if os.name == "nt" else name)
    if not exe.exists():
        sys.exit(f"{exe} not found; set VG_PG_BIN to the PostgreSQL bin folder")
    return str(exe)


def read_env() -> dict[str, str]:
    if not ENV_FILE.exists():
        return {}
    pairs = (line.split("=", 1) for line in ENV_FILE.read_text(encoding="utf-8").splitlines() if "=" in line)
    return {k.strip(): v.strip() for k, v in pairs if not k.strip().startswith("#")}


def write_env(values: dict[str, str]) -> None:
    current = read_env()
    current.update(values)
    body = "# Local only. Never commit (see .env.example).\n"
    body += "".join(f"{k}={v}\n" for k, v in current.items())
    ENV_FILE.write_text(body, encoding="utf-8")


def run(cmd: list[str], env: dict[str, str] | None = None) -> None:
    result = subprocess.run(cmd, env={**os.environ, **(env or {})}, check=False)
    if result.returncode != 0:
        sys.exit(f"command failed ({result.returncode}): {Path(cmd[0]).name}")


def psql(sql: str, password: str, db: str = "postgres") -> None:
    run(
        [
            tool("psql"),
            "-h",
            "localhost",
            "-p",
            PORT,
            "-U",
            ADMIN_USER,
            "-d",
            db,
            "-v",
            "ON_ERROR_STOP=1",
            "-q",
            "-c",
            sql,
        ],
        env={"PGPASSWORD": password},
    )


def is_running() -> bool:
    result = subprocess.run([tool("pg_ctl"), "-D", str(DATA), "status"], capture_output=True, check=False)
    return result.returncode == 0


def start() -> None:
    if is_running():
        print("already running")
        return
    # On Windows the server inherits pg_ctl's console handles; detach them or the caller hangs.
    result = subprocess.run(
        [tool("pg_ctl"), "-D", str(DATA), "-l", str(DATA / "server.log"), "-w", "-o", f"-p {PORT}", "start"],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    )
    if result.returncode != 0:
        sys.exit(f"server did not start; see {DATA / 'server.log'}")
    print(f"running on port {PORT}")


def stop() -> None:
    run([tool("pg_ctl"), "-D", str(DATA), "-w", "stop", "-m", "fast"])


def status() -> None:
    subprocess.run([tool("pg_ctl"), "-D", str(DATA), "status"], check=False)


def query(sql: str, password: str) -> str:
    result = subprocess.run(
        [tool("psql"), "-h", "localhost", "-p", PORT, "-U", ADMIN_USER, "-d", "postgres", "-tAc", sql],
        env={**os.environ, "PGPASSWORD": password},
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        sys.exit("query failed: " + result.stderr.strip())
    return result.stdout.strip()


def init() -> None:
    """Create the cluster (once) and make sure the app user and database exist. Safe to rerun."""
    env = read_env()
    if not DATA.exists():
        admin_pw = secrets.token_urlsafe(24)
        with tempfile.NamedTemporaryFile("w", delete=False, encoding="utf-8") as fh:
            fh.write(admin_pw)
            pwfile = fh.name
        try:
            run(
                [
                    tool("initdb"),
                    "-D",
                    str(DATA),
                    "-U",
                    ADMIN_USER,
                    f"--pwfile={pwfile}",
                    "-E",
                    "UTF8",
                    "--locale=C",
                    "--auth=scram-sha-256",
                ]
            )
        finally:
            os.unlink(pwfile)
        with (DATA / "postgresql.conf").open("a", encoding="utf-8") as conf:
            conf.write(f"\nlisten_addresses = 'localhost'\nport = {PORT}\n")
        env = {
            "DJANGO_ENV": "dev",
            "VG_PG_ADMIN_PASSWORD": admin_pw,
            "VG_DB_PASSWORD": secrets.token_urlsafe(24),
        }
    elif "VG_PG_ADMIN_PASSWORD" not in env:
        sys.exit(".pgdata exists but .env has no VG_PG_ADMIN_PASSWORD")
    env.update({"VG_DB_NAME": APP_DB, "VG_DB_USER": APP_USER, "VG_DB_HOST": "localhost", "VG_DB_PORT": PORT})
    env.setdefault("VG_DB_PASSWORD", secrets.token_urlsafe(24))
    write_env(env)
    start()
    admin_pw, app_pw = env["VG_PG_ADMIN_PASSWORD"], env["VG_DB_PASSWORD"]
    if not query(f"SELECT 1 FROM pg_roles WHERE rolname = '{APP_USER}'", admin_pw):  # noqa: S608 - module constants only
        psql(f"CREATE ROLE {APP_USER} LOGIN CREATEDB PASSWORD '{app_pw}'", admin_pw)
    if not query(f"SELECT 1 FROM pg_database WHERE datname = '{APP_DB}'", admin_pw):  # noqa: S608 - module constants only
        psql(f"CREATE DATABASE {APP_DB} OWNER {APP_USER} ENCODING 'UTF8' TEMPLATE template0", admin_pw)
    print(f"OK: local PostgreSQL on port {PORT}, database {APP_DB}, user {APP_USER} (passwords in .env)")


def main() -> None:
    commands = {"init": init, "start": start, "stop": stop, "status": status}
    if len(sys.argv) != 2 or sys.argv[1] not in commands:
        sys.exit("usage: localpg.py init|start|stop|status")
    commands[sys.argv[1]]()


if __name__ == "__main__":
    main()
