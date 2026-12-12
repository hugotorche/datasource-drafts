# LinkedIn posts

Draft from 2023. Not maintained.

`scraper.py` signs in, searches posts from the last week, and writes an Excel file and a CSV with a VADER sentiment score. `datefunc.py` turns a post id into a date.

`LINKEDIN_CREDENTIALS_FILE` points to a JSON file with `username` and `password`. Set `CHROMEDRIVER_PATH` if needed.

```bash
python scraper.py
```

The call at the bottom of `scraper.py` is the search that runs.
