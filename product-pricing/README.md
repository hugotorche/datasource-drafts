# Product pricing

Draft from 2023. Not maintained.

`loader/prices.js` opens a brand product page, reads the name and the price, and upserts one row per URL in Postgres. `loader/urls/get_urls.py` collects URLs from a sitemap. `server/index.js` serves the rows on `127.0.0.1:8000`. `client/` is a React grid.

The database password comes from `PGPASSWORD`, the user from `PGUSER`. Translation credentials come from `AZURE_TRANSLATOR_CREDENTIALS_FILE`. Set `CHROMEDRIVER_PATH` if Chrome is not on the default path.

```bash
cd loader && npm install && node prices.js japan chanel
cd server && npm install && node index.js
cd client && npm install && npm start
```

`config.yml` and `config-dev.yml` hold the CSS selectors. An upsert on `url` keeps the latest price only.
