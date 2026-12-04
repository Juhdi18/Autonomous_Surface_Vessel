import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import savgol_filter

# 1. Membaca file CSV
df = pd.read_csv('/home/juhdi/Skripsi_ws/src/skripsi/output/151/camera_angle.csv')
# df = pd.read_csv('/home/juhdi/Downloads/data 4.2.2/13 3/camera_angle.csv')
# judul = 'Zn Calibration 150'
# labelSbX = 'detik (s)'
# labelSbY = 'pixel velocity (px/s)'

judul = 'Zn Calibration 150'
labelSbX = 'detik (s)'
labelSbY = 'pixel velocity (px/s)'

df = df[df['time_sec'] <80].reset_index(drop=True)
df['field.angular.z_raw'] = df['field.angular.z'].copy()
df['field.angular.z'] = df['field.angular.z'].replace(0, np.nan).ffill().bfill()

threshold = 5.0 
selisih = df['field.angular.z'].diff().abs()
df.loc[selisih > threshold, 'field.angular.z'] = np.nan
df['field.angular.z'] = df['field.angular.z'].ffill()


window_size = 31
df['field.angular.z_smooth'] = savgol_filter(df['field.angular.z'], window_length=window_size, polyorder=1)


sumbu_x = df['time_sec']
sumbu_y_mentah = df['field.angular.z_raw']
sumbu_y_asli = df['field.angular.z']
sumbu_y_smooth = df['field.angular.z_smooth']


plt.figure(figsize=(14, 7))

# plt.plot(sumbu_x, sumbu_y_mentah, label='1. Data Mentah', color='red', alpha=0.3, linewidth=1)
# plt.plot(sumbu_x, sumbu_y_asli, label='2. Setelah Filter (Tanpa 0 & Spike)', color='gray', alpha=0.5, linewidth=1.2)
plt.plot(sumbu_x, sumbu_y_smooth, label='Filtered Data', color='blue', linewidth=2.5)

# Pengaturan teks dan tampilan grafik
plt.title(judul, fontsize=14)
plt.xlabel(labelSbX, fontsize=12)
plt.ylabel(labelSbY, fontsize=12)
plt.grid(True, linestyle='--', alpha=0.5)
plt.legend(loc='upper right')

# Menampilkan Grafik
plt.xlim(0, 11)
plt.show()