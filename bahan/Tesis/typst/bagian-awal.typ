#import "itb-tmi.typ": *

#let judul-en = [DECISION-FOCUSED PROBABILISTIC FORECASTING OF VESSEL SERVICE TIME FOR MODEL PREDICTIVE BERTH AND QUAY CRANE ALLOCATION]
#let prodi = [(Program Studi Magister Teknik dan Manajemen Industri)]

// ---- ABSTRAK ----
#judul-awal[ABSTRAK]
#align(center)[
  #judul-besar(judul-en)
  Oleh \ *Aulya Az Zaafirrahman \ NIM: 23426014 \ #prodi*
]
#v(2em)
#emph[(Tulis abstrak bahasa Indonesia di sini: 500 sampai 800 kata, tanpa cetak tebal. Kata kunci maksimal tujuh dan tidak boleh diambil dari tubuh tesis.)]

Kata kunci: kata kunci 1, kata kunci 2

// ---- ABSTRACT ----
#judul-awal[_ABSTRACT_]
#align(center)[
  #emph(judul-besar(judul-en))
  _By_ \ *Aulya Az Zaafirrahman \ NIM: 23426014 \ _(Master’s Program in Industrial Engineering and Management)_*
]
#v(2em)
_(English abstract here, translated from the Indonesian one.)_

Keywords: keyword 1, keyword 2

// ---- PENGESAHAN ----
#judul-awal[HALAMAN PENGESAHAN]
#align(center)[
  #judul-besar(judul-en)
  #v(1em)
  Oleh \ *Aulya Az Zaafirrahman \ NIM: 23426014 \ #text(size: 10pt, prodi)*

  Institut Teknologi Bandung
  #v(2em)
  Menyetujui \ Tim Pembimbing

  Tanggal #box(width: 5cm, repeat[.])
  #v(1em)
  #grid(columns: (1fr, 1fr),
    ..(("Ketua", "Rully Tri Cahyono"), ("Anggota", "Titah Yudistira")).map(((peran, nama)) => [
      #peran #v(3em) #line(length: 5cm, stroke: 0.4pt) (#nama)
    ]))
]

// ---- PEDOMAN PENGGUNAAN ----
#judul-awal[PEDOMAN PENGGUNAAN TESIS]
Tesis Magister yang tidak dipublikasikan terdaftar dan tersedia di Perpustakaan Institut Teknologi Bandung, dan terbuka untuk umum dengan ketentuan bahwa hak cipta ada pada penulis dengan mengikuti aturan HaKI yang berlaku di Institut Teknologi Bandung. Referensi kepustakaan diperkenankan dicatat, tetapi pengutipan atau peringkasan hanya dapat dilakukan seizin penulis dan harus disertai dengan kaidah ilmiah untuk menyebutkan sumbernya.

Sitasi hasil penelitian Tesis ini dapat ditulis dalam bahasa Indonesia sebagai berikut:

#par(hanging-indent: 1.27cm)[Zaafirrahman, A. A. (2026): _Decision-Focused Probabilistic Forecasting of Vessel Service Time for Model Predictive Berth and Quay Crane Allocation_, Tesis Program Magister, Institut Teknologi Bandung.]

dan dalam bahasa Inggris sebagai berikut:

#par(hanging-indent: 1.27cm)[Zaafirrahman, A. A. (2026): _Decision-Focused Probabilistic Forecasting of Vessel Service Time for Model Predictive Berth and Quay Crane Allocation_, Master’s Thesis, Institut Teknologi Bandung.]

Memperbanyak atau menerbitkan sebagian atau seluruh tesis haruslah seizin Dekan Sekolah Pascasarjana, Institut Teknologi Bandung.

// ---- KATA PENGANTAR ----
#judul-awal[KATA PENGANTAR]
(Tulis kata pengantar di sini. Ucapan terima kasih dibatasi pada yang “_scientifically related_”.)
