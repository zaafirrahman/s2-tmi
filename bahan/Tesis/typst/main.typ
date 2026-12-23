#import "itb-tmi.typ": *
#show: tesis

// ---- SAMPUL ----
#page(numbering: none)[
  #set align(center)
  #set par(justify: false, leading: 0.55em)
  #text(size: 14pt, weight: "bold")[PEMBELAJARAN BERORIENTASI KEPUTUSAN DENGAN KELUARAN PROBABILISTIK TERKALIBRASI UNTUK ALOKASI BERTH DAN QUAY CRANE TERINTEGRASI DI BAWAH KETIDAKPASTIAN WAKTU]
  #v(2fr)
  #strong[TESIS \ Karya tulis sebagai salah satu syarat \ untuk memperoleh gelar Magister dari \ Institut Teknologi Bandung]
  #v(1fr)
  #strong[Oleh \ AULYA AZ ZAAFIRRAHMAN \ NIM: 23426014 \ (Program Studi Magister Teknik dan Manajemen Industri)]
  #v(1fr)
  #image("gambar/logo-itb.png", height: 3.5cm)
  #v(1.5fr)
  #text(size: 14pt, weight: "bold")[INSTITUT TEKNOLOGI BANDUNG \ Desember 2026]
]
// halaman kosong di balik sampul
#page(numbering: none)[]

// ---- BAGIAN AWAL (aktifkan bila sudah siap) ----
// #include "bagian-awal.typ"
// #daftar-isi()
// #daftar-gambar()
// #daftar-tabel()

// ---- ISI ----
#pagebreak(weak: true)
#counter(page).update(1)
#include "bab/bab1.typ"
// #include "bab/bab2.typ"
// #include "bab/bab3.typ"
// #include "bab/bab4.typ"
// #include "bab/bab5.typ"

// ---- DAFTAR PUSTAKA ----
#judul-awal[DAFTAR PUSTAKA]
#{
  set par(leading: 0.55em, spacing: 0.55em, hanging-indent: 1.27cm)
  // "dkk." disimpan sebagai penulis terakhir di .bib, jadi "dan" di depannya dibuang
  show "dan dkk.": "dkk."
  bibliography("referensi.bib", title: none, style: "itb.csl")
}
