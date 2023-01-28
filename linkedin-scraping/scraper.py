from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import os
import json

# Set chromedriver
options = Options()
options.add_experimental_option("detach", True)
os.environ['PATH'] = "/Users/hugotorche/SeleniumDriver"
driver = webdriver.Chrome("chromedriver", options=options)

# Get to LinkedIn home page
driver.get('https://www.linkedin.com/')
driver.implicitly_wait(3)

# Get credentials
linkedin_credentials = json.load(open("/Users/hugotorche/KeyVault/linkedin_credentials.json"))
username = linkedin_credentials['username']
password = linkedin_credentials['password']

# Log in
driver.find_element(By.XPATH, "/html/body/nav/div/a[2]").click()
driver.implicitly_wait(3)
username_inbox = driver.find_element(By.ID, "username")
password_inbox = driver.find_element(By.ID, "password")
username_inbox.send_keys(username)
password_inbox.send_keys(password)
driver.implicitly_wait(3)
driver.find_element(By.XPATH, "/html/body/div/main/div[3]/div[1]/form/div[3]/button").click()

# Skip phone number
try: driver.find_element(By.XPATH, "/html/body/div[2]/div[1]/section/div[2]/div/article/footer/div/div/button").click()
except: pass
