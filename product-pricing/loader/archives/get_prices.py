# Too slow => Use puppeteer instead
from sqlalchemy import create_engine
import pandas as pd
import sys
from pathlib import Path

from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from db_utils.chrome import chrome_driver
from db_utils.env import postgres_url

# Note L'Occitane uses a slide puzzle captcha: 
# Change IP or find a way to resolve it 

# Set chromedriver: Request is not enough because we need to activate JS 
options = Options()
options.add_experimental_option("detach", True)
driver = chrome_driver(options)
driver.set_window_size(1400, 1400)
wait = WebDriverWait(driver, 2)

db = create_engine(postgres_url("DWH"))
conn = db.connect()
  
# Send DB query
sql = '''select *
         from public.f_website_urls
         where brand = 'chanel'
         and country = 'japan';'''
df_db = pd.read_sql_query(sql, conn)
df_db = df_db[~df_db["loc"].str.contains('look')].reset_index()

# Init target DataFrame
cols = ['product', 'price']
df = pd.DataFrame(data=None, columns=cols)

for i in range(0,2):

    # Get product and price
    product = df_db['loc'][i]
    driver.get(product)
    try: 
        price = wait.until(EC.visibility_of_element_located((By.CLASS_NAME, "product-details__price"))).text
    except: price = 'Not identified'

    lst = [product, price]
    df_i = pd.DataFrame([lst], columns=cols)
    df =  pd.concat([df, df_i])
print(df)


