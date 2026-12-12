# datasource-drafts

Showcase of small data-collection drafts from 2023. Nothing here is maintained, and nothing here is a product.

Each folder can be read on its own. Credentials stay in environment variables.

## Projects

- `product-pricing` — brand-site prices in Postgres, and a local grid.
- `rakuten` — Rakuten Ichiba item search into Postgres, plus a Streamlit view.
- `google-reviews` — Google Maps store URLs and reviews.
- `linkedin-scraping` — LinkedIn post text and a sentiment score.
- `rssnews-scraping` — headlines from a news RSS search.
- `open-food` — Open Food Facts and Open Beauty Facts queries.
- `crypto-quandl` — one notebook of a Kraken bitcoin series.
- `spending-time` — one OECD time-use query.
- `db_utils` — shared Postgres and Chrome helpers, plus a one-off column update.

## Environment

`PGUSER` and `PGPASSWORD`. Optional `PGHOST` (default `localhost`) and `PGPORT` (default `5432`).

`CHROMEDRIVER_PATH` when Selenium Manager cannot find a driver.

`LINKEDIN_CREDENTIALS_FILE` is a JSON file with `username` and `password`. `AZURE_TRANSLATOR_CREDENTIALS_FILE` is a JSON file with `subscription_key`, `endpoint`, and `location`. `RAKUTEN_APPLICATION_ID` is the Rakuten application id. The Rakuten loader also reads `RDS_USER`, `RDS_PASSWORD`, `RDS_HOST`, and `RDS_DATABASE`.
