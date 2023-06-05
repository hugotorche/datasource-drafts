from sqlalchemy import create_engine
import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import os

# Note L'Occitane uses a slide puzzle captcha: 
# Change IP or find a way to resolve it 

# Set chromedriver: Request is not enough because we need to activate JS 
options = Options()
options.add_experimental_option("detach", True)
os.environ['PATH'] = "/Users/hugotorche/SeleniumDriver"
driver = webdriver.Chrome("chromedriver", options=options)
driver.set_window_size(1400, 1400)
wait = WebDriverWait(driver, 2)

# Connect to DB
with open('/Users/hugotorche/KeyVault/db_pass.txt') as f:
    pwd = f.readlines()[0]
conn_string = f"postgresql://hugotorche:{pwd}@localhost:5432/DWH"
db = create_engine(conn_string)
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

    # Get product and price https://www.chanel.com/jp/fashion/p/AS4231B1308194305/small-flap-bag-lambskin-gold-tone-metal/#disclaimer-text
    product = df_db['loc'][i]
    driver.get(product)
    try: 
        price = wait.until(EC.visibility_of_element_located((By.CLASS_NAME, "product-details__price"))).text
    except: price = 'Not identified'

    lst = [product, price]
    df_i = pd.DataFrame([lst], columns=cols)
    df =  pd.concat([df, df_i])
print(df)


