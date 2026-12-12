# Database helpers

`env.py` builds a Postgres URL from `PGUSER`, `PGPASSWORD`, `PGHOST`, and `PGPORT`. `chrome.py` starts Chrome, using `CHROMEDRIVER_PATH` when it is set.

`query.py` adds `loading_date` on `public.f_website_urls`, then sets that column to `2023-06-03`. The alter fails if the column is already there. It runs only as a script.

```bash
python query.py
```
