import os
import psycopg2


def require_env(name):
    value = os.environ.get(name, "").strip()
    if not value:
        raise RuntimeError(f"Missing environment variable {name}")
    return value


def main():
    conn = psycopg2.connect(
        database="DWH",
        user=require_env("PGUSER"),
        password=require_env("PGPASSWORD"),
        host=os.environ.get("PGHOST", "localhost").strip() or "localhost",
        port=os.environ.get("PGPORT", "5432").strip() or "5432",
    )
    conn.autocommit = True
    cursor = conn.cursor()

    sql = '''alter table public.f_website_urls
              add column loading_date varchar;'''

    sql = '''update public.f_website_urls
              set loading_date = '2023-06-03';'''

    cursor.execute(sql)
    cursor.close()
    conn.close()


if __name__ == "__main__":
    main()
