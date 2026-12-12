# Google reviews

Draft from 2023. Not maintained.

`urls_scraper.py` searches Google Maps for store links and appends them to `urls.csv`. `reviews_scraper.py` opens those links and builds a review table. The review script reads the first rows of `urls.csv`.

Set `CHROMEDRIVER_PATH` if Selenium Manager cannot find a driver.

```bash
python urls_scraper.py
python reviews_scraper.py
```
