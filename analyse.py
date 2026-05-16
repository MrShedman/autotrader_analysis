
import os

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from car import Car

class Analysis:
    def __init__(self, car : Car) -> None:
        self.car = car
        filename = os.path.join(self.car.get_car_dir(), "all_cars.csv")
        self.df = pd.read_csv(filename)
        self.figure_size_inches = (10, 10)

    def save_plot(self, fig, name):
        if not name.endswith('.png'):
            name = name + '.png'

        full_path = os.path.join(self.car.get_car_dir(), "analysis", name)

        if not os.path.exists(os.path.dirname(full_path)):
            os.makedirs(os.path.dirname(full_path))

        fig.savefig(full_path, bbox_inches='tight')

    def plot_heatmap(self):
        nunique = self.df.nunique()
        cols_to_drop = nunique[nunique == 1].index
        unique_data = self.df.drop(cols_to_drop, axis=1).copy()

        corr_mat = unique_data.corr(numeric_only=True) 
        fig = plt.figure()
        w, h = self.figure_size_inches
        fig.set_size_inches(w, h)
        sns.heatmap(corr_mat, vmax=1, vmin=-1, annot=True, fmt='.2f')
        self.save_plot(fig, 'corrmat')

    def plot_pair(self, data):
        fig = sns.pairplot(data=data, corner=True, plot_kws={'alpha':0.1})
        w, h = self.figure_size_inches
        fig.figure.set_size_inches(w, h)
        self.save_plot(fig, 'pairplot')

    def plot_box(self, x, y):
        fig = plt.figure()
        w, h = self.figure_size_inches
        fig.set_size_inches(w, h)
        sns.boxplot(data=self.df, x=x, y=y, showfliers=False)
        self.save_plot(fig, x)

    def plot_binary(self, xparam, yparam,title=''):
        fig, ax = plt.subplots(1,2)
        w, h = self.figure_size_inches
        fig.set_size_inches(w, h/2)
        fig.subplots_adjust(wspace=0.3)
        sns.boxplot(data=self.df,x=xparam,y=yparam,ax=ax[0], showfliers=False)
        sns.histplot(data=self.df,y=yparam,hue=xparam,kde=True, ax=ax[1])
        if title != '':
            fig.suptitle(title)
        self.save_plot(fig, xparam)

    def plot_all(self):
        self.plot_heatmap()

        self.plot_pair(self.df[['age','mileage','price']])

        self.plot_box('engine_size', 'price')

        self.plot_binary('is_fsh', 'price')

        self.plot_binary('is_sunroof', 'price')

        for bool_feature in self.car.extra_bool_features:
            self.plot_binary(bool_feature, 'price')