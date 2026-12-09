import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

base = Path(r"D:\Final year\FYP\apps\Backend\python_backend")
df = pd.read_csv(base / "sri_lanka_vegetable_dataset.csv")
models = base / "src" / "models"

yield_features = joblib.load(models / "yield_model_features.joblib")
yield_model = joblib.load(models / "yield_prediction_model.joblib")
X = df[yield_features]
y = df["production_kg"]
_, X_test, _, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
p = yield_model.predict(X_test)

price_features = joblib.load(models / "price_model_features.joblib")
price_model = joblib.load(models / "price_prediction_model.joblib")
med = df.groupby("crop")["production_kg"].transform("median")
df2 = df.copy()
df2["relative_supply"] = df2["production_kg"] / med
X2 = df2[price_features]
y2 = df2["price_rs_per_kg"]
_, X2_test, _, y2_test = train_test_split(X2, y2, test_size=0.2, random_state=42)
p2 = price_model.predict(X2_test)

result = {
    "dataset": {
        "rows": int(len(df)),
        "columns": int(len(df.columns)),
        "crops": int(df.crop.nunique()),
        "districts": int(df.district.nunique()),
        "years": [int(df.year.min()), int(df.year.max())],
    },
    "yield": {
        "test_rows": int(len(y_test)),
        "r2": float(r2_score(y_test, p)),
        "mae_kg": float(mean_absolute_error(y_test, p)),
        "rmse_kg": float(np.sqrt(mean_squared_error(y_test, p))),
    },
    "price": {
        "test_rows": int(len(y2_test)),
        "r2": float(r2_score(y2_test, p2)),
        "mae_rs_per_kg": float(mean_absolute_error(y2_test, p2)),
        "rmse_rs_per_kg": float(np.sqrt(mean_squared_error(y2_test, p2))),
    },
}

target = Path(r"D:\Final year\FYP\.thesis_work\model_metrics.json")
target.write_text(json.dumps(result, indent=2), encoding="utf-8")
print(json.dumps(result, indent=2))
