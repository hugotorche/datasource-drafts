# Parse sitemap xml file and send the resulting urls to PostgresDB 
# Starting Resource: https://www.primates.dev/find-all-urls-of-a-website-in-a-few-seconds-python/

import sys
from pathlib import Path

from selenium.webdriver.chrome.options import Options
from bs4 import BeautifulSoup as Soup
import pandas as pd
import hashlib
from sqlalchemy import create_engine
from datetime import datetime

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from db_utils.chrome import chrome_driver
from db_utils.env import postgres_url

# Pass the headers you want to retrieve from the xml such as ["loc", "lastmod"]
def parse_sitemap(brand,country,url,headers):

    # Set chromedriver and get page: Request is not enough because we need to activate JS 
    options = Options()
    options.add_experimental_option("detach", True)
    driver = chrome_driver(options)
    driver.get(url)
    html = driver.page_source

    # A saved HTML file can replace driver.page_source here when debugging offline.

    # BeautifulSoup to parse the document
    soup = Soup(html,'lxml')

    # find all the <url> tags in the document
    urls = soup.findAll('url')
    sitemaps = soup.findAll('sitemap')
    new_list = ["source"] + headers
    df_total = pd.DataFrame([], columns=new_list)

    if not urls and not sitemaps:
        return 'No urls not sitemaps'

    # Recursive call to the the function if sitemap contains sitemaps
    if sitemaps:
        for u in sitemaps:
            sitemap_url = u.find('loc').string
            panda_recursive = parse_sitemap(brand, country, sitemap_url, headers)
            df_total = pd.concat([df_total, panda_recursive], ignore_index=True)

    # storage for later...
    out = []

    # Creates a hash of the parent sitemap
    hash_sitemap = hashlib.md5(str(url).encode('utf-8')).hexdigest()

    # Extract the keys we want
    for u in urls:
        values = [hash_sitemap]
        for head in headers:
            loc = None
            loc = u.find(head)
            if not loc:
                loc = "None"
            else:
                loc = loc.string
            values.append(loc)
        out.append(values)
    
    # Creates a dataframe
    df = pd.DataFrame(out, columns= new_list)

    # If recursive then merge recursive dataframe
    if not df_total.empty:
        df = pd.concat([df, df_total], ignore_index=True)
    
    # Df processing
    df['brand'] = brand
    df['sitemap'] = url
    df['loading_date'] = datetime.today().strftime('%Y-%m-%d')
    df['country'] = country
    df = df.drop_duplicates()

    return df

def send_to_db(df, brand):

    db = create_engine(postgres_url("DWH"))
    conn = db.connect()

    df.to_csv(f'archives/{brand}_urls.csv', index=False)
    df.to_sql('f_website_urls', con=conn, if_exists='append',index=False,schema='public')



