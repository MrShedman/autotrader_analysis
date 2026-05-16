
import os
import re
import pandas as pd

class Car:

    def __init__(self, make, model) -> None:
        self.make = make
        self.model = model

        self.num_features = ['age','mileage']

        self.cat_features = ['engine_size', 'num_owners', 'body_type', 'horse_power']

        self.bool_features = ['is_hybrid', 'is_diesel', 'is_fsh','is_auto','is_sunroof']

        self.extra_bool_features = []

    def get_car_dir(self):
        return re.sub('[^0-9a-zA-Z]+', '_', f"{self.make}_{self.model}".lower())

    def get_data_dir(self):
        car_dir = self.get_car_dir()
        return os.path.join(car_dir, "scraped_data")

    def get_bool_features(self):
        return self.bool_features + self.extra_bool_features

    def parse(self, df):
        pass

    def get_spec(self):
        return pd.DataFrame(self.spec, index=[0])

class Golf(Car):
    def __init__(self) -> None:
        super().__init__("Volkswagen", "Golf")
        self.extra_bool_features.append("is_rline")

    def parse(self, df):
        df['is_rline'] = df.title.str.contains(pat='r-line|rline|r line', regex=True)

class Passat(Car):
    def __init__(self) -> None:
        super().__init__("Volkswagen", "Passat")
        self.extra_bool_features.append("is_rline")
        self.extra_bool_features.append("is_GT")
        self.extra_bool_features.append("is_EVO")

    def parse(self, df):
        df['is_rline'] = df.title.str.contains(pat='r-line|rline|r line', regex=True)
        df['is_GT'] = df.title.str.contains(pat='gt', regex=True)
        df['is_EVO'] = df.title.str.contains(pat='evo', regex=True)      

class CClass(Car):
    def __init__(self) -> None:
        super().__init__("Mercedes-Benz", "C Class")
        self.extra_bool_features.append("is_amg")
        self.extra_bool_features.append("is_4matic")
        self.extra_bool_features.append("is_premium")

    def parse(self, df):
        df['is_amg'] = df.title.str.contains(pat='amg', regex=True)
        df['is_4matic'] = df.title.str.contains(pat='4matic', regex=True)
        df['is_premium'] = df.title.str.contains(pat='premium', regex=True)

class Series3(Car):
    def __init__(self) -> None:
        super().__init__("BMW", "3 Series")
        self.extra_bool_features.append("is_msport")
        self.extra_bool_features.append("is_shadow")

    def parse(self, df):
        df['is_msport'] = df.title.str.contains(pat='m sport', regex=True)
        df['is_shadow'] = df.title.str.contains(pat='shadow', regex=True)

class Series5(Car):
    def __init__(self) -> None:
        super().__init__("BMW", "5 Series")
        self.extra_bool_features.append("is_msport")

    def parse(self, df):
        df['is_msport'] = df.title.str.contains(pat='m sport', regex=True)
 
class AudiA4(Car):
    def __init__(self) -> None:
        super().__init__("Audi", "A4 Avant")
        self.extra_bool_features.append("is_quattro")
        self.extra_bool_features.append("is_black_edition")
        self.extra_bool_features.append("is_ultra")
        self.extra_bool_features.append("is_s_line")

    def parse(self, df):
        df['is_quattro'] = df.title.str.contains('quattro')
        df['is_black_edition'] = df.title.str.contains('black edition')
        df['is_ultra'] = df.title.str.contains('ultra')
        df['is_s_line'] = df.title.str.contains('s line|sline|s-line')

class Corolla(Car):
    def __init__(self) -> None:
        super().__init__("Toyota", "Corolla")
        self.extra_bool_features.append("is_sport")

    def parse(self, df):
        df['is_sport'] = df.title.str.contains('sport')

class Superb(Car):
    def __init__(self) -> None:
        super().__init__("Skoda", "Superb")
        self.extra_bool_features.append("is_sport")
        self.extra_bool_features.append("is_l_k")
        self.extra_bool_features.append("is_4wd")

    def parse(self, df):
        df['is_sport'] = df.title.str.contains('sport')
        df['is_l_k'] = df.title.str.contains('laurin & klement|l&k|l & k')
        df['is_4wd'] = df.title.str.contains('4wd|4x4')