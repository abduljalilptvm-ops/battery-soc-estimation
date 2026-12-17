# -*- coding: utf-8 -*-
"""Train and evaluate a gradient-boosting SOC estimator by battery cycle."""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.model_selection import GroupShuffleSplit
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error


folder = Path(__file__).resolve().parent
data = pd.read_csv(folder / "battery_clean.csv")

# Ubah jenis siklus menjadi fitur angka
data["is_discharge"] = (
    data["Cycle_Type"].str.lower() == "discharge"
).astype(int)

fitur = [
    "Voltage_measured",
    "Current_measured",
    "Ambient_Temperature",
    "Time",
    "Delta t",
    "is_discharge",
]

X = data[fitur]
y = data["soc"]
groups = data["Cycle_Number"]

# Gunakan pembagian siklus yang sama seperti baseline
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

model = HistGradientBoostingRegressor(
    max_iter=100,
    max_leaf_nodes=31,
    learning_rate=0.1,
    random_state=42
)

model.fit(X_latih, y_latih)

prediksi = np.clip(model.predict(X_uji), 0, 100)

mae = mean_absolute_error(y_uji, prediksi)
rmse = np.sqrt(mean_squared_error(y_uji, prediksi))

print("Model: HistGradientBoostingRegressor")
print(f"MAE:  {mae:.3f} poin SOC")
print(f"RMSE: {rmse:.3f} poin SOC")
print(f"Baseline MAE: 14.293 poin SOC")
print(f"Baseline RMSE: 17.249 poin SOC")



# Gabungkan nilai SOC aktual dan prediksi pada data uji
hasil = data.iloc[indeks_uji][["Cycle_Type", "Cycle_Number"]].copy()
hasil["soc_actual"] = y_uji.to_numpy()
hasil["soc_predicted"] = prediksi
hasil["error"] = hasil["soc_predicted"] - hasil["soc_actual"]

# Tampilkan MAE dan RMSE terpisah untuk charge/discharge
print("\n--- HASIL PER JENIS SIKLUS ---")
for jenis, bagian in hasil.groupby("Cycle_Type"):
    mae_jenis = mean_absolute_error(
        bagian["soc_actual"], bagian["soc_predicted"]
    )
    rmse_jenis = np.sqrt(mean_squared_error(
        bagian["soc_actual"], bagian["soc_predicted"]
    ))
    print(
        f"{jenis}: n={len(bagian):,}, "
        f"MAE={mae_jenis:.3f}, RMSE={rmse_jenis:.3f}"
    )

# Ambil sampel titik agar grafik mudah dibaca
sampel = hasil.sample(
    n=min(10000, len(hasil)),
    random_state=42
)

print("\n--- ERROR PER RENTANG SOC AKTUAL ---")

for jenis in sorted(hasil["Cycle_Type"].unique()):
    for batas_bawah in range(0, 100, 20):
        batas_atas = batas_bawah + 20

        mask = (
            (hasil["Cycle_Type"] == jenis)
            & (hasil["soc_actual"] >= batas_bawah)
            & (hasil["soc_actual"] < batas_atas)
        )

        bagian = hasil[mask]

        if len(bagian) > 0:
            mae_rentang = bagian["error"].abs().mean()
            bias = bagian["error"].mean()

            print(
                f"{jenis:10s} SOC {batas_bawah:2d}–{batas_atas:3d}: "
                f"n={len(bagian):,}, "
                f"MAE={mae_rentang:.3f}, "
                f"bias={bias:.3f}"
            )

fig, axes = plt.subplots(1, 3, figsize=(16, 5))

# Prediksi dibanding nilai aktual
axes[0].scatter(
    sampel["soc_actual"],
    sampel["soc_predicted"],
    s=8,
    alpha=0.25
)
axes[0].plot([0, 100], [0, 100], "r--")
axes[0].set(
    title="Prediksi vs SOC aktual",
    xlabel="SOC aktual",
    ylabel="SOC prediksi",
    xlim=(0, 100),
    ylim=(0, 100)
)
axes[0].grid(True, alpha=0.3)

# Error prediksi terhadap SOC aktual
axes[1].scatter(
    sampel["soc_actual"],
    sampel["error"],
    s=8,
    alpha=0.25
)
axes[1].axhline(0, color="red", linestyle="--")
axes[1].set(
    title="Error prediksi",
    xlabel="SOC aktual",
    ylabel="Prediksi - aktual"
)
axes[1].grid(True, alpha=0.3)

# MAE berdasarkan jenis siklus
mae_per_jenis = hasil.groupby("Cycle_Type").apply(
    lambda bagian: mean_absolute_error(
        bagian["soc_actual"], bagian["soc_predicted"]
    ),
    include_groups=False
)
mae_per_jenis.plot(kind="bar", ax=axes[2], color=["#4385F5", "#F39C36"])
axes[2].set(
    title="MAE per jenis siklus",
    xlabel="Jenis siklus",
    ylabel="MAE (poin SOC)"
)
axes[2].tick_params(axis="x", rotation=0)
axes[2].grid(axis="y", alpha=0.3)

plt.tight_layout()

file_grafik = folder / "model_evaluation.png"
plt.savefig(file_grafik, dpi=160)
plt.show()

print("\nGrafik evaluasi disimpan di:", file_grafik)

