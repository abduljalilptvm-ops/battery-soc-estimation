# -*- coding: utf-8 -*-
"""Compare a voltage-based linear SOC baseline with held-out cycles."""

from pathlib import Path
import numpy as np
import pandas as pd

from sklearn.model_selection import GroupShuffleSplit
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error

folder = Path(__file__).resolve().parent
data = pd.read_csv(folder / "battery_clean.csv")

# Baseline: gunakan tegangan dan jenis siklus
X = pd.get_dummies(
    data[["Voltage_measured", "Cycle_Type"]],
    columns=["Cycle_Type"],
    dtype=float
)

y = data["soc"]
groups = data["Cycle_Number"]

# Sisihkan 20% siklus utuh untuk pengujian
pembagi = GroupShuffleSplit(
    n_splits=1,
    test_size=0.2,
    random_state=42
)

indeks_latih, indeks_uji = next(
    pembagi.split(X, y, groups=groups)
)

X_latih = X.iloc[indeks_latih]
X_uji = X.iloc[indeks_uji]
y_latih = y.iloc[indeks_latih]
y_uji = y.iloc[indeks_uji]

model = LinearRegression()
model.fit(X_latih, y_latih)

prediksi = model.predict(X_uji)
prediksi = np.clip(prediksi, 0, 100)

mae = mean_absolute_error(y_uji, prediksi)
rmse = np.sqrt(mean_squared_error(y_uji, prediksi))

print("Baseline: regresi linear")
print(f"Jumlah data latih: {len(X_latih):,}")
print(f"Jumlah data uji:   {len(X_uji):,}")
print(f"MAE:  {mae:.3f} poin SOC")
print(f"RMSE: {rmse:.3f} poin SOC")
