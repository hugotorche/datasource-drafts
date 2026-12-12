import sys
from pathlib import Path

from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import os
import json

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from db_utils.chrome import chrome_driver
from datefunc import convertor
from datetime import datetime
import time
import pandas as pd
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
analyzer = SentimentIntensityAnalyzer()

# Set chromedriver
options = Options()
options.add_experimental_option("detach", True)
driver = chrome_driver(options)
driver.set_window_size(1400, 1400)
wait = WebDriverWait(driver, 20)

# Define some functions
def click(path):
    wait.until(EC.element_to_be_clickable((By.XPATH, path))).click()

def send_keys(path, *args):
    for arg in args:
        wait.until(EC.presence_of_element_located((By.XPATH, path))).send_keys(arg)

def get_posts(word, number_of_posts):

    # Get to LinkedIn home page
    driver.get('https://www.linkedin.com/')

    # Get credentials
    credentials_file = os.environ.get("LINKEDIN_CREDENTIALS_FILE", "").strip()
    if not credentials_file:
        raise RuntimeError("Missing environment variable LINKEDIN_CREDENTIALS_FILE")
    linkedin_credentials = json.load(open(credentials_file))
    username = linkedin_credentials['username']
    password = linkedin_credentials['password']

    # Log in
    sign_in_path = "/html/body/nav/div/a[2]"
    click(sign_in_path)
    driver.find_element(By.ID, "username").send_keys(username)
    driver.find_element(By.ID, "password").send_keys(password)
    final_button_path = "/html/body/div/main/div[3]/div[1]/form/div[3]/button"
    click(final_button_path)

    # Search word
    search_bar_path = "/html/body/div[6]/header/div/div/div/div[1]/input"
    send_keys(search_bar_path, word, Keys.RETURN)

    # All posts
    bar = wait.until(EC.visibility_of_element_located((By.XPATH, "/html/body/div[6]/div[3]/div[2]/section/div/nav/div/ul")))
    buttons = bar.find_elements(By.TAG_NAME, 'button')
    for button in buttons:
        if button.text == 'Posts':
            button.click()
            break

    # Filter on last week
    filter_path = "/html/body/div[6]/div[3]/div[2]/section/div/nav/div/div/div/button"
    click(filter_path)
    last_week_path = "/html/body/div[3]/div/div/div[2]/ul/li[2]/fieldset/div/ul/li[2]/label"
    click(last_week_path)
    display_button_path = "/html/body/div[3]/div/div/div[3]/div/button[2]"
    click(display_button_path)
    time.sleep(5)

    # Scroll down to bottom
    x = 0
    while x < ((number_of_posts/10)):
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(5)
        x = x + 1
        
    # Wait and init target DataFrame
    cols = ['post_id', 'post_date', 'post_author', 'author_type', 'author_title', 'post_text', 'post_sentiment', 'load_date']
    df = pd.DataFrame(data=None, columns=cols)

    # Loop through first posts
    for i in range(0, number_of_posts):
        post = driver.find_elements(By.CSS_SELECTOR, 'div.pt1.mb2.artdeco-card')[i]

        post_id = post.find_element(By.TAG_NAME, 'div').get_attribute('data-urn').split(":")[-1]
        post_date = convertor(post_id)
        load_date = datetime.today().strftime('%Y%m%d')

        post_author = post.find_element(By.CSS_SELECTOR, "span.update-components-actor__name.t-14.t-bold.hoverable-link-text.t-black").text
        author_title = post.find_element(By.CSS_SELECTOR, "span.update-components-actor__description.t-12.t-normal.t-black--light").text
        author_type = 'Company' if 'followers' in author_title else 'Profile'
            
        post_text = post.find_element(By.CSS_SELECTOR, "div.update-components-text.relative.feed-shared-update-v2__commentary").text
        post_sentiment = analyzer.polarity_scores(post_text)['compound']

        lst = [post_id, post_date, post_author, author_type, author_title, post_text, post_sentiment, load_date]
        df_i = pd.DataFrame([lst], columns=cols)
        df =  pd.concat([df, df_i])

    # Save DataFrame
    word = word.lower().replace("'", "")
    df.to_excel(f'linkedin_{word}_{load_date}.xlsx', index=False)
    df.to_csv(f'linkedin_{word}_{load_date}.csv', index=False, sep='*', encoding="utf-8-sig")

get_posts("L'Occitane", 60)
