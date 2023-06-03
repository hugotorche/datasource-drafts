from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from bs4 import BeautifulSoup as Soup
import pandas as pd
import hashlib
import os

# Pass the headers you want to retrieve from the xml such as ["loc", "lastmod"]
def parse_sitemap(url,headers):

    # Set chromedriver and get page
    options = Options()
    options.add_experimental_option("detach", True)
    os.environ['PATH'] = "/Users/hugotorche/SeleniumDriver"
    driver = webdriver.Chrome("chromedriver", options=options)
    driver.get(url)
    html = driver.page_source

    # BeautifulSoup to parse the document
    soup = Soup(html,'lxml')

    # find all the <url> tags in the document
    urls = soup.findAll('url')
    sitemaps = soup.findAll('sitemap')
    new_list = ["Source"] + headers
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

    return panda_out

print(parse_sitemap('https://fr.loccitane.com/sitemap_0-product.xml',["loc", "lastmod"]))
