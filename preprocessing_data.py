import pandas as pd

# 1. Baca dataset mentah
df = pd.read_csv('weatherHistory.csv')

# 2. Hapus baris duplikat & kolom Loud Cover (semua bernilai 0)
df = df.drop_duplicates().drop(columns=['Loud Cover'])

# 3. Isi nilai kosong pada Precip Type
df['Precip Type'] = df['Precip Type'].fillna('none')

# 4. Rapikan angka desimal menjadi 2 angka di belakang koma
numeric_cols = [
    'Temperature (C)', 'Apparent Temperature (C)', 'Humidity',
    'Wind Speed (km/h)', 'Visibility (km)', 'Pressure (millibars)'
]
df[numeric_cols] = df[numeric_cols].round(2)

# 5. Urutkan ascending berdasarkan Temperature (C) (syarat wajib Binary Search)
df_sorted = df.sort_values(by='Temperature (C)', ascending=True).reset_index(drop=True)

# 6. Simpan hasil siap pakai
df_sorted.to_csv('weather_clean_sorted.csv', index=False)