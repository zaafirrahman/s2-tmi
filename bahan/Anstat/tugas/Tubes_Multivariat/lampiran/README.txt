README - Lampiran Tugas Besar TI5002
Daya Prediksi Sinyal Radar terhadap Arah Return Lima Hari Saham AS (Regresi Logit)

Isi Lampiran
master.csv : Data mentah hasil scraping tracker radar harian (2 Jan - 20 Nov 2026).
panel_raw.csv : Keluaran mentah build_dataset.py: master.csv + komponen skor + return ke depan + variabel pasar. Belum dibersihkan (masih memuat hari libur, ETF, harga rendah, periode warm-up).
data_analisis.dat : Sampel yang sudah dibersihkan dan dipakai pada model (90.841 baris). Teks dipisah tab, baris pertama = nama kolom, nilai kosong = titik (.).
failed_tickers.csv : Ticker yang gagal diunduh dari Yahoo Finance beserta alasannya.
validation.txt : Hasil validasi hitung ulang komponen skor terhadap data scraping.
build_dataset.py : Membuat panel_raw.csv dari master.csv.
analisis_logit.py : Seluruh analisis (penyaringan, model logit, uji ketahanan, validasi) dalam bentuk skrip. Membaca panel_raw.csv.
analisis_versi_notebook.ipynb : Isi yang sama dengan analisis_logit.py dalam bentuk notebook dengan hasil yang sudah tersedia.

Urutan menjalankan: build_dataset.py > analisis_logit.py (atau notebook). Harus satu folder dengan master.csv / panel_raw.csv.

Kolom master.csv (dari scraping)
Date, Ticker : tanggal dan kode saham
Radar_Score : skor radar = selisih harga 14 hari (US$) x lonjakan volume x posisi dalam rentang 325 hari
Distance_% : jarak skor terhadap ambang saham itu sendiri (persentil ke-95 riwayat skor), dalam persen. Nilai > 0 berarti trigger
Price, Price_Change : harga penutupan (US$) dan perubahan harian (persen)
Sniper_Score : skor backtest, hanya ada pada saham yang sedang trigger (tidak dipakai pada model utama)

Kolom tambahan panel_raw.csv (hasil build_dataset.py, selain kolom master)
Close_yf, SCORE_yf : harga penutupan dan skor radar hasil hitung ulang dari Yahoo Finance (untuk validasi)
Mom5/10/14/21 : momentum jendela 5/10/14/21 hari (persen)
Vol_Surge : volume hari t / rata-rata volume 20 hari
Range_Pos : posisi harga dalam rentang tertinggi-terendah 325 hari (0 sampai 1)
ln_Price : ln(harga penutupan)
Ret5, Up5 : return 5 hari ke depan (persen) dan 1 jika naik (selain itu 0)
Hari_Bursa : 1 = hari bursa, 0 = hari libur bursa (harga basi; dibuang pada analisis)
SPY_Ret1, SPY_Fwd5 : return harian SPY dan return SPY 5 hari ke depan
VIX, WTI_Ret1 : level VIX dan return harian minyak WTI
TNX, dTNX : yield obligasi AS 10 tahun dan perubahan hariannya
Ret5_ex, Up5_ex : return 5 hari dikurangi return SPY, dan 1 jika melebihi SPY
Trigger : 1 jika Distance_% > 0

KOLOM data_analisis.dat (data bersih)
Date, Ticker, Up5, Up5_ex, Ret5, Mom5, Mom10, Mom14, Mom21, Vol_Surge, Range_Pos, Trigger, ln_Price, Price, Radar_Score, Distance_%, SPY_Ret1, VIX, WTI_Ret1, TNX, dTNX
Perbedaan dengan panel_raw.csv:
 - hari libur bursa, ETF, saham non-AS (TEF.MC), harga di bawah US$5, dan 20 hari bursa pertama sudah dibuang
 - Ret5 dan Mom5/10/14/21 sudah di-winsorize pada persentil 1 dan 99
 - Up5 = 1 jika return > 0 (return tepat nol dihitung 0)

Pustaka yang diperlukan : pandas, numpy, scipy, statsmodels, scikit-learn, matplotlib, yfinance.