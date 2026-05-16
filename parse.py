
import os
import re
from dataclasses import dataclass
from datetime import datetime

import pandas as pd
from bs4 import BeautifulSoup

from car import Car

def files_in_path_end_with(path, end_with):
    filenames = []

    for file in os.listdir(path):
        if file.endswith(end_with):
            filenames.append(os.path.join(path, file))

    return sorted(filenames)

@dataclass
class CarAdvert:
    title = ""
    subtitle = ""
    price = 0
    year = 0
    body_type = ""
    mileage = 0
    engine_size = 0.0
    horse_power = 0
    transmission = ""
    fuel_type = ""
    num_owners = 0
    service_history = ""

def parse_year(car_advert, text):
    car_advert.year = int(text[:4])

def parse_body_type(car_advert, text):
    car_advert.body_type = text

def parse_mileage(car_advert, text):
    text = text.replace("miles", "")
    text = text.replace(",", "")
    text = text.replace(".", "")
    car_advert.mileage = int(text)

def parse_engine_size(car_advert, text):
    car_advert.engine_size = float(text[:-1])

def parse_horse_power(car_advert, text):
    car_advert.horse_power = int(text[:3])

def parse_transmission(car_advert, text):
    car_advert.transmission = text

def parse_fuel_type(car_advert, text):
    car_advert.fuel_type = text

def parse_owners(car_advert, text):
    car_advert.num_owners = int(text[0])

def parse_service_history(car_advert, text):
    if "full" in text.lower():
        car_advert.service_history = "full"
    elif "part" in text.lower():
        car_advert.service_history = "part"
    else:
        car_advert.service_history = ""

def strip_empty_lines(input):
    string_list=input.splitlines()
    output = "".join(string_list)
    return output

def remove_adverts(soup):
    parents = soup.find_all('span', attrs={"data-testid" : "LEASING_LISTING"})

    for p in parents:
        if "You may also like" in p.text:
            p.parent.decompose()

def parse_price(element):
    element_text = element.find(text=re.compile('£'))
    price = strip_empty_lines(element_text).strip()[1:]
    price = price.replace(",", "")
    price = price.replace(".", "")
    
    try:
        price = int(price)
    except:
        return None
    else:
        return price
    
def parse_title(element):
    try:
        title = element.find('p', attrs={"data-testid" : "search-listing-subtitle"}).text
    except:
        return ""
    else:
        title = strip_empty_lines(title).strip()
        return title

def parse_subtitle(element):
    try:
        subtitle = element.find('p', attrs={"data-testid" : "search-listing-attention-grabber"}).text
    except:
        return ""
    else:
        subtitle = strip_empty_lines(subtitle).strip()
        return subtitle
        
def get_listing_specs(element):
    listing_spec_elements = element.find('ul', attrs={"data-testid" : "search-listing-specs"})
    spec_elements = listing_spec_elements.find_all('li')

    spec_strs = []
    for spec in spec_elements:
        spec_strs.append(strip_empty_lines(spec.text).strip())

    return spec_strs

class Parser:
    def __init__(self, car : Car) -> None:
        self.car = car

        self.spec_parsers = [parse_year,
                             parse_body_type,
                             parse_mileage,
                             parse_engine_size,
                             parse_horse_power,
                             parse_transmission,
                             parse_fuel_type,
                             parse_owners,
                             parse_service_history]
        
    def parse_adverts(self, page):
        soup = BeautifulSoup(page, 'html.parser')
        
        remove_adverts(soup)

        advert_elements = soup.find_all('div', attrs={'data-testid' : 'advertCard'})

        cars = []

        for advert_element in advert_elements:
            car = CarAdvert()

            car.price = parse_price(advert_element)
            if car.price is None:
                continue

            car.title = parse_title(advert_element)
            if not car.title:
                continue

            car.subtitle = parse_subtitle(advert_element)

            for parser, spec, in zip(self.spec_parsers, get_listing_specs(advert_element)):
                try:
                    parser(car, spec)
                except:
                    pass

            cars.append(car)
        return cars

    def create_dataframe(self):
        data_dir = self.car.get_data_dir()

        data_files = files_in_path_end_with(data_dir, ".txt")

        df = pd.DataFrame()

        for file in data_files:
            with open(file, "r") as file:
                cars = self.parse_adverts(file.read())
                for car in cars:
                    df = pd.concat([df, pd.DataFrame(car.__dict__, index=[0])], ignore_index=True)
                
        return df

    def extract_key_features(self, df : pd.DataFrame):
        this_year = datetime.now().year
        df["age"] = [this_year - year for year in df.year]

        df = df.drop(df[df.age.isna()].index)
        df = df.drop(df[df.year.isna()].index)
        df = df.drop(df[df.mileage.isna()].index)

        df['is_hybrid'] = df.fuel_type.str.contains('hybrid', case=False)
        df['is_diesel'] = df.fuel_type.str.contains('diesel', case=False)
        df['is_auto'] = df.transmission.str.contains('auto', case=False)
        df['is_fsh'] = df.service_history.str.contains(pat='full', regex=True)
        df['is_fsh'] = df.is_fsh.fillna(False)

        df.title = df.title.str.strip("'")
        df.title = df.title.str.lower()

        df.subtitle = df.subtitle.str.strip("'")
        df.subtitle = df.subtitle.str.lower()

        df['is_sunroof'] = df.subtitle.str.contains(pat='sun|roof|pan|panoramic', regex=True)

        self.car.parse(df)

        df = df.drop(labels=['title',
                            'subtitle',
                            'year',
                            'transmission',
                            'fuel_type',
                            'service_history'], axis=1)

        return df
    
    def save_dataframe(self, df):
        combined_data_filename = os.path.join(self.car.get_car_dir(), "all_cars.csv")

        df.to_csv(combined_data_filename, index=False)