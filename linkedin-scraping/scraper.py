from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import os
import json
from datefunc import convertor
import time

# Set chromedriver
options = Options()
options.add_experimental_option("detach", True)
os.environ['PATH'] = "/Users/hugotorche/SeleniumDriver"
driver = webdriver.Chrome("chromedriver", options=options)
driver.set_window_size(1400, 1400)
wait = WebDriverWait(driver, 20)

# Define some functions
def click(path):
    wait.until(EC.element_to_be_clickable((By.XPATH, path))).click()

def send_keys(path, *args):
    for arg in args:
        wait.until(EC.presence_of_element_located((By.XPATH, path))).send_keys(arg)

# Get to LinkedIn home page
driver.get('https://www.linkedin.com/')

# Get credentials
linkedin_credentials = json.load(open("/Users/hugotorche/KeyVault/linkedin_credentials.json"))
username = linkedin_credentials['username']
password = linkedin_credentials['password']

# Log in
sign_in_path = "/html/body/nav/div/a[2]"
click(sign_in_path)
driver.find_element(By.ID, "username").send_keys(username)
driver.find_element(By.ID, "password").send_keys(password)
final_button_path = "/html/body/div/main/div[3]/div[1]/form/div[3]/button"
click(final_button_path)

# Skip phone number
skip_button_path = "/html/body/div[2]/div[1]/section/div[2]/div/article/footer/div/div/button"
try: driver.find_element(By.XPATH, skip_button_path).click()
except: pass

# Search word
search_bar_path = "/html/body/div[6]/header/div/div/div/div[1]/input"
send_keys(search_bar_path, "L'Occitane", Keys.RETURN)

# All posts
posts_button_path = "/html/body/div[6]/div[3]/div[2]/section/div/nav/div/ul/li[1]/button"
click(posts_button_path)

# Filter on last week
filter_path = "/html/body/div[6]/div[3]/div[2]/section/div/nav/div/div/div/button"
click(filter_path)
last_week_path = "/html/body/div[3]/div/div/div[2]/ul/li[2]/fieldset/div/ul/li[2]/label"
click(last_week_path)
display_button_path = "/html/body/div[3]/div/div/div[3]/div/button[2]"
click(display_button_path)

# Look at one post and get the info
time.sleep(10)
first_post = driver.find_elements(By.CSS_SELECTOR, 'div.pt1.mb2.artdeco-card')[2]
post_id = first_post.find_element(By.TAG_NAME, 'div').get_attribute('data-urn').split(":")[-1]
post_date = convertor(post_id)
post_author = first_post.find_element(By.CSS_SELECTOR, "span.update-components-actor__name.t-14.t-bold.hoverable-link-text.t-black").text
author_job = first_post.find_element(By.CSS_SELECTOR, "span.update-components-actor__description.t-12.t-normal.t-black--light").text
post_text = first_post.find_element(By.CSS_SELECTOR, "div.update-components-text.relative.feed-shared-update-v2__commentary").text
