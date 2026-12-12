# Rakuten Ichiba

Draft from October 2023. Not maintained.

`loader.py` calls Ichiba Item Search and upserts rows in Postgres. `app.py` is a Streamlit view that calls the API again. `genre_loader.py` looks up one genre id.

Rakuten scheduled `IchibaItem/Search/20220601` on `app.rakuten.co.jp` off on 17 August 2026. `IchibaGenre/Search/20120723` was shut down on 13 May 2026.

Set `RAKUTEN_APPLICATION_ID`. The loader also needs `RDS_USER`, `RDS_PASSWORD`, `RDS_HOST`, and `RDS_DATABASE`.

```bash
python loader.py loccitane 2
streamlit run app.py
```
