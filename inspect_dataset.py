from pathlib import Path
import pandas as pd

# Cari file Excel di folder proyek
folder_proyek = Path(__file__).resolve().parent
file_excel = [
    f for f in folder_proyek.glob("*.xls*")
    if not f.name.startswith("~$")
]

print("Folder proyek:", folder_proyek)
print("File Excel ditemukan:", [f.name for f in file_excel])

if len(file_excel) == 0:
    print("File Excel belum ditemukan. Salin file dataset ke folder proyek.")
elif len(file_excel) > 1:
    print("Ada lebih dari satu file Excel. Sisakan file dataset saja di folder ini.")
else:
    semua_sheet = pd.read_excel(file_excel[0], sheet_name=None)

    print("\nNama sheet:", list(semua_sheet.keys()))

    for nama_sheet, data in semua_sheet.items():
        print(f"\n--- SHEET: {nama_sheet} ---")
        print(f"Ukuran: {data.shape[0]:,} baris × {data.shape[1]} kolom")
        print("Kolom:", list(data.columns))
        print("\n5 baris pertama:")
        print(data.head())
        print("\nData kosong per kolom:")
        print(data.isna().sum())