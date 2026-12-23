// Template Tesis Magister ITB (juknis SPs Mei 2019), versi Typst dari itb-tmi.cls

#let font-utama = ("Times New Roman", "Liberation Serif")
#let judul-besar(isi) = align(center, text(size: 14pt, weight: "bold", isi))

#let tesis(body) = {
  set page(paper: "a4", margin: (inside: 4cm, outside: 3cm, y: 3cm), numbering: "1",
    number-align: center + bottom)
  set text(font: font-utama, size: 12pt, lang: "id", hyphenate: false)
  set par(justify: true, leading: 0.85em, spacing: 1.85em)

  set heading(numbering: (..n) => {
    let a = n.pos()
    if a.len() == 1 { "Bab " + numbering("I", ..a) } else { numbering("I.1", ..a) }
  })
  show heading: set text(size: 12pt)
  show heading: set block(above: 1.6em, below: 1.3em)
  show heading.where(level: 1): it => {
    pagebreak(weak: true)
    set text(size: 14pt)
    align(center, block(below: 2em,
      if it.numbering != none [#counter(heading).display()#h(1em)#it.body] else { it.body }))
  }

  set enum(indent: 0.63cm, body-indent: 0.3cm)

  set figure(gap: 8pt)
  set figure.caption(separator: [ ])
  show figure.where(kind: table): set figure.caption(position: top)
  show figure.where(kind: table): set figure(supplement: [Tabel])
  show figure.where(kind: image): set figure(supplement: [Gambar])
  set math.equation(supplement: [Persamaan])

  body
}

// Pembuka bab. Nomor bab ikut dipakai pada gambar, tabel, dan persamaan.
#let bab(nomor, judul, body) = {
  set figure(numbering: n => numbering("I.1", nomor, n))
  set math.equation(numbering: n => numbering("(I.1)", nomor, n))
  counter(figure.where(kind: table)).update(0)
  counter(figure.where(kind: image)).update(0)
  counter(math.equation).update(0)
  heading(level: 1, judul)
  body
}

// Tabel bergaris dengan baris kepala abu-abu
#let tabel(kolom, ukuran: 10pt, ..isi) = {
  set text(size: ukuran)
  set par(justify: false, leading: 0.5em)
  table(
    columns: kolom,
    align: left + horizon,
    inset: (x: 0.19cm, y: 4pt),
    stroke: 0.4pt,
    fill: (_, y) => if y == 0 { rgb("#E7E6E6") },
    ..isi,
  )
}

// Judul halaman awal (masuk daftar isi)
#let judul-awal(judul) = heading(level: 1, numbering: none, judul)

#let daftar-isi() = {
  judul-awal[DAFTAR ISI]
  outline(title: none, indent: auto)
}
#let daftar-gambar() = {
  judul-awal[DAFTAR GAMBAR DAN ILUSTRASI]
  outline(title: none, target: figure.where(kind: image))
}
#let daftar-tabel() = {
  judul-awal[DAFTAR TABEL]
  outline(title: none, target: figure.where(kind: table))
}
