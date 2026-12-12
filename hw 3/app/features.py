import math
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.linear_model import LogisticRegression

NUMERIC = ["amount_log", "hour_sin", "hour_cos", "distance_km", "weekend"]
CATEGORICAL = ["us_state", "cat_id", "merch"]

def features(rows):
    df = pd.DataFrame(rows).copy()
    t = pd.to_datetime(df["transaction_time"], utc=True,format="mixed", errors="raise")
    amount = pd.to_numeric(df["amount"], errors="raise")
    if not np.isfinite(amount).all() or (amount < 0).any():
        raise ValueError("amount must be finite and nonnegative")
    df["amount_log"] = np.log1p(amount)
    df["hour_sin"] = np.sin(2 * math.pi * t.dt.hour / 24)
    df["hour_cos"] = np.cos(2 * math.pi * t.dt.hour / 24)
    df["weekend"] = (t.dt.dayofweek >= 5).astype(int)
    coords = [pd.to_numeric(df.get(k, pd.Series(0, index=df.index)), errors="coerce") for k in ["lat", "lon", "merchant_lat", "merchant_lon"]]
    lat1, lon1, lat2, lon2 = [np.radians(x) for x in coords]
    a = np.sin((lat2-lat1)/2)**2 + np.cos(lat1)*np.cos(lat2)*np.sin((lon2-lon1)/2)**2
    df["distance_km"] = 6371 * 2 * np.arcsin(np.sqrt(np.clip(a,0,1)))
    for key in CATEGORICAL:
        df[key] = df[key].fillna("unknown").astype(str)
    return df[NUMERIC + CATEGORICAL]

def pipeline():
    numeric = Pipeline([("impute", SimpleImputer(strategy="median")), ("scale", StandardScaler())])
    transform = ColumnTransformer([("num", numeric, NUMERIC), ("cat", OneHotEncoder(handle_unknown="ignore", min_frequency=3), CATEGORICAL)])
    return Pipeline([("features", transform), ("model", LogisticRegression(max_iter=500, class_weight="balanced", random_state=42))])
