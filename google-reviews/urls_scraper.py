from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import pandas as pd
import time
import os

options = Options()
options.add_experimental_option("excludeSwitches", ["enable-logging"])
# options.add_argument("--headless")
os.environ['PATH'] = r"/Users/hugotorche/SeleniumDriver"
driver = webdriver.Chrome("chromedriver",options=options)
driver.set_window_size(900, 900)

brands = ["DIOR","CHANEL","L'OCCITANE"]

location = "TOKYO"

# df = pd.read_excel('urls.xlsx',index_col=[0])
# print('Total number of stores: ',df.shape[0])

df = pd.DataFrame({'Store Brand': [], 'Store Name': [], 'Store Url': []}) # run this line if first time

for brand in brands:

    print(brand)
    landing_page = 'https://www.google.com/maps/search/' + brand + ' ' + location
    driver.get(landing_page)

    try:
        accept_all = driver.find_element(By.XPATH,"""//*[@id="yDmH0d"]/c-wiz/div/div/div/div[2]/div[1]/div[3]/div[1]/div[2]/form[1]/div/div/button""")
        driver.execute_script("arguments[0].click();", accept_all)
    except: pass

    time.sleep(0.3)

    store_dict = {'Store Brand': brand, 'Store Name': [], 'Store Url': []}

    try:
        time.sleep(0.3)
        # Scroll as many times as necessary to load all stores
        scrollable_div = driver.find_element(By.XPATH,"""//*[@id="QA0Szd"]/div/div/div[1]/div[2]/div/div[1]/div/div/div[2]/div[1]""")

        for i in range(0, 20):
            driver.execute_script('arguments[0].scrollTop = arguments[0].scrollHeight', scrollable_div)
            time.sleep(0.6)

        # Number of stores of the page
        stores = driver.find_elements(By.CLASS_NAME, "hfpxzc")
        print("Brand Stores: ", len(stores))

        for store in stores:
            store_name = store.get_attribute('aria-label')
            store_url = store.get_attribute('href')

            # Check if we already have the url in the data
            if (df['Store Url'].eq(store_url)).any():
                continue
            else:
                store_dict['Store Name'].append(store_name)
                store_dict['Store Url'].append(store_url)
                time.sleep(0.3)

    except: time.sleep(0.3)

    subdf = pd.DataFrame(store_dict)
    print("Not in Dataset: ",subdf.shape[0])

    df = pd.concat([df,subdf])
    print('New number of stores: ', df.shape[0])

# Processing
df = df.drop_duplicates(subset=['Store Url'])
df = df.reset_index(drop=True)

print('Final number of stores: ', df.shape[0])

df.to_excel('google-reviews/urls.xlsx')