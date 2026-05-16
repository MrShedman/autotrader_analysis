
import os

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium_stealth import stealth
from fake_useragent import FakeUserAgent
from bs4 import BeautifulSoup

import proxy
from car import Car

class Scraper:
    def __init__(self, car : Car) -> None:
        self.car = car
        self.free_proxies = proxy.get_proxies()
        self.driver = None
        self.create_driver()

        self.advert_wait_condition = (By.CSS_SELECTOR, "div[data-testid='advertCard']")

    def create_driver(self, proxy = None):
        if self.driver is not None:
            self.driver.quit()

        options = webdriver.ChromeOptions()
        options.add_argument("start-maximized")
        options.add_argument("--headless")
        if proxy:
            options.add_argument('--proxy-server={}'.format(proxy))
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)

        self.driver = webdriver.Chrome(options=options)

        stealth(self.driver,
            languages=["en-US", "en"],
            vendor="Google Inc.",
            platform="Win32",
            webgl_vendor="Intel Inc.",
            renderer="Intel Iris OpenGL Engine",
            fix_hairline=True,
        )

    def set_random_user_agent(self):
        ua = FakeUserAgent(browsers=['chrome']).random
        self.driver.execute_cdp_cmd('Network.setUserAgentOverride', {"userAgent": ua})

    def get_parsed_url(self, url, timeout_seconds = 10):
        self.set_random_user_agent()

        self.driver.get(url)

        wait_method = EC.visibility_of_element_located(self.advert_wait_condition)
        wait = WebDriverWait(self.driver, timeout_seconds, poll_frequency=0.1).until(wait_method)

        return BeautifulSoup(self.driver.page_source, 'html.parser')

    def format_url(self, make, model, price_from, price_to, page):
        return (f'https://www.autotrader.co.uk/car-search?'
                f'advertising-location=at_cars'
                # f'&body-type={body_type}'
                f'&make={make}'
                f'&model={model}'
                f'&price-from={price_from}&price-to={price_to}'
                f'&page={page}'
                f'&postcode=SN16%200BH&sort=price-asc')

    def get_page_count(self, price_from, price_to):
        url = self.format_url(self.car.make, 
                              self.car.model, 
                            #   self.car.body_type, 
                              price_from, price_to, 
                              1)
        
        try:
            soup = self.get_parsed_url(url)
        except:
            return 0
        else:
            pagination = soup.find('p', attrs={'data-testid' : 'pagination-show'}).text
            pagination = pagination.replace("Page 1 of ", "")
            pagination = pagination.replace(",", "")
            return int(pagination)

    def get_search_price_ranges(self):
        def _chunkify_price_range(price_search_ranges, price_from, price_to):
            num_pages = self.get_page_count(price_from, price_to)

            if num_pages > 90:
                middle = int((price_from + price_to) / 2)
                _chunkify_price_range(price_search_ranges, price_from, middle)
                _chunkify_price_range(price_search_ranges, middle + 1, price_to)
            else:
                price_search_ranges.append((price_from, price_to, num_pages))

        price_search_ranges = []
        _chunkify_price_range(price_search_ranges, 0, 100000)
        return price_search_ranges
    
    def start(self, data_dir):
        if not os.path.exists(data_dir):
            os.makedirs(data_dir)

        price_search_ranges = self.get_search_price_ranges()
        print(price_search_ranges)

        data_count = 0

        for price_from, price_to, num_pages in price_search_ranges:

            print(f"Price from £{price_from} to £{price_to}")

            for page in range(1, num_pages + 1):

                print(f"{data_count}, Page {page} out of {num_pages}")

                url = self.format_url(self.car.make, 
                                      self.car.model, 
                                    #   self.car.body_type, 
                                      price_from, price_to, 
                                      page)

                soup = self.get_parsed_url(url)

                filename = os.path.join(data_dir, f"scraped_data_{data_count:04}.txt")

                with open(filename, "w") as file:
                    file.write(soup.prettify())
                
                data_count += 1

            # close and create new driver to limit any sort of memory leak
            self.create_driver()