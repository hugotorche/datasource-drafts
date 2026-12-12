# bot

## Rakuten Ichiba loader

October 2023 experiment, in `rakuten/`. Not maintained.

The item search calls `IchibaItem/Search/20220601` on `app.rakuten.co.jp`. Rakuten scheduled that endpoint off on 17 August 2026. The genre call uses `IchibaGenre/Search/20120723`, shut down on 13 May 2026.

The RDS instance this loader wrote to has been deleted. The database password and the Rakuten application id are no longer in the source. Set `RDS_USER`, `RDS_PASSWORD`, `RDS_HOST`, `RDS_DATABASE`, and `RAKUTEN_APPLICATION_ID` in the environment if you run it.

This folder is not a product. Do not publish price tables from it.