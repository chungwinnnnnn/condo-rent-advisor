"""Shared data preparation and the nine prediction methods (simple rules -> neural network).

Each method takes (train, test) DataFrames and returns predicted monthly rent in RM for the test rows.
Used by notebooks/05_resampling.py and notebooks/06_sealed_test.py.
"""
import warnings

import numpy as np
import pandas as pd
import lightgbm as lgb
import statsmodels.formula.api as smf
import xgboost as xgb
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import ExtraTreesRegressor, RandomForestRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, StandardScaler

from .clean import clean, load_raw

warnings.filterwarnings("ignore")
SEED = 42
d, _ = clean(load_raw())
d["bathroom"] = d["bathroom"].fillna(d["bathroom"].median())
d["parking"] = d["parking"].fillna(0)
d["fur"] = d["furnished"].astype(str)
d["owner_area"] = d["area"].str.contains("Cheras|Kajang", case=False)
d = d.reset_index(drop=True)
FAC = ["has_aircon", "near_rail", "fac_swimming_pool", "fac_gymnasium", "fac_security", "fac_minimart"]
NUM = ["size_sqft", "rooms", "bathroom", "parking"] + FAC
CAT = ["fur", "property_type", "area"]
MLR_F = ("np.log(rent) ~ np.log(size_sqft) + rooms + bathroom + parking + C(fur) + C(property_type) + C(area) + "
         + " + ".join(FAC))
cats = {c: pd.CategoricalDtype(sorted(d[c].unique())) for c in CAT}


def rule_building(tr, te):
    b = tr.groupby("prop_name").rent_psf.median()
    a = tr.groupby(["area", "fur"]).rent_psf.median()
    psf = te.prop_name.map(b)
    fb = pd.Series([a.get((x, f), np.nan) for x, f in zip(te.area, te.fur)], index=te.index)
    return (psf.fillna(fb).fillna(tr.rent_psf.median()) * te.size_sqft).values


def rule_area(tr, te):
    m = tr.groupby(["area", "fur"]).rent.median()
    return pd.Series([m.get((x, f), np.nan) for x, f in zip(te.area, te.fur)], index=te.index).fillna(tr.rent.median()).values


def mlr(tr, te):
    m = smf.ols(MLR_F, data=tr).fit()
    ok = te.area.isin(tr.area.unique()) & te.property_type.isin(tr.property_type.unique())
    p = pd.Series(rule_area(tr, te), index=te.index)
    p[ok] = np.exp(m.predict(te[ok]) + m.mse_resid / 2)
    return p.values


def slr(tr, te):
    return smf.ols("rent ~ size_sqft", data=tr).fit().predict(te).values


def ordinal_pipe(model):
    return make_pipeline(ColumnTransformer([("c", OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1), CAT)],
                                           remainder="passthrough"), model)


def rf(tr, te):
    return ordinal_pipe(RandomForestRegressor(n_estimators=300, min_samples_leaf=3, max_features=0.5, n_jobs=-1,
                                              random_state=SEED)).fit(tr[NUM + CAT], tr.rent).predict(te[NUM + CAT])


def et(tr, te):
    return ordinal_pipe(ExtraTreesRegressor(n_estimators=300, min_samples_leaf=3, max_features=0.5, n_jobs=-1,
                                            random_state=SEED)).fit(tr[NUM + CAT], tr.rent).predict(te[NUM + CAT])


def castX(df):
    return df[NUM + CAT].assign(**{c: df[c].astype(cats[c]) for c in CAT})


def lgbm(tr, te):
    m = lgb.LGBMRegressor(objective="l1", n_estimators=600, learning_rate=0.03, random_state=SEED, verbose=-1)
    return m.fit(castX(tr), tr.rent).predict(castX(te))


def xgboost_(tr, te):
    m = xgb.XGBRegressor(objective="reg:absoluteerror", n_estimators=600, learning_rate=0.05, max_depth=6,
                         subsample=0.8, colsample_bytree=0.8, enable_categorical=True, tree_method="hist",
                         random_state=SEED, n_jobs=4)
    return m.fit(castX(tr), tr.rent).predict(castX(te))


def nn(tr, te):
    m = make_pipeline(ColumnTransformer([("c", OneHotEncoder(handle_unknown="ignore", min_frequency=5), CAT),
                                         ("n", StandardScaler(), NUM)]),
                      MLPRegressor(hidden_layer_sizes=(64, 32), alpha=1e-3, max_iter=400, early_stopping=True,
                                   random_state=SEED))
    return np.exp(m.fit(tr[NUM + CAT], np.log(tr.rent)).predict(te[NUM + CAT]))


METHODS = {
    "Rule: area x furnishing median": rule_area,
    "Rule: building RM/sqft x size": rule_building,
    "Simple linear (size only)": slr,
    "Multiple linear (log rent)": mlr,
    "Random forest (bagging)": rf,
    "Extra trees (bagging, more random)": et,
    "LightGBM (boosting)": lgbm,
    "XGBoost (boosting + row/column sampling)": xgboost_,
    "Neural network": nn,
}


