import time
import io
import os
import glob
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

# Konfigurasi Halaman Utama (Fitur 1: Antarmuka Utama)
st.set_page_config(
    page_title="Tugas Besar AKA - Binary Search Cuaca",
    page_icon="🌡️",
    layout="wide"
)

# Path folder dataset relatif terhadap lokasi app.py (berjalan di lokal maupun Streamlit Cloud)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_DIR = os.path.join(BASE_DIR, "Dataset_Sudah_Disortir")

# ==========================================
# FUNGSI LOAD DATASET DARI FOLDER LOKAL
# ==========================================
@st.cache_data
def load_weather_data():
    target_file = None

    if os.path.isfile(DATASET_DIR):
        target_file = DATASET_DIR
    elif os.path.isdir(DATASET_DIR):
        # Prioritaskan weather_clean_sorted.csv jika ada
        preferred = os.path.join(DATASET_DIR, "weather_clean_sorted.csv")
        if os.path.exists(preferred):
            target_file = preferred
        else:
            # Ambil file .csv pertama yang ditemukan di dalam folder Dataset_Sudah_Disortir
            csv_files = sorted(glob.glob(os.path.join(DATASET_DIR, "*.csv")))
            if csv_files:
                target_file = csv_files[0]

    if target_file is None:
        return None, None

    # Deteksi pemisah kolom (koma ',' atau titik koma ';')
    with open(target_file, "r", encoding="utf-8-sig", errors="replace") as f:
        header_line = f.readline()
    delimiter = ";" if header_line.count(";") > header_line.count(",") else ","

    df = pd.read_csv(target_file, sep=delimiter)

    # Pastikan data terurut ascending berdasarkan Temperature (C) sebagai syarat Binary Search
    if not df["Temperature (C)"].is_monotonic_increasing:
        df = df.sort_values(by="Temperature (C)", ascending=True).reset_index(drop=True)

    return df, target_file

# ==========================================
# IMPLEMENTASI ALGORITMA BINARY SEARCH
# ==========================================
def binary_search_iterative(arr, target):
    low = 0
    high = len(arr) - 1
    while low <= high:
        mid = (low + high) // 2
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1

def binary_search_recursive(arr, target, low, high):
    if low > high:
        return -1
    mid = (low + high) // 2
    if arr[mid] == target:
        return mid
    elif arr[mid] < target:
        return binary_search_recursive(arr, target, mid + 1, high)
    else:
        return binary_search_recursive(arr, target, low, mid - 1)

# ==========================================
# ANTARMUKA PENGGUNA (UI)
# ==========================================
st.title("🌡️ Analisis Efisiensi Binary Search (Iteratif vs. Rekursif)")
st.markdown(
    "Studi Kasus: **Pencarian Data Suhu Harian (`Temperature (C)`)** pada Dataset Cuaca Terurut"
)

df, loaded_path = load_weather_data()

if df is None:
    st.error(
        f"File CSV tidak ditemukan di folder:\n`{DATASET_DIR}`\n\n"
        "Pastikan file `weather_clean_sorted.csv` sudah diletakkan di dalam folder tersebut."
    )
    st.stop()

st.success(f"Dataset berhasil dimuat dari: `{loaded_path}`")

temps = df["Temperature (C)"].tolist()
max_data = len(temps)

# Panel Kontrol di Sidebar (Fitur 2 & Fitur 3)
st.sidebar.header("⚙️ Pengaturan Pengujian")

mode_algoritma = st.sidebar.selectbox(
    "1. Pilih Mode Algoritma:",
    [
        "Perbandingan Keduanya (Iteratif & Rekursif)",
        "Hanya Binary Search Iteratif",
        "Hanya Binary Search Rekursif"
    ]
)

skenario = st.sidebar.selectbox(
    "2. Pilih Skenario Pengujian:",
    [
        "Worst Case (Suhu -999.0°C / Tidak Ditemukan)",
        "Best Case (Suhu Tepat di Indeks Tengah / Mid)",
        "Target Manual (Input Suhu Spesifik)"
    ]
)

target_manual = 12.0
if skenario == "Target Manual (Input Suhu Spesifik)":
    target_manual = st.sidebar.number_input(
        "Masukkan Nilai Suhu Target (°C):",
        min_value=-50.0,
        max_value=60.0,
        value=12.0,
        step=0.01
    )

default_sizes = [10, 50, 100, 500, 1000, 5000, 10000, 25000, 50000, max_data]
selected_sizes = st.sidebar.multiselect(
    "3. Pilih Variasi Ukuran Input (n):",
    options=default_sizes,
    default=default_sizes
)

repeats = st.sidebar.select_slider(
    "4. Pengulangan Query per Ukuran n:",
    options=[1000, 5000, 10000, 25000, 50000],
    value=10000
)

# Ringkasan Dataset
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Data Terurut", f"{max_data:,} baris")
col2.metric("Suhu Minimum", f"{temps[0]} °C")
col3.metric("Suhu Median", f"{temps[max_data // 2]} °C")
col4.metric("Suhu Maksimum", f"{temps[-1]} °C")

with st.expander("Lihat Sampel Data Cuaca Terurut"):
    cols_preview = [c for c in ["Formatted Date", "Summary", "Precip Type", "Temperature (C)", "Humidity", "Pressure (millibars)"] if c in df.columns]
    st.dataframe(df[cols_preview].head(15), use_container_width=True)

st.divider()

# Eksekusi Benchmark
if not selected_sizes:
    st.warning("Pilih minimal satu ukuran input (n) pada panel sebelah kiri.")
    st.stop()

sizes_sorted = sorted(selected_sizes)
results = []

for n in sizes_sorted:
    sub_arr = temps[:n]
    
    if skenario.startswith("Worst Case"):
        target = -999.0
    elif skenario.startswith("Best Case"):
        target = sub_arr[(n - 1) // 2]
    else:
        target = round(target_manual, 2)

    # Pemanasan cache (warm-up) sebelum pengukuran waktu
    idx_iter = binary_search_iterative(sub_arr, target)
    idx_rec = binary_search_recursive(sub_arr, target, 0, n - 1)

    # Ukur Iteratif
    t0 = time.perf_counter_ns()
    for _ in range(repeats):
        binary_search_iterative(sub_arr, target)
    iter_ms = (time.perf_counter_ns() - t0) / 1e6

    # Ukur Rekursif
    t0 = time.perf_counter_ns()
    for _ in range(repeats):
        binary_search_recursive(sub_arr, target, 0, n - 1)
    rec_ms = (time.perf_counter_ns() - t0) / 1e6

    status = f"Ditemukan (Indeks {idx_iter})" if idx_iter != -1 else "Tidak Ditemukan (-1)"
    
    row = {
        "Ukuran Input (n)": n,
        "Target Suhu (°C)": target,
        "Status": status,
    }
    if mode_algoritma != "Hanya Binary Search Rekursif":
        row[f"Iteratif ({repeats:,}x) [ms]"] = round(iter_ms, 4)
    if mode_algoritma != "Hanya Binary Search Iteratif":
        row[f"Rekursif ({repeats:,}x) [ms]"] = round(rec_ms, 4)
        
    results.append(row)

res_df = pd.DataFrame(results)

# Fitur 4: Tabel Perbandingan Running Time
st.subheader("📊 Tabel Hasil Pengujian Running Time")
st.caption(f"Skenario aktif: **{skenario}** | Total eksekusi per titik uji: **{repeats:,} kali pencarian**")
st.dataframe(res_df, use_container_width=True, hide_index=True)

csv_export = res_df.to_csv(index=False).encode("utf-8")
st.download_button(
    label="⬇️ Unduh Tabel Hasil (.CSV)",
    data=csv_export,
    file_name="hasil_benchmark_binary_search.csv",
    mime="text/csv"
)

# Fitur 5: Visualisasi Grafik Running Time
st.subheader("📈 Grafik Perbandingan Running Time")

fig, ax = plt.subplots(figsize=(9, 4.5))
if mode_algoritma != "Hanya Binary Search Rekursif":
    ax.plot(
        res_df["Ukuran Input (n)"],
        res_df[f"Iteratif ({repeats:,}x) [ms]"],
        marker="o",
        linewidth=2.2,
        color="#1f77b4",
        label="Binary Search Iteratif"
    )
if mode_algoritma != "Hanya Binary Search Iteratif":
    ax.plot(
        res_df["Ukuran Input (n)"],
        res_df[f"Rekursif ({repeats:,}x) [ms]"],
        marker="s",
        linewidth=2.2,
        color="#ff7f0e",
        label="Binary Search Rekursif"
    )

ax.set_title(f"Perbandingan Running Time Binary Search\n({skenario})", fontsize=12, fontweight="bold")
ax.set_xlabel("Ukuran Input (n)", fontsize=10)
ax.set_ylabel(f"Total Waktu Eksekusi ({repeats:,}x query) [milidetik]", fontsize=10)
ax.grid(True, linestyle="--", alpha=0.6)
ax.legend()
plt.tight_layout()

st.pyplot(fig)

# Tombol Unduh Grafik PNG Resolusi Tinggi untuk Laporan
img_buf = io.BytesIO()
fig.savefig(img_buf, format="png", dpi=200)
st.download_button(
    label="🖼️ Unduh Grafik (.PNG) untuk Laporan",
    data=img_buf.getvalue(),
    file_name="grafik_running_time_binary_search.png",
    mime="image/png"
)