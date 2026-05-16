
from car import *
from analyse import Analysis
from model import *
from parse import Parser
from scrape import Scraper

# cars = [Golf(), Passat(), CClass(), Series3(), Series5(), AudiA4(), Corolla()]

cars = [AudiA4()]#b(), Corolla()]#Corolla()]#Series3(), Series5()]

golf_spec = {'type':Golf(),
                'mileage':44060,
                'year':2019,
                'body_type':"Hatchback",
                'engine_size':1.5,
                'num_owners':1,
                'horse_power':148,
                'is_diesel':0,
                'is_hybrid':0,
                'is_fsh':1,
                'is_auto':1,
                'is_rline':1,
                'is_sunroof':1}

passat_spec = {'type':Passat(),
                'mileage':38235,
                'year':2018,
                'body_type':"Estate",
                'engine_size':1.4,
                'num_owners':1,
                'horse_power':125,
                'is_diesel':0,
                'is_hybrid':0,
                'is_fsh':1,
                'is_auto':1,
                'is_rline':0,
                'is_GT':1,
                'is_EVO':0,
                'is_sunroof':1}

c_class_spec = {'type':CClass(),
                'mileage':41870,
                'year':2018,
                'body_type':"Estate",
                'engine_size':2.0,
                'num_owners':2,
                'horse_power':180,
                'is_diesel':0,
                'is_hybrid':0,
                'is_fsh':1,
                'is_auto':1,
                'is_amg':1,
                'is_4matic':1,
                'is_premium':1,
                'is_sunroof':1}

series_3_spec = {'type':Series3(),
                'mileage':74646,
                'year':2018,
                'body_type':"Estate",
                'engine_size':2.0,
                'num_owners':3,
                'horse_power':249,
                'is_diesel':0,
                'is_hybrid':0,
                'is_fsh':1,
                'is_auto':1,
                'is_msport':1,
                'is_shadow':1,
                'is_sunroof':1}

series_5_spec = {'type':Series5(),
                'mileage':56094,
                'year':2017,
                'body_type':"Estate",
                'engine_size':2.0,
                'num_owners':1,
                'horse_power':181,
                'is_diesel':0,
                'is_hybrid':0,
                'is_fsh':1,
                'is_auto':1,
                'is_msport':1,
                'is_sunroof':1}

a4_spec = {'type':AudiA4(),
            'mileage':66000,
            'year':2016,
            'body_type':"Estate",
            'engine_size':2.0,
            'num_owners':2,
            'horse_power':252,
            'is_diesel':0,
            'is_hybrid':0,
            'is_fsh':1,
            'is_auto':1,
            'is_quattro':1,
            'is_black_edition':0,
            'is_ultra':0,
            'is_s_line':1,
            'is_sunroof':1}
        
superb_spec = {'type':Superb(),
                'mileage':69000,
                'year':2018,
                'engine_size':2.0,
                'num_owners':2,
                'body_type':"Estate",  
                'horse_power':377,
                'is_diesel':0,
                'is_hybrid':0,
                'is_fsh':1,
                'is_auto':1,
                'is_sport':0,
                'is_sunroof':1,
                'is_sport':0,
                'is_l_k':1,
                'is_4wd':1}

corolla_spec = {'type':Corolla(),
                'mileage':69000,
                'year':2018,
                'engine_size':2.0,
                'num_owners':1,
                'body_type':"Estate",
                'horse_power':181,
                'is_diesel':0,
                'is_hybrid':1,
                'is_fsh':1,
                'is_auto':1,
                'is_sport':1,
                'is_sunroof':0}

# for car in cars:

    # scraper = Scraper(car)
    # data_dir = car.get_data_dir()
    # scraper.start(data_dir)

    # parser = Parser(car)
    # df = parser.create_dataframe()
    # df = parser.extract_key_features(df)
    # parser.save_dataframe(df)

    # analysis = Analysis(car)
    # analysis.plot_all()

model = SVRModel()
# model = KNNModel()
# model = ForestModel()
#
# plot_modelled_cars([golf_spec, passat_spec, c_class_spec, series_3_spec, series_5_spec, a4_spec, superb_spec, corolla_spec], model, 7000, 15)

plot_modelled_cars([a4_spec], model, 7000, 10)