import os

from selenium import webdriver
from selenium.webdriver.chrome.service import Service


def chrome_driver(options):
    driver_path = os.environ.get("CHROMEDRIVER_PATH", "").strip()
    if driver_path:
        return webdriver.Chrome(service=Service(executable_path=driver_path), options=options)
    return webdriver.Chrome(options=options)
