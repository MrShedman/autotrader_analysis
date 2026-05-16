
import os
from datetime import datetime
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import ticker

from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler, OrdinalEncoder, OneHotEncoder 
from sklearn.preprocessing import LabelEncoder, PolynomialFeatures
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GridSearchCV, RandomizedSearchCV
from sklearn.inspection import permutation_importance
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LinearRegression, ElasticNet
from sklearn.neighbors import KNeighborsRegressor
from sklearn.svm import LinearSVR, SVR
from sklearn.ensemble import RandomForestRegressor

from car import Car

def savitzky_golay(y, window_size, order, deriv=0, rate=1):
    r"""Smooth (and optionally differentiate) data with a Savitzky-Golay filter.
    The Savitzky-Golay filter removes high frequency noise from data.
    It has the advantage of preserving the original shape and
    features of the signal better than other types of filtering
    approaches, such as moving averages techniques.
    Parameters
    ----------
    y : array_like, shape (N,)
        the values of the time history of the signal.
    window_size : int
        the length of the window. Must be an odd integer number.
    order : int
        the order of the polynomial used in the filtering.
        Must be less then `window_size` - 1.
    deriv: int
        the order of the derivative to compute (default = 0 means only smoothing)
    Returns
    -------
    ys : ndarray, shape (N)
        the smoothed signal (or it's n-th derivative).
    Notes
    -----
    The Savitzky-Golay is a type of low-pass filter, particularly
    suited for smoothing noisy data. The main idea behind this
    approach is to make for each point a least-square fit with a
    polynomial of high order over a odd-sized window centered at
    the point.
    Examples
    --------
    t = np.linspace(-4, 4, 500)
    y = np.exp( -t**2 ) + np.random.normal(0, 0.05, t.shape)
    ysg = savitzky_golay(y, window_size=31, order=4)
    import matplotlib.pyplot as plt
    plt.plot(t, y, label='Noisy signal')
    plt.plot(t, np.exp(-t**2), 'k', lw=1.5, label='Original signal')
    plt.plot(t, ysg, 'r', label='Filtered signal')
    plt.legend()
    plt.show()
    References
    ----------
    .. [1] A. Savitzky, M. J. E. Golay, Smoothing and Differentiation of
       Data by Simplified Least Squares Procedures. Analytical
       Chemistry, 1964, 36 (8), pp 1627-1639.
    .. [2] Numerical Recipes 3rd Edition: The Art of Scientific Computing
       W.H. Press, S.A. Teukolsky, W.T. Vetterling, B.P. Flannery
       Cambridge University Press ISBN-13: 9780521880688
    """
    import numpy as np
    from math import factorial
    
    try:
        window_size = np.abs(np.int(window_size))
        order = np.abs(np.int(order))
    except ValueError:
        raise ValueError("window_size and order have to be of type int")
    if window_size % 2 != 1 or window_size < 1:
        raise TypeError("window_size size must be a positive odd number")
    if window_size < order + 2:
        raise TypeError("window_size is too small for the polynomials order")
    order_range = range(order+1)
    half_window = (window_size -1) // 2
    # precompute coefficients
    b = np.mat([[k**i for i in order_range] for k in range(-half_window, half_window+1)])
    m = np.linalg.pinv(b).A[deriv] * rate**deriv * factorial(deriv)
    # pad the signal at the extremes with
    # values taken from the signal itself
    firstvals = y[0] - np.abs( y[1:half_window+1][::-1] - y[0] )
    lastvals = y[-1] + np.abs(y[-half_window-1:-1][::-1] - y[-1])
    y = np.concatenate((firstvals, y, lastvals))
    return np.convolve( m[::-1], y, mode='valid')

class Model:
    def __init__(self, name : str, estimator) -> None:
        self.name = name.lower()
        self.estimator = estimator
        self.num_transformer = Pipeline([('imputer', SimpleImputer(strategy='median')),
                                ('scaler', StandardScaler()),
                                ('poly', PolynomialFeatures(degree=3))
                                ])


        self.cat_transformer = OneHotEncoder(sparse_output=False,handle_unknown='ignore')

        self.bool_transformer = SimpleImputer(strategy='constant',fill_value=0)
    
    def create_pipeline(self, car):
        self.preprocessor = ColumnTransformer([('nums', self.num_transformer, car.num_features),
                                                ('cats', self.cat_transformer, car.cat_features),
                                                ('bool', self.bool_transformer, car.get_bool_features())],
                                                remainder='drop')
        
        self.model_pipeline = Pipeline([('preprocessor', self.preprocessor),
                                        ('reg', self.estimator)])

    def fit(self, x, y):
        return self.model_pipeline.fit(x, y)

    def predict(self, x):
        return self.model_pipeline.predict(x)

class KNNModel(Model):
    def __init__(self) -> None:
        super().__init__("knn", KNeighborsRegressor(n_neighbors=100))

class SVRModel(Model):
    def __init__(self) -> None:
        super().__init__("svr", SVR(C=100000))#, gamma=0.01))

class ForestModel(Model):
    def __init__(self) -> None:
        super().__init__("random_forest", RandomForestRegressor(n_estimators=300))

class ModelEvaluator:
    def __init__(self, car : Car, model : Model) -> None:
        self.car = car

        self.df = pd.read_csv(os.path.join(self.car.get_car_dir(), "all_cars.csv"))

        for cat in self.car.cat_features:
            self.df[cat] = self.df[cat].astype('category')
        
        for bf in self.car.get_bool_features():
            self.df[bf] = self.df[bf].fillna(False)
            self.df[bf] = self.df[bf].astype('category')

        self.x_train, self.y_train = self.get_train_data()

        self.model = model
        self.model.create_pipeline(self.car)
        self.model.fit(self.x_train, self.y_train)

    def get_train_data(self):
        x = self.df[[*self.car.num_features, *self.car.cat_features, *self.car.get_bool_features()]]
        y = self.df['price']

        x_train, x_test, y_train, y_test = train_test_split(x, y, test_size=0.2, random_state=42)
        return x_train, y_train

    def predict_price(self, spec : pd.DataFrame, mileage, age):
        adjusted_spec = spec.copy()
        adjusted_spec['mileage'] = mileage
        adjusted_spec['age'] = age
        adjusted_spec = adjusted_spec.astype(self.x_train.dtypes.to_dict())
        return self.model.predict(adjusted_spec)[0]

    def calculate_depreciation(self, spec, mileage_per_year, num_years):
        this_year = datetime.now().year
        spec["age"] = this_year - spec["year"]
        miles = np.arange(0, num_years) * mileage_per_year + spec["mileage"]
        ages = np.arange(0, num_years) * 1 + spec["age"]

        spec_df = pd.DataFrame(spec, index=[0])
        
        start_price = self.predict_price(spec_df, miles[0], ages[0])
        prices = [start_price]
        depreciation_rate = []
        print(f"£{start_price:.0f}")
        current_price = start_price
        for m, a in zip(miles[1:], ages[1:]):
            price = self.predict_price(spec_df, m, a)
            prices.append(price)
            dp = current_price - price
            depreciation_rate.append(dp)
            current_price = price
            print(f"£{price:.0f}, drop £{dp:.0f}")

        return prices, miles, ages, depreciation_rate

    def plot_train_mileage(self, ax):
        ax.plot(self.x_train.mileage, self.y_train, ".", alpha=0.2)
        ax.legend(title=f"{self.car.make} {self.car.model}")

    def plot_train_age(self, ax):
        ax.plot(self.x_train.age, self.y_train, ".", alpha=0.2)
        ax.legend(title=f"{self.car.make} {self.car.model}")

def plot_modelled_cars(car_specs, model, annual_mileage, num_years):

    fig, axs = plt.subplots(len(car_specs), 3)
    fig.set_size_inches(16, 4 + 3 * len(car_specs))

    def formatter(tick, pos):
        return f"{int(tick/1000)}k"

    for i, spec in enumerate(car_specs):
        car = spec['type']
        model_eval = ModelEvaluator(car, model)

        print(f"Modelling {car.make} {car.model}")
        spec_df = pd.DataFrame(spec, index=[0])
        prices, miles, ages, depreciation_rate = model_eval.calculate_depreciation(spec, annual_mileage, num_years)
        
        if len(car_specs) > 1:
            ax0 = axs[i, 0]
            ax1 = axs[i, 1]
            ax2 = axs[i, 2]
        else:
            ax0 = axs[0]
            ax1 = axs[1]
            ax2 = axs[2]

        model_eval.plot_train_mileage(ax0)
        model_eval.plot_train_age(ax1)

        ax0.plot(miles, prices)
        ax1.plot(ages, prices)

        ownership_age = [age - ages[1] for age in ages[1:]]

        window_size = int(num_years / 2)
        if window_size % 2 == 0:
            window_size += 1
        smoothed_depreciation = savitzky_golay(depreciation_rate, window_size, 3) 

        ax2.plot(ownership_age, smoothed_depreciation)

        ax0.set_xlim([0, 200000])
        ax0.set_ylim([0, 40000])

        ax1.set_xlim([0, 25])
        ax1.set_ylim([0, 40000])

        ax2.set_xlim([0, 25])
        ax2.set_ylim([0, 3000])

        # y_labels0 = axs[i, 0].get_yticks()
        ax0.xaxis.set_major_formatter(ticker.FuncFormatter(formatter))
        ax0.yaxis.set_major_formatter(ticker.FuncFormatter(formatter))
        # y_labels = axs[i, 0].get_yticks()
        ax1.yaxis.set_major_formatter(ticker.FuncFormatter(formatter))

    if len(car_specs) > 1:
        axs[-1, 0].set_xlabel("mileage")
        axs[-1, 1].set_xlabel("age")
        axs[-1, 2].set_xlabel("annual depreciation")
    else:
        axs[0].set_xlabel("mileage")
        axs[1].set_xlabel("age")
        axs[2].set_xlabel("annual depreciation")

    fig.text(0.04, 0.5, "price (£)", va='center', rotation='vertical')

    plt.suptitle("Used Car Price Prediction from Autotrader Scraped Data")
    plt.show()

    fig.savefig(f"model_{model.name}_results.png", bbox_inches='tight')