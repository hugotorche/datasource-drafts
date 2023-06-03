# https://www.primates.dev/find-all-urls-of-a-website-in-a-few-seconds-python/

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from bs4 import BeautifulSoup as Soup
import pandas as pd
import hashlib
import psycopg2
import os
from sqlalchemy import create_engine
from datetime import datetime

# Connect to DB
with open('/Users/hugotorche/KeyVault/db_pass.txt') as f:
    pwd = f.readlines()[0]
conn_string = f"postgresql://hugotorche:{pwd}@localhost:5432/DWH"
db = create_engine(conn_string)
conn = db.connect()

# Pass the headers you want to retrieve from the xml such as ["loc", "lastmod"]
def parse_sitemap(brand,url,headers):

    # Set chromedriver and get page
    options = Options()
    options.add_experimental_option("detach", True)
    os.environ['PATH'] = "/Users/hugotorche/SeleniumDriver"
    driver = webdriver.Chrome("chromedriver", options=options)
    driver.get(url)
    html = driver.page_source

    # If local HTML file: read next 3 lines: 
    # with open(r'/Users/hugotorche/VSCode/local-bot/product-pricing/loccitane_fr_prod_urls.html', "r") as f:
        # html = f.read()

    # BeautifulSoup to parse the document
    soup = Soup(html,'lxml')

    # find all the <url> tags in the document
    urls = soup.findAll('url')
    sitemaps = soup.findAll('sitemap')
    new_list = ["source"] + headers
    panda_out_total = pd.DataFrame([], columns=new_list)

    if not urls and not sitemaps:
        return 'No urls not sitemaps'

    # Recursive call to the the function if sitemap contains sitemaps
    if sitemaps:
        for u in sitemaps:
            sitemap_url = u.find('loc').string
            panda_recursive = parse_sitemap(sitemap_url, headers)
            panda_out_total = pd.concat([panda_out_total, panda_recursive], ignore_index=True)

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
    panda_out = pd.DataFrame(out, columns= new_list)

    # If recursive then merge recursive dataframe
    if not panda_out_total.empty:
        panda_out = pd.concat([panda_out, panda_out_total], ignore_index=True)
    
    # Save as csv for DB upload
    panda_out['brand'] = brand
    panda_out['sitemap'] = url
    panda_out['loading_date'] = datetime.today().strftime('%Y-%m-%d')
    panda_out.to_csv(f'product-pricing/archives/{brand}_urls.csv', index=False)
    panda_out.to_sql('f_website_urls', con=conn, if_exists='append',index=False,schema='public')

    return panda_out

brand = 'lancome'
url = 'https://www.lancome.fr/sitemap_0-product.xml'

print(parse_sitemap(brand, url,["loc"]))

