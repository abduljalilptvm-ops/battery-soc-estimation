# -*- coding: utf-8 -*-
"""Inspect, clean, and visualize battery charge/discharge measurements."""

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

# Cari satu file Excel di folder proyek
folder = Path(__file__).resolve().parent
file_excel = [
    f for f in folder.glob("*.xls*")
    if not f.name.startswith("~$")
]

if len(file_excel) != 1:
    print("Pastikan hanya ada satu file Excel dataset di folder proyek.")
    print("File ditemukan:", [f.name for f in file_excel])
else:
    # Baca sheet pertama
    df = pd.read_excel(file_excel[0], sheet_name=0)

    # Rapikan spasi pada nama kolom, misalnya 'Delta t '
    df.columns = df.columns.astype(str).str.strip()

    # Buang kolom yang hampir seluruh nilainya kosong
    if "Current_Mod" in df.columns:
        kosong = df["Current_Mod"].isna().mean() * 100
        print(f"Current_Mod kosong: {kosong:.1f}%")
        if kosong > 80:
            df = df.drop(columns=["Current_Mod"])
            print("Current_Mod dikeluarkan dari salinan analisis.")

    # Pastikan kolom yang akan dianalisis berbentuk angka
    kolom_angka = [
        "Cycle_Number", "Time", "Ambient_Temperature",
        "Current_measured", "Voltage_measured", "soc"
    ]
    for kolom in kolom_angka:
        if kolom in df.columns:
            df[kolom] = pd.to_numeric(df[kolom], errors="coerce")

    kolom_penting = [
        "Cycle_Number", "Cycle_Type", "Time",
        "Current_measured", "Voltage_measured", "soc"
    ]

    # Hanya hilangkan baris yang kosong pada kolom penting
    df = df.dropna(subset=kolom_penting).copy()
    df["Cycle_Type"] = df["Cycle_Type"].astype(str).str.strip().str.lower()
    
    soc_di_luar = df[(df["soc"] < 0) | (df["soc"] > 100)]

    print("\nSOC di luar 0–100 per siklus:")
    print(
        soc_di_luar.groupby(["Cycle_Number", "Cycle_Type"])
        .size()
        .sort_values(ascending=False)
        .head(15)
    )
    
    tegangan_mencurigakan = df[df["Voltage_measured"] > 5]
    
    print("\nJumlah pembacaan tegangan di atas 5:")
    print(len(tegangan_mencurigakan))
    
    print("\nContoh pembacaan tersebut:")
    print(
        tegangan_mencurigakan[
            ["Cycle_Number", "Cycle_Type", "Time",
             "Current_measured", "Voltage_measured", "soc"]
        ].head(10).to_string(index=False)
    )
    
    kolom = [
    "Cycle_Number",
    "Cycle_Type",
    "Time",
    "Current_measured",
    "Voltage_measured",
    "soc",
    ]
    
    # Buat salinan untuk analisis; file Excel asli tetap utuh
    df_clean = df.copy()
    
    jumlah_awal = len(df_clean)
    soc_di_luar_awal = (
        (df_clean["soc"] < 0) | (df_clean["soc"] > 100)
    ).sum()
    
    # Keluarkan satu pembacaan tegangan anomali yang ditemukan
    df_clean = df_clean[df_clean["Voltage_measured"] <= 5].copy()
    
    # Simpan SOC asli, lalu batasi nilai analisis pada rentang fisik 0–100%
    df_clean["soc_original"] = df_clean["soc"]
    df_clean["soc"] = df_clean["soc"].clip(0, 100)
    
    # Simpan salinan bersih ke CSV
    file_output = folder / "battery_clean.csv"
    df_clean.to_csv(file_output, index=False)
    
    print("\n--- DATA UNTUK ANALISIS ---")
    print("Baris awal:", f"{jumlah_awal:,}")
    print("Baris setelah pembacaan anomali dikeluarkan:", f"{len(df_clean):,}")
    print("SOC di luar batas sebelum dibatasi:", f"{soc_di_luar_awal:,}")
    print("Rentang SOC setelah dibatasi:",
          df_clean["soc"].min(), "sampai", df_clean["soc"].max())
    print("File bersih disimpan:", file_output)

    for nomor in [44, 85]:
        bagian = df[df["Cycle_Number"] == nomor]
    
        print(f"\n--- SIKLUS {nomor}: {len(bagian):,} baris ---")
        print("Rentang SOC:", bagian["soc"].min(), "sampai", bagian["soc"].max())
        print("Rentang tegangan:",
              bagian["Voltage_measured"].min(),
              "sampai",
              bagian["Voltage_measured"].max())
    
        print("\n8 baris pertama:")
        print(bagian[kolom].head(8).to_string(index=False))
    
        print("\n8 baris terakhir:")
        print(bagian[kolom].tail(8).to_string(index=False))
    
    

    print("\nJumlah baris setelah pembersihan:", f"{len(df):,}")
    print("Jenis siklus:", df["Cycle_Type"].value_counts().to_dict())
    print("Jumlah siklus:", df["Cycle_Number"].nunique())
    print("Rentang SOC:", df["soc"].min(), "sampai", df["soc"].max())

    # Ambil siklus pertama untuk masing-masing jenis yang tersedia
    fig, axes = plt.subplots(2, 1, figsize=(10, 7))
    
    di_luar_batas = df[(df["soc"] < 0) | (df["soc"] > 100)]

    print(f"\nBaris SOC di luar 0–100: {len(di_luar_batas):,}")
    print(f"Persentase baris: {len(di_luar_batas) / len(df) * 100:.4f}%")
    
    print("\nJumlah per jenis siklus:")
    print(di_luar_batas.groupby("Cycle_Type").size())
    
    kolom_tampil = [
        "Cycle_Number", "Cycle_Type", "Time",
        "Voltage_measured", "soc"
    ]
    
    print("\n5 nilai SOC terendah:")
    print(di_luar_batas.nsmallest(5, "soc")[kolom_tampil])
    
    print("\n5 nilai SOC tertinggi:")
    print(di_luar_batas.nlargest(5, "soc")[kolom_tampil])

    for jenis in ["charge", "discharge"]:
        bagian = df[df["Cycle_Type"] == jenis]

        if not bagian.empty:
            nomor_siklus = bagian["Cycle_Number"].iloc[0]
            bagian = bagian[
                bagian["Cycle_Number"] == nomor_siklus
            ].sort_values("Time")

            label = f"{jenis}, siklus {nomor_siklus}"
            axes[0].plot(bagian["Time"], bagian["soc"], label=label)
            axes[1].plot(
                bagian["Time"],
                bagian["Voltage_measured"],
                label=label
            )

    axes[0].set_title("SOC terhadap waktu")
    axes[0].set_xlabel("Time (satuan pada dataset)")
    axes[0].set_ylabel("SOC (nilai pada dataset)")
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)

    axes[1].set_title("Tegangan terhadap waktu")
    axes[1].set_xlabel("Time (satuan pada dataset)")
    axes[1].set_ylabel("Voltage_measured (satuan perlu dikonfirmasi)")
    axes[1].legend()
    axes[1].grid(True, alpha=0.3)

    plt.tight_layout()

    # Simpan grafik untuk portofolio
    output = folder / "exploratory_soc_voltage.png"
    plt.savefig(output, dpi=160)
    plt.show()

    print("\nGrafik disimpan di:", output)
