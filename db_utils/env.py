import os

from sqlalchemy.engine import URL


def require_env(name):
    value = os.environ.get(name, "").strip()
    if not value:
        raise RuntimeError(f"Missing environment variable {name}")
    return value


def postgres_url(database):
    return URL.create(
        "postgresql",
        username=require_env("PGUSER"),
        password=require_env("PGPASSWORD"),
        host=os.environ.get("PGHOST", "localhost").strip() or "localhost",
        port=int(os.environ.get("PGPORT", "5432").strip() or "5432"),
        database=database,
    )
