from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException
import time
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime
from dateutil.relativedelta import relativedelta
import re
import os

options = Options()
options.add_experimental_option("excludeSwitches", ["enable-logging"])
# options.add_argument("--headless")
os.environ['PATH'] = r"/Users/hugotorche/SeleniumDriver"
driver = webdriver.Chrome("chromedriver",options=options)
driver.set_window_size(900, 900)
wait = WebDriverWait(driver, 10)

urls = pd.read_csv("google-reviews/urls.csv").head()
print(urls)
# df = pd.read_csv('/Users/hugotorche/PycharmProjects/GoogleMapsReviews/reviews.csv')
# print('Total number of reviews: ',df.shape[0])

rev_dict = {'Pilot Date': [], 'Review Store': [], 'Review Id': [], 'Review User': [],
            'Review Rate': [], 'Review Time': [], 'Review Date': [], 'Review Text': [],
            'Review Sentiment': [], 'Review Sentiment Cat': []}
df = pd.DataFrame(rev_dict)

today = datetime.today().strftime('%Y-%m')
today = datetime.strptime(today, '%Y-%m')
today = today.date()

for i in range(0, 1): # urls['Store Url'].shape[0]):

    print(f"Store n°{i}: {urls['Store Name'][i]}")
    driver.get(urls['Store Url'][i])
    time.sleep(0.5)

    try:
        accept_all = driver.find_element(By.XPATH,"""//*[@id="yDmH0d"]/c-wiz/div/div/div/div[2]/div[1]/div[3]/div[1]/div[2]/form[1]/div/div/button""")
        driver.execute_script("arguments[0].click();", accept_all)
    except: pass

    try:
        # button_reviews = driver.find_element(By.XPATH,"""//*[@id="QA0Szd"]/div/div/div[1]/div[2]/div/div[1]/div/div/div[3]/div/div/button[2]""")
        button_reviews = driver.find_element(By.XPATH,"""/html/body/div[1]/div[3]/div[9]/div[9]/div/div/div[1]/div[2]/div/div[1]/div/div/div[3]/div/div/button[2]""")
        
        driver.execute_script("arguments[0].click();", button_reviews)

    except NoSuchElementException:
        continue

    time.sleep(0.5)
    # WebDriverWait(driver, 30).until(EC.visibility_of_element_located(
        # (By.XPATH, """/html/body/div[3]/div[9]/div[9]/div/div/div[1]/div[2]/div/div[1]/div/div/div[3]/div[2]/div/div[2]/div[2]""")))

    # Find the total number of reviews
    total_number_of_reviews = wait.until(EC.presence_of_element_located(
            (By.XPATH, '/html/body/div[1]/div[3]/div[9]/div[9]/div/div/div[1]/div[2]/div/div[1]/div/div/div[2]/div[2]/div/div[2]/div[3]')
        ))
    
    # total_number_of_reviews = driver.find_element(By.XPATH,"""/html/body/div[3]/div[9]/div[9]/div/div/div[1]/div[2]/div/div[1]/div/div/div[3]/div[2]/div/div[2]/div[2]""")
    total_number_of_reviews = int(total_number_of_reviews.text.replace('reviews','').encode('ascii', 'ignore'))

    print("Total Number of Reviews: ", total_number_of_reviews)

    # Find scroll layout
    scrollable_div = driver.find_element(By.XPATH,"""//*[@id="QA0Szd"]/div/div/div[1]/div[2]/div/div[1]/div/div/div[2]""")

    # Scroll as many times as necessary to load all reviews
    for i in range(0,(round(total_number_of_reviews/9))):
        driver.execute_script('arguments[0].scrollTop = arguments[0].scrollHeight',scrollable_div)
        time.sleep(0.5)

    time.sleep(0.5)
    response = BeautifulSoup(driver.page_source, 'html.parser')

    # reviews = response.find_all('div', class_='jftiEf fontBodyMedium')
    reviews = response.select('div[class*="jftiEf"]')
    print("Reviews to be retrieved: ", len(reviews))
    store = driver.find_element(By.XPATH, """/html/head/meta[8]""").get_attribute('content')

    # Test suisse stores
    if 'Suisse' in store:
        continue
    else:
        y = 0
        for result in reviews:
            review_id = result.attrs['data-review-id']
            if (df['Review Id'].eq(review_id)).any():
                continue
            else:
                y = y + 1
                review_user = result.find('div',class_='d4r55').text
                review_rate = result.find('span', class_='kvMYJc')["aria-label"][1]
                review_time = result.find('span',class_='rsqaWe').text
                review_text = result.find('span',class_='wiI7pd').text
                review_sentiment = 0
                review_sentiment_cat = ""

                if review_sentiment > 0:
                    review_sentiment_cat = 'positive'
                elif review_sentiment < 0:
                    review_sentiment_cat = 'negative'
                else: review_sentiment_cat = 'neutral'

                prenumber = review_time.replace('un ', '1')
                prenumber = review_time.replace('une ', '1')
                number = re.sub("[^0-9]", "", review_time)

                if number == '':
                    number = 0
                else: number = int(number)

                if "mois" in review_time:
                    review_date = today - relativedelta(months=number)
                elif "an" in review_time:
                    review_date = today - relativedelta(years=number)
                else: review_date = today
                review_date = review_date.strftime('%Y-%m')

                rev_dict['Pilot Date'].append(today)
                rev_dict['Review Store'].append(store)
                rev_dict['Review Id'].append(review_id)
                rev_dict['Review User'].append(review_user)
                rev_dict['Review Rate'].append(review_rate)
                rev_dict['Review Time'].append(review_time)
                rev_dict['Review Date'].append(review_date)
                rev_dict['Review Text'].append(review_text)
                rev_dict['Review Sentiment'].append(review_sentiment)
                rev_dict['Review Sentiment Cat'].append(review_sentiment_cat)

            time.sleep(0.5)

        print('New reviews: ', y)

subdf = pd.DataFrame(rev_dict)
df = pd.concat([df,subdf])

# Processing
df = df.drop_duplicates(subset=['Review Id'])
df = df.reset_index(drop=True)

print('Total number of reviews: ',df.shape[0])

df.to_csv('google-reviews/reviews.csv', index=False)
