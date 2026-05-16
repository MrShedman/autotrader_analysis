
import os
import time
import pickle

from selenium import webdriver
from selenium.webdriver.common.by import By

proxy_filename = 'proxies.pkl'

def create_driver():
    options = webdriver.ChromeOptions()
    options.add_argument("start-maximized")
    options.add_argument("--headless")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    driver = webdriver.Chrome(options=options)
    return driver

def download_free_proxies(driver):
    driver.get('https://sslproxies.org')

    table = driver.find_element(By.TAG_NAME, 'table')
    thead = table.find_element(By.TAG_NAME, 'thead').find_elements(By.TAG_NAME, 'th')
    tbody = table.find_element(By.TAG_NAME, 'tbody').find_elements(By.TAG_NAME, 'tr')

    headers = []
    for th in thead:
        headers.append(th.text.strip())

    proxies = []
    for tr in tbody:
        proxy_data = {}
        tds = tr.find_elements(By.TAG_NAME, 'td')

        for i in range(len(headers)):
            proxy_data[headers[i]] = tds[i].text.strip()
        proxies.append(proxy_data["IP Address"] + ":" + proxy_data["Port"])
    
    return proxies

def create_proxy_db():
    driver = create_driver()
    proxies = download_free_proxies(driver)
    with open(proxy_filename, 'wb') as file:
        pickle.dump(proxies, file)
    return proxies

def load_proxy_db():
    with open(proxy_filename, 'rb') as file:
        return pickle.load(file)

def is_db_old():
    current_time = time.time()
    proxy_db_time = os.path.getmtime(proxy_filename)

    db_old_time = 30 * 60

    return current_time - proxy_db_time > db_old_time

def get_proxies():
    if os.path.exists(proxy_filename):
        if is_db_old():
            print("Proxy db is old, creating new one")
            return create_proxy_db()
        else:
            print("Loading proxy db")
            return load_proxy_db()
    else:
        print("Proxy db doesn't exist, creating new one")
        return create_proxy_db()