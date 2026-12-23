#import "../itb-tmi.typ": *
#show: bab.with(1, [Pendahuluan])

Bab ini menguraikan latar belakang penelitian beserta konsep-konsep pada judul tesis, kemudian mengidentifikasi masalah berdasarkan data dan merumuskan masalah, tujuan, batasan, asumsi, dan hipotesis. Bagian berikutnya memosisikan penelitian terhadap literatur melalui taksonomi dan tabel posisi, memaparkan pendekatan dan metode penelitian beserta diagram alirnya, pelaksanaan penelitian secara garis besar, dan sistematika penulisan tesis.

== Latar Belakang
Terminal petikemas adalah simpul rantai pasok yang kinerjanya ditentukan oleh cara dermaga (#emph[berth]) dan alat bongkar muat utama, yaitu #emph[quay crane] (QC), dialokasikan kepada kapal yang datang. Alokasi #emph[berth] (#emph[berth allocation problem], BAP) menetapkan kapan dan di mana setiap kapal bersandar, sedangkan alokasi QC (#emph[quay crane assignment problem], QCAP) menetapkan jumlah dan waktu penugasan QC yang menentukan lama kapal dilayani. Kedua keputusan saling bergantung sehingga banyak penelitian memformulasikannya sebagai masalah terintegrasi (BAP-QCAP) @Wang_2024 @Xiang_2021a. Jadwal BAP-QCAP harus memenuhi batasan ruang dan waktu, kapasitas QC, serta keterkaitan antarkapal, dan kualitasnya diukur melalui biaya, terutama biaya keterlambatan keberangkatan kapal.

Jadwal BAP-QCAP disusun dari parameter waktu yang belum diketahui pada saat jadwal dibuat, yaitu waktu kedatangan kapal dan waktu penanganan, yakni lama kapal ditangani QC sejak mulai hingga selesai bongkar muat (di literatur juga disebut #emph[handling time] atau #emph[service time]). Ketidakpastian pada kedua parameter ini disebut ketidakpastian waktu. Penelitian ini mengkaji BAP-QCAP terintegrasi di bawah ketidakpastian waktu dengan memadukan dua konsep, yaitu keluaran probabilistik terkalibrasi dan pembelajaran berorientasi keputusan (#emph[decision-focused learning], DFL). Latar belakang berikut menguraikan bukti kondisi eksisting ketidakpastian waktu, cara literatur menanganinya, kedua konsep tersebut, dan celah yang tersisa.

Data sekunder menunjukkan bahwa ketidakpastian waktu kedatangan terukur besar dan terjadi bersamaan dengan arus petikemas yang membesar. Keandalan jadwal pelayaran petikemas global turun dari puncak 64,7% pada Mei 2026 menjadi 49,9% pada Agustus 2026, level terendah sejak September 2022, dan hanya pulih menjadi 50,6% pada September @SeaIntelligence_2026a @SeaIntelligence_2026b @SeaIntelligence_2026c @SeaIntelligence_2026d. Pada periode yang sama, rata-rata keterlambatan kapal yang terlambat memanjang dari 5,52 hari menjadi 6,81 hari, tertinggi sejak Maret 2022 @SeaIntelligence_2026b @SeaIntelligence_2026c. Dengan demikian, sekitar separuh kedatangan tidak sesuai dengan jadwal yang menjadi dasar perencanaan terminal. Pola ini tidak khas satu pelabuhan: World Bank mencatat bahwa kapal masuk Singapura yang tiba di luar jadwal naik dari 77% pada 2023 menjadi 85% pada 2024, dan muatan yang tertunda akibat gangguan pelabuhan global rata-rata sekitar 2 juta TEUs pada 2024, tertinggi sejak 2022 @WorldBank_2025 @SPGlobal_2025. Di sisi permintaan, #emph[throughput] IPC Terminal Petikemas, yang mencakup enam area kerja termasuk Tanjung Priok, naik 13,2% dari 3.177.939 TEUs pada 2024 menjadi 3.597.487 TEUs pada 2025 @IPCTPK_2026, sementara Pelabuhan Tanjung Priok menangani sekitar 8,3 juta TEUs pada 2025, naik sekitar 6% dari 7,827 juta TEUs pada 2024 @LloydsList_2026. Terminal 2 Petikemas mulai diujicobakan pada Agustus 2026 @Pelindo_2026. Kecenderungan kedatangan dan kecenderungan arus tersebut terjadi pada periode yang sama, tetapi keterkaitannya dengan biaya keputusan BAP-QCAP belum diukur pada data itu. Angka keandalan bersifat global dan angka #emph[throughput] bersifat agregat perusahaan atau pelabuhan, bukan catatan kedatangan per kapal di Tanjung Priok, sehingga bukti ini memperlihatkan besaran ketidakpastian kedatangan secara umum dan belum mengukur galat pada kasus yang diteliti.

Literatur BAP-QCAP menangani ketidakpastian waktu tersebut, tanpa komponen prediktor, melalui empat keluarga pendekatan: pemrograman stokastik dua tahap berbasis skenario @Schepler_2019 @Liu_2022a @Zhen_2022, optimasi robust dengan himpunan ketidakpastian (#cite(<Xiang_2021a>, form: "author"), 2021a dan 2021b; #cite(<Rodrigues_2021>, form: "author"), #cite(<Rodrigues_2021>, form: "year")), optimasi robust berbasis distribusi (#emph[distributionally robust optimization], DRO) @Agra_2022 @Wang_2025a, serta simulasi-optimasi @Jia_2020 @Leon_2021. Secara umum, model yang memperhitungkan ketidakpastian secara eksplisit melaporkan biaya atau keterlambatan yang lebih rendah daripada aturan #emph[first-come-first-served] (FCFS) dan solusi deterministik @Xiang_2021a @Zhen_2022. #cite(<Zhen_2022>, form: "prose") juga melaporkan bahwa ketidakpastian waktu penanganan menaikkan biaya lebih besar daripada ketidakpastian waktu kedatangan, sehingga kedua sumber ketidakpastian itu perlu diperlakukan bersama.

Perkembangan terbaru memanfaatkan pembelajaran mesin untuk mengganti estimasi waktu kedatangan (#emph[estimated time of arrival], ETA) yang dilaporkan manusia dengan prediksi waktu kedatangan kapal (#emph[vessel arrival time], VAT). Prediksi berbasis fitur AIS dan data panggilan pelabuhan diumpankan ke model BAP dan dilaporkan memperbaiki keputusan: skenario berbasis VAT mengungguli ETA pada seluruh 40 instans dengan penurunan nilai objektif keseluruhan 35,96% @Fei_2026, integrasi #emph[random forest] menurunkan #emph[service delay] dan biaya bahan bakar masing-masing 5,95% dan 4,88% @Yu_2023, dan penjadwalan berbasis VAT menurunkan biaya keterlambatan keberangkatan pada BAP diskret maupun kontinu @Chu_2026. #cite(<Zhang_2025>, form: "prose") menunjukkan bahwa galat ETA berdampak lebih besar ketika #emph[berth] langka, sedangkan prediksi waktu penanganan kapal juga telah dikembangkan @Yan_2024. Pada seluruh studi tersebut, strukturnya adalah #emph[predict-then-optimize] (PtO), yakni prediktor dilatih lebih dulu untuk meminimalkan galat prediksi, misalnya #emph[mean absolute error] (MAE), lalu keluarannya dipakai sebagai parameter model optimasi.

Struktur PtO memiliki dua karakteristik yang tercatat dalam literatur. Pertama, keluaran prediktor diperlakukan sebagai nilai pasti: #cite(<Fei_2026>, form: "prose") memasukkan VAT sebagai input deterministik, dan #cite(<Chu_2026>, form: "prose") mengasumsikan waktu operasi tetap. Kedua, kriteria pelatihan prediktor (galat prediksi) tidak sama dengan kriteria evaluasi keputusan (biaya atau #emph[regret]), dan bukti kuantitatif menunjukkan keduanya dapat berlawanan arah. Pada penjadwalan sistem energi, MAE turun dari 13,99 menjadi 11,64 sementara #emph[regret] naik dari 12,40 menjadi 14,26 @Wang_2025b. Pada prediksi waktu #emph[turnaround] kapal, yaitu lama kapal berada di pelabuhan, peningkatan kualitas ETA saja memberi manfaat kecil atau bahkan negatif @Bouchard_2026.

Konsep pertama pada judul penelitian ini, keluaran probabilistik terkalibrasi, adalah salah satu cara memperhitungkan ketidakpastian prediksi. Prediktor tidak lagi menghasilkan satu nilai, melainkan kuantil atau distribusi waktu, misalnya kuantil ke-10, ke-50, dan ke-90 waktu kedatangan. Keluaran probabilistik disebut terkalibrasi bila frekuensi empirisnya sesuai dengan probabilitas nominalnya, misalnya interval nominal 90% memuat realisasi pada sekitar 90% kasus. Kalibrasi #emph[conformal] (#emph[conformalized quantile regression]) menyesuaikan kuantil pada data kalibrasi yang terpisah sehingga cakupan tersebut terjamin pada sampel hingga, dengan syarat data kalibrasi dan data uji dapat dipertukarkan (#emph[exchangeable]) @Sheng_2026 @Makhado_2026 @Patel_2024. Kuantil terkalibrasi kemudian dapat dijadikan skenario atau himpunan ketidakpastian pada model optimasi. Pada penjadwalan #emph[berth], #cite(<Kolley_2023>, form: "prose") membangkitkan skenario dari empat model prediksi dan melaporkan #emph[true service level] 78,88% dibanding 65,49% serta waktu tunggu 566 dibanding 902 menit. #cite(<Sheng_2026>, form: "prose") membangun prakiraan probabilistik ketersediaan #emph[berth] dengan kalibrasi #emph[conformal] dan memasukkannya ke optimasi berbasis skenario melalui #emph[sample average approximation] (SAA), dengan keunggulan yang membesar dari 1,07% menjadi 4,50% ketika biaya gangguan naik. #cite(<Makhado_2026>, form: "prose") memakai interval #emph[conformal] untuk waktu kedatangan dan waktu penanganan pada BAP-QCAP, dan melaporkan bahwa 98,1% perbaikan objektif berasal dari interval #emph[conformal] dan hanya 1,9% dari prediksi pembelajaran mesin. Temuan ini mengisyaratkan bahwa representasi ketidakpastian lebih menentukan daripada akurasi titik. Ketiga studi tersebut tetap berpola PtO, yakni prediktor dan kalibrasinya dilatih tanpa memperhitungkan keputusan hilir.

Konsep kedua pada judul, pembelajaran berorientasi keputusan (DFL), yang pada keluarga awalnya disebut #emph[smart predict-then-optimize] (SPO), melatih prediktor langsung terhadap kualitas keputusan. Parameter prediktor dipilih untuk menurunkan #emph[regret], yaitu selisih biaya antara keputusan yang diambil dari keluaran prediktor dan keputusan optimal dengan informasi sempurna, dan bukan untuk menurunkan galat prediksi. Pada #emph[mixed-integer linear programming] (MILP), solusi optimasi tidak terdiferensiasi terhadap parameter, sehingga DFL memakai fungsi pengganti konveks, diferensiasi implisit, atau #emph[smoothing]. #cite(<Elmachtoub_2021>, form: "prose") memperkenalkan SPO+, yaitu batas atas konveks dari fungsi kerugian SPO yang konsisten secara Fisher di bawah asumsi distribusi kontinu dan simetris, dengan parameter tak pasti berada pada fungsi objektif. DFL kemudian dipakai pada MILP, penjadwalan, dan alokasi sumber daya di luar BAP-QCAP: #cite(<Guo_2026>, form: "prose") melaporkan penurunan #emph[regret] hampir 50% pada masalah #emph[rebalancing] kendaraan, #cite(<Li_2026>, form: "prose") melaporkan penurunan biaya operasional 17,1% dan penalti keterlambatan 16,9% pada penjadwalan #emph[retrofit] tempat penumpukan petikemas (#emph[container yard]), dan #emph[benchmark] lintas masalah menunjukkan bahwa DFL mengungguli PtO pada 7 dari 8 kasus @Geng_2024. DFL juga mulai memanfaatkan atau berdampingan dengan keluaran probabilistik. #cite(<Jia_2024>, form: "prose") memakai prediktor kuantil untuk membangkitkan skenario pada #emph[inventory routing] dan melaporkan bahwa pendekatannya menutup 61,60% selisih terhadap solusi #emph[oracle], dibanding 30,20% untuk #emph[prediction-focused learning]. #cite(<Tian_2024>, form: "prose") dan #cite(<Qi_2023>, form: "prose") mengestimasi distribusi kondisional secara terintegrasi dengan optimasi, #cite(<Kong_2025>, form: "prose") mengembangkan DFL tanpa asumsi distribusi, #cite(<Stratigakos_2025>, form: "prose") menggabungkan prakiraan probabilistik secara berorientasi keputusan, serta #cite(<Patel_2024>, form: "prose") dan #cite(<Im_2025>, form: "prose") memakai #emph[conformal prediction] untuk membentuk himpunan ketidakpastian pada optimasi robust.

Kedua klaster literatur tersebut, yaitu BAP-QCAP dengan keluaran probabilistik dan DFL, belum bertemu. Berdasarkan kajian literatur sistematis penelitian ini, DFL pada konteks pelabuhan hanya muncul pada penjadwalan #emph[power-logistics] pelabuhan gabungan @Pu_2026, dan beberapa studi domain secara eksplisit mengusulkan integrasi #emph[end-to-end] sebagai riset lanjutan @Chu_2026 @Yan_2024. Penggunaan keluaran probabilistik terkalibrasi pada BAP-QCAP sendiri masih terbatas pada jalur skenario atau interval berpola PtO @Sheng_2026 @Makhado_2026. Akibatnya, belum ada bukti, baik yang mendukung maupun yang menolak, bahwa DFL yang memakai kuantil terkalibrasi memberi keuntungan dibanding PtO pada BAP-QCAP terintegrasi di bawah ketidakpastian waktu.

Celah ini relevan secara ilmiah maupun praktis. Dari sisi ilmiah, penelitian ini menguji apakah pola yang dilaporkan di luar domain pelabuhan, yakni keunggulan DFL atas PtO dan nilai keluaran probabilistik atas prediksi titik, berlaku pada keputusan BAP-QCAP yang memiliki struktur kendala waktu dan kapasitas yang ketat. Dari sisi praktis, keputusan BAP-QCAP dibuat berulang pada horizon bergulir, dan model robust atau stokastik dengan penyelesaian eksak hanya layak untuk instans kecil @Liu_2022b, sehingga kerangka yang diusulkan harus disertai pengendalian beban komputasi. Pendekatan #emph[receding horizon] pada BAP-QCAP telah dilaporkan menurunkan biaya total dibanding aturan FCFS dan metaheuristik, termasuk pada data aktual @Cahyono_2019.

== Masalah Penelitian

=== Identifikasi Masalah
Masalah diidentifikasi dari bukti data pada @tab:bukti, yang mencakup data kuantitatif dan kualitatif. Seluruh bukti pada tabel adalah data sekunder. Data per kapal pada kasus yang diteliti, yaitu galat ETA historis terhadap waktu kedatangan aktual, diukur pada tahap penyiapan data untuk memeriksa apakah pola global tersebut berlaku pada kasus ini.

#figure(
  tabel((3.28cm, 5.38cm, 2.38cm, 2.48cm), ukuran: 10pt,
  table.header([#strong[Kondisi eksisting]], [#strong[Bukti]], [#strong[Jenis data]], [#strong[Sumber]]),
  [Kedatangan kapal menyimpang dari jadwal], [Keandalan jadwal global turun dari 64,7% (Mei 2026) menjadi 49,9% (Agustus 2026); rata-rata keterlambatan kapal terlambat naik dari 5,52 menjadi 6,81 hari], [Sekunder, kuantitatif], [#cite(<SeaIntelligence_2026b>, form: "prose")\; #cite(<SeaIntelligence_2026c>, form: "prose")],
  [Penyimpangan terjadi di pelabuhan besar], [Kapal masuk Singapura di luar jadwal naik dari 77% (2023) menjadi 85% (2024); muatan tertunda sekitar 2 juta TEUs pada 2024], [Sekunder, kuantitatif], [#cite(<WorldBank_2025>, form: "prose")\; #cite(<SPGlobal_2025>, form: "prose")],
  [Arus petikemas di Indonesia membesar], [#emph[Throughput] IPC Terminal Petikemas naik 13,2% (2024 ke 2025); Tanjung Priok naik sekitar 6%; Terminal 2 Petikemas diujicobakan Agustus 2026], [Sekunder, kuantitatif dan kualitatif], [#cite(<IPCTPK_2026>, form: "prose")\; #cite(<LloydsList_2026>, form: "prose")\; #cite(<Pelindo_2026>, form: "prose")],
  [Galat prediksi yang lebih kecil tidak selalu menurunkan biaya keputusan], [MAE turun dari 13,99 ke 11,64 sementara #emph[regret] naik dari 12,40 ke 14,26 (sistem energi); peningkatan kualitas ETA saja memberi manfaat kecil atau negatif (waktu #emph[turnaround] kapal)], [Sekunder, kuantitatif], [#cite(<Wang_2025b>, form: "prose")\; #cite(<Bouchard_2026>, form: "prose")],
  [Studi PtO pada #emph[berth] memperlakukan keluaran prediktor sebagai nilai pasti], [VAT sebagai input deterministik; waktu operasi diasumsikan tetap], [Sekunder, kualitatif (telaah literatur)], [#cite(<Fei_2026>, form: "prose")\; #cite(<Chu_2026>, form: "prose")],
  [DFL dan keluaran probabilistik terkalibrasi belum bertemu pada BAP-QCAP], [DFL pada pelabuhan hanya ditemukan pada penjadwalan #emph[power-logistics]; kuantil atau interval terkalibrasi pada BAP-QCAP berpola PtO], [Sekunder, kualitatif (hasil kajian literatur sistematis)], [#cite(<Pu_2026>, form: "prose")\; #cite(<Sheng_2026>, form: "prose")\; #cite(<Makhado_2026>, form: "prose")],
),
  kind: table,
  placement: auto,
  caption: [Bukti data untuk identifikasi masalah.],
) <tab:bukti>

Berdasarkan @tab:bukti, tiga masalah diidentifikasi.
+ Waktu kedatangan kapal menyimpang dari jadwal pada tingkat yang terukur, sehingga parameter waktu yang menjadi input BAP-QCAP tidak diketahui pada saat jadwal disusun.
+ Pada PtO, prediktor dilatih untuk meminimalkan galat prediksi, sedangkan keputusan dinilai dari biaya atau #emph[regret], dan bukti kuantitatif menunjukkan kedua kriteria tersebut dapat berlawanan arah.
+ DFL dan keluaran probabilistik terkalibrasi masing-masing menunjukkan perbaikan pada domain lain atau pada alur PtO, tetapi keduanya belum diuji bersama pada BAP-QCAP terintegrasi, sehingga belum diketahui apakah perbaikan tersebut berlaku pada keputusan alokasi #emph[berth] dan QC.

=== Rumusan Masalah
Misalkan jadwal BAP-QCAP disusun berulang pada horizon bergulir dengan informasi kontekstual (fitur AIS, data panggilan pelabuhan, dan kondisi #emph[berth]), sementara waktu kedatangan dan waktu penanganan realisasinya belum diketahui. Pada PtO, prediktor dilatih untuk meminimalkan galat, padahal yang dikehendaki adalah biaya keputusan yang rendah setelah realisasi waktu diketahui. Selisih antara biaya keputusan yang diambil dari keluaran prediktor dan biaya keputusan optimal dengan informasi sempurna dinyatakan sebagai #emph[regret]:
$ R(theta) = E [ c(x^* (hat(c)_theta (z)), xi) - c(x^* (xi), xi) ] $ <eq:regret>
dengan:
#[
#set par(spacing: 0.85em)
$R(theta)$ = #emph[regret] yang diharapkan dari prediktor berparameter $theta$

$z$ = fitur kontekstual (jejak AIS, data panggilan pelabuhan, kondisi #emph[berth])

$xi$ = realisasi waktu kedatangan dan waktu penanganan kapal

$hat(c)_theta (z)$ = keluaran prediktor, yaitu kuantil terkalibrasi yang dijadikan skenario

$x^* (dot.c)$ = keputusan BAP-QCAP hasil model optimasi

$c(x, xi)$ = biaya keputusan $x$ pada realisasi $xi$, terutama biaya keterlambatan keberangkatan kapal.
]

Berdasarkan identifikasi masalah dan @eq:regret, penelitian ini menjawab satu pertanyaan penelitian berikut.
#pad(x: 1cm)[
Apakah DFL yang memakai keluaran probabilistik terkalibrasi (kuantil terkalibrasi) atas waktu kedatangan dan waktu penanganan menghasilkan keputusan BAP-QCAP terintegrasi dengan #emph[regret out-of-sample] yang lebih rendah daripada PtO dan optimasi robust atau DRO, di bawah ketidakpastian waktu?
]
Rincian jawaban atas pertanyaan tersebut, yaitu besarnya selisih #emph[regret], kondisi operasional yang memengaruhinya, dan beban komputasinya, dinyatakan pada tujuan penelitian agar jawaban tidak tumpang tindih.

=== Tujuan Penelitian
Tujuan penelitian ini adalah menjawab pertanyaan penelitian melalui empat tujuan berikut.
+ Merumuskan dan mengimplementasikan kerangka DFL berbasis kuantil terkalibrasi untuk BAP-QCAP terintegrasi di bawah ketidakpastian waktu kedatangan dan waktu penanganan.
+ Mengukur selisih #emph[regret out-of-sample] antara kerangka tersebut dan metode pembanding (PtO prediksi titik, PtO skenario kuantil, optimasi robust, dan DRO) pada data yang sama, serta memisahkan kontribusi kuantifikasi ketidakpastian dari kontribusi DFL.
+ Mengidentifikasi kondisi operasional (tingkat ketidakpastian waktu, tingkat kekangan kapasitas #emph[berth] dan QC, serta besar biaya gangguan) yang membuat keunggulan DFL muncul atau tidak muncul.
+ Mengukur beban komputasi pelatihan, inferensi, dan penyelesaian model optimasi dengan protokol seragam antarmetode, serta pengendaliannya melalui horizon bergulir dan reduksi skenario.
Setiap tujuan menghasilkan luaran yang diklaim pada kesimpulan, sebagaimana dirangkum pada @tab:tujuan.

#figure(
  tabel((1.68cm, 4.78cm, 4.78cm, 2.28cm), ukuran: 10pt,
  table.header([#strong[Tujuan]], [#strong[Luaran]], [#strong[Klaim pada kesimpulan]], [#strong[Hipotesis]]),
  [1], [Formulasi model BAP-QCAP dua tahap berbasis skenario, prosedur DFL dengan kalibrasi #emph[conformal], dan implementasinya], [Kerangka DFL berbasis kuantil terkalibrasi untuk BAP-QCAP dapat dirumuskan dan dilatih], [—],
  [2], [Tabel #emph[regret out-of-sample], biaya total, dan biaya keterlambatan seluruh metode beserta uji #emph[Wilcoxon signed-rank]; analisis atribusi], [Besar selisih #emph[regret] DFL terhadap tiap metode pembanding, dan porsi perbaikan yang berasal dari kuantifikasi ketidakpastian dan dari DFL], [H1, H3],
  [3], [Analisis sensitivitas terhadap tingkat ketidakpastian, kekangan kapasitas, dan biaya gangguan], [Kondisi operasional tempat DFL unggul atau tidak unggul], [H2],
  [4], [Tabel waktu pelatihan, inferensi, dan penyelesaian dengan protokol seragam], [Beban komputasi tambahan DFL dan apakah jadwal tetap dapat diperbarui dalam batas waktu operasional], [H4],
),
  kind: table,
  placement: auto,
  caption: [Keterkaitan tujuan, luaran, klaim pada kesimpulan, dan hipotesis.],
) <tab:tujuan>

=== Batasan Masalah
Batasan masalah ditetapkan sebagai berikut agar penelitian terfokus pada celah yang dipilih.
+ Keputusan yang dikaji adalah posisi dan waktu sandar kapal serta jumlah QC yang ditugaskan pada satu terminal petikemas dengan tata letak #emph[berth] tetap.
+ Sumber ketidakpastian yang dimodelkan adalah waktu kedatangan dan waktu penanganan. Ketidakpastian ketersediaan #emph[berth] dan produktivitas QC sebagai sumber tersendiri berada di luar lingkup.
+ Ketidakpastian ditempatkan pada tahap kedua (rekursi) model berbasis skenario sehingga parameter tak pasti memengaruhi biaya keterlambatan dan bukan kelayakan jadwal. Penempatan ini sesuai dengan kerangka SPO yang dibuktikan untuk parameter pada fungsi objektif @Elmachtoub_2021. Penanganan parameter tak pasti di dalam kendala, yang di literatur baru dijangkau oleh optimasi robust dengan himpunan #emph[conformal] @Im_2025, berada di luar lingkup.
+ Rute DFL yang dievaluasi dibatasi pada tiga rute, yaitu fungsi pengganti konveks bergaya SPO+, diferensiasi implisit melalui kondisi KKT, dan #emph[stochastic smoothing] atau pendekatan tanpa asumsi distribusi.
+ Data yang dipakai adalah data historis sekunder (data panggilan pelabuhan dan AIS). Bila data operasional terminal tidak tersedia dalam jumlah memadai, instans sintetis yang dikalibrasi terhadap data tersebut dipakai untuk menguji kondisi ketidakpastian dan kekangan kapasitas yang berbeda.
+ Validasi dilakukan melalui #emph[replay] data historis dan simulasi. Uji lapangan berada di luar lingkup.

=== Asumsi Penelitian
Asumsi berikut dipakai dan diperiksa kembali pada perumusan model di Bab III.
+ Jaminan cakupan kalibrasi #emph[conformal] mengasumsikan data kalibrasi dan data uji dapat dipertukarkan (#emph[exchangeable]). Pergeseran distribusi diuji sebagai analisis sensitivitas, bukan sebagai asumsi yang dijamin.
+ Fitur kontekstual yang dipakai prediktor (jejak AIS, data panggilan pelabuhan, dan kondisi #emph[berth]) tersedia pada saat keputusan diambil.
+ Parameter selain waktu kedatangan dan waktu penanganan, yaitu panjang dermaga, jumlah QC yang tersedia, dan biaya satuan keterlambatan, diketahui dan tetap selama horizon perencanaan.

=== Hipotesis
Hipotesis berikut diuji pada tahap evaluasi dan dapat ditolak oleh hasil eksperimen.
#[
#set enum(numbering: "H1.", indent: 0pt)
+ DFL menghasilkan #emph[regret out-of-sample] yang lebih rendah daripada PtO pada prediktor berarsitektur sama, meskipun galat prediksinya sama atau lebih besar.
+ Keuntungan DFL terhadap PtO lebih besar ketika kapasitas #emph[berth] dan QC ketat dan biaya gangguan tinggi, mengingat dampak galat ETA yang lebih besar pada #emph[berth] yang langka @Zhang_2025 dan keunggulan skenario probabilistik yang membesar bersama biaya gangguan @Sheng_2026.
+ Skenario dari kuantil terkalibrasi menghasilkan keputusan yang lebih baik daripada prediksi titik, dan DFL memberi perbaikan tambahan di atas PtO skenario kuantil, sehingga kontribusi kuantifikasi ketidakpastian dan kontribusi DFL dapat dipisahkan @Makhado_2026.
+ Dengan horizon bergulir dan reduksi skenario, tambahan beban komputasi DFL dapat dikendalikan sehingga jadwal tetap dapat diperbarui dalam batas waktu operasional.
]

== Posisi Penelitian

=== Taksonomi Literatur
<sec:taksonomi>
Literatur yang dikaji dalam kajian literatur sistematis (71 artikel) dipetakan dengan taksonomi yang disusun secara #emph[top-down]. Dalam pengembangan taksonomi, pendekatan #emph[top-down] (dari konseptual ke empiris) menetapkan dimensi klasifikasi lebih dulu dari kerangka konseptual lalu menguji dan melengkapinya dengan artikel, sedangkan pendekatan #emph[bottom-up] (dari empiris ke konseptual) membentuk kelompok dari kemiripan artikel itu sendiri @Nickerson_2013. Dimensi taksonomi ini ditetapkan lebih dulu dari struktur alur prediksi-optimasi pada kerangka PtO dan SPO @Elmachtoub_2021, yaitu:
+ cara ketidakpastian direpresentasikan pada model optimasi: tanpa ketidakpastian, nilai titik, skenario atau himpunan ketidakpastian, atau kuantil dan interval terkalibrasi; dan
+ cara prediktor dilatih: tanpa prediktor, meminimalkan galat prediksi, atau meminimalkan #emph[regret] keputusan.
Setiap artikel dikodekan berdasarkan metode utama yang diusulkannya, bukan metode pembandingnya, dan ditempatkan pada satu sel taksonomi, ditambah satu atribut domain keputusan (alokasi #emph[berth] dan QC atau di luar itu).

Pendekatan #emph[top-down] dipilih karena lebih sesuai dengan tujuan taksonomi ini dengan tiga alasan. Pertama, tujuannya adalah memosisikan penelitian dan menemukan sel yang belum terisi, bukan menemukan topik baru. Pertanyaan penelitian sudah menetapkan dua konstruk, yaitu representasi ketidakpastian dan orientasi pelatihan prediktor, sedangkan pendekatan #emph[bottom-up] cenderung menghasilkan kelompok menurut nama metode atau domain aplikasi yang tidak memperlihatkan sel kosong pada kombinasi kedua konstruk. Kedua, literatur berasal dari dua klaster yang berbeda, yakni riset operasi pelabuhan dan DFL, dan tidak ada skema klasifikasi tunggal yang mencakup keduanya. Dimensi yang diturunkan dari kerangka konseptual memberi sumbu bersama bagi kedua klaster, sedangkan pengelompokan #emph[bottom-up] akan terpisah menurut klaster. Ketiga, aturan pengodean yang eksplisit pada dimensi yang tetap membuat pemetaan dapat diulang oleh peneliti lain dan membuat setiap artikel masuk tepat satu sel. Risiko pendekatan ini adalah bias konfirmasi, yaitu kecenderungan memetakan artikel agar celah yang dicari tampak kosong. Risiko itu dikendalikan dengan menyediakan kategori terbuka untuk artikel yang tidak sesuai dengan kategori yang ada dan dengan memverifikasi klaim celah terhadap teks lengkap pada tahap pertama pelaksanaan penelitian.

=== Tabel Posisi Penelitian
Hasil pemetaan dirangkum pada @tab:posisi. Berdasarkan kajian literatur sistematis, kombinasi domain alokasi #emph[berth] dan QC, kuantil terkalibrasi sebagai representasi ketidakpastian, dan pelatihan yang meminimalkan #emph[regret] keputusan belum ditemukan. Kombinasi tersebut menjadi posisi penelitian ini.

#figure(
  [
  #tabel((3.08cm, 2.28cm, 2.98cm, 2.98cm, 2.58cm), ukuran: 9pt,
  table.header([#strong[Kelompok studi]], [#strong[Domain keputusan]], [#strong[Representasi ketidakpastian]], [#strong[Pelatihan prediktor]], [#strong[Contoh rujukan]]),
  [Optimasi stokastik, robust, DRO, dan simulasi-optimasi], [#emph[Berth] dan QC], [Skenario, himpunan ketidakpastian, atau himpunan ambiguitas], [Tidak ada komponen prediktor], [#cite(<Liu_2022a>, form: "prose")\; #cite(<Xiang_2021a>, form: "prose")\; #cite(<Agra_2022>, form: "prose")\; #cite(<Leon_2021>, form: "prose")],
  [PtO dengan prediksi titik waktu kapal], [#emph[Berth] dan QC], [Nilai titik (VAT atau ETA terprediksi)], [Meminimalkan galat prediksi], [#cite(<Fei_2026>, form: "prose")\; #cite(<Chu_2026>, form: "prose")\; #cite(<Yu_2023>, form: "prose")],
  [PtO dengan keluaran probabilistik], [#emph[Berth] dan QC], [Kuantil, interval #emph[conformal], atau skenario dari beberapa model], [Tidak dilatih terhadap keputusan hilir], [#cite(<Sheng_2026>, form: "prose")\; #cite(<Makhado_2026>, form: "prose")\; #cite(<Kolley_2023>, form: "prose")],
  [DFL atau SPO dengan prediksi titik], [Di luar #emph[berth] dan QC, termasuk #emph[power-logistics] pelabuhan], [Nilai titik], [Meminimalkan #emph[regret] atau kerugian keputusan hilir], [#cite(<Elmachtoub_2021>, form: "prose")\; #cite(<Guo_2026>, form: "prose")\; #cite(<Pu_2026>, form: "prose")],
  [DFL dengan keluaran distribusi atau kuantil], [Di luar #emph[berth] dan QC], [Distribusi, kuantil, atau skenario dari kuantil], [Meminimalkan #emph[regret] atau terintegrasi dengan optimasi], [#cite(<Jia_2024>, form: "prose")\; #cite(<Qi_2023>, form: "prose")\; #cite(<Kong_2025>, form: "prose")\; #cite(<Stratigakos_2025>, form: "prose")],
  [#emph[Conformal prediction] untuk himpunan ketidakpastian pada optimasi robust], [Di luar #emph[berth] dan QC], [Himpunan #emph[conformal]], [Bervariasi antarstudi], [#cite(<Patel_2024>, form: "prose")\; #cite(<Im_2025>, form: "prose")],
  [#strong[Penelitian ini]], [#strong[#emph[Berth] dan QC]], [#strong[Kuantil terkalibrasi yang dijadikan skenario tahap kedua]], [#strong[Meminimalkan #emph[regret] keputusan BAP-QCAP]], [#strong[Penelitian ini]],
)
  #align(left, text(size: 12pt)[Sumber: sintesis kajian literatur sistematis penelitian ini (71 artikel).])
],
  kind: table,
  placement: top,
  caption: [Posisi penelitian terhadap kelompok literatur terkait.],
) <tab:posisi>

=== Kebaruan dan Kontribusi Penelitian
Penelitian ini diharapkan memberi tiga kontribusi yang bersesuaian dengan tujuan penelitian. Pertama, kontribusi metodologis (Tujuan 1) berupa kerangka DFL berbasis kuantil terkalibrasi untuk BAP-QCAP yang, berdasarkan kajian literatur sistematis yang mendasarinya, belum ditemukan pada literatur. Kedua, kontribusi empiris (Tujuan 2 dan 3) berupa perbandingan terkontrol antara DFL, PtO, dan optimasi robust beserta kondisi di mana keuntungan DFL muncul atau tidak muncul, yang memberi bukti langsung pada domain pelabuhan untuk pertanyaan yang selama ini dijawab dengan bukti dari domain lain. Ketiga, kontribusi praktis (Tujuan 4) berupa protokol pelaporan beban komputasi dan pedoman bagi perencana terminal untuk menimbang biaya pelatihan terhadap penghematan keterlambatan.

== Pendekatan dan Metode Penelitian
Penelitian ini merupakan penelitian kuantitatif berbasis pemodelan dan eksperimen komputasi dengan data sekunder, sejalan dengan pola evaluasi yang dominan pada literatur BAP-QCAP dan DFL. Bagian ini menguraikan kerangka pendekatan, model optimasi, prediktor probabilistik, DFL, serta metode pembanding dan metrik evaluasi.

=== Kerangka Pendekatan
Pendekatan penelitian adalah perbandingan terkontrol antara beberapa jalur prediksi-optimasi pada model BAP-QCAP dan data yang sama. Posisi pendekatan ini terhadap literatur ditunjukkan pada @tab:posisi, sedangkan tahapan penelitian ditunjukkan oleh diagram alir pada @fig:alir.

#figure(
  image("../gambar/gambar1.png", width: 7.8cm),
  placement: auto,
  caption: [Diagram alir penelitian.],
) <fig:alir>

=== Model Optimasi
Model dasar adalah MILP dua tahap berbasis skenario untuk BAP-QCAP. Keputusan tahap pertama berupa urutan, posisi, dan waktu sandar rencana serta jumlah QC yang ditugaskan. Tahap kedua (rekursi) menyesuaikan waktu mulai dan selesai layanan terhadap realisasi skenario waktu kedatangan dan waktu penanganan, kemudian menghitung penalti keterlambatan, mengikuti struktur dua tahap pada #cite(<Liu_2022a>, form: "prose") dan #cite(<Zhen_2022>, form: "prose").

=== Prediktor Probabilistik dan Kalibrasi
Prediktor menghasilkan kuantil waktu kedatangan dan waktu penanganan dari fitur kontekstual, seperti jejak AIS, jadwal pelayaran, ETA yang dilaporkan, dan karakteristik kapal. Fitur AIS dilaporkan paling kritis pada prediksi waktu kedatangan @Chu_2026 dan model berbasis pohon umumnya kuat pada data tabular waktu kapal @Fei_2026 @Yan_2024, sehingga #emph[gradient boosting] dan jaringan saraf kuantil menjadi kandidat arsitektur prediktor. Kalibrasi memakai #emph[conformalized quantile regression] sebagaimana pada #cite(<Sheng_2026>, form: "prose") dan #cite(<Makhado_2026>, form: "prose"), dengan kualitas kalibrasi dievaluasi melalui cakupan interval (#emph[prediction interval coverage probability], PICP) dan #emph[weighted interval score] (WIS).

=== Pembelajaran Berorientasi Keputusan
Parameter prediktor dilatih dengan menurunkan #emph[regret] keputusan. Karena solusi MILP tidak terdiferensiasi terhadap parameter, penelitian ini mengevaluasi tiga rute DFL yang ada di literatur, yakni fungsi pengganti konveks bergaya SPO+ @Elmachtoub_2021, diferensiasi implisit melalui kondisi Karush-Kuhn-Tucker (KKT) pada relaksasi terdiferensiasi @Pu_2026, dan #emph[stochastic smoothing] atau pendekatan tanpa asumsi distribusi @Kong_2025. Skenario yang dibangkitkan dari kuantil terkalibrasi dimasukkan ke lapisan optimasi, mengikuti gagasan pembangkitan skenario pada #cite(<Jia_2024>, form: "prose") dan estimasi distribusi kondisional terintegrasi pada #cite(<Qi_2023>, form: "prose"). Agar kuantil tetap terkalibrasi setelah DFL, kalibrasi #emph[conformal] diterapkan kembali pada data kalibrasi yang terpisah, mengikuti penggunaan #emph[conformal prediction] dalam alur keputusan oleh #cite(<Patel_2024>, form: "prose") dan #cite(<Im_2025>, form: "prose").

=== Metode Pembanding dan Evaluasi
Metode pembanding terdiri atas empat jalur: (a) PtO prediksi titik VAT atau ETA @Fei_2026 @Chu_2026; (b) PtO skenario kuantil dengan SAA tanpa DFL @Sheng_2026 @Kolley_2023; (c) optimasi robust dua tahap @Xiang_2021b; dan (d) DRO @Agra_2022 @Wang_2025a sejauh waktu penelitian memungkinkan. Evaluasi dilakukan secara #emph[out-of-sample] melalui #emph[replay] data historis dengan pembagian kronologis menjadi data latih, validasi, dan uji. Kualitas keputusan diukur dengan #emph[regret], biaya total, dan biaya keterlambatan; kualitas prediksi dengan MAE, PICP, dan WIS; serta kelayakan jadwal. Perbedaan antarmetode diuji secara statistik dengan uji #emph[Wilcoxon signed-rank] sebagaimana pada #cite(<Makhado_2026>, form: "prose"), dan analisis atribusi dipakai untuk memisahkan kontribusi kuantifikasi ketidakpastian dari kontribusi DFL. Waktu pelatihan, inferensi, dan penyelesaian model optimasi dilaporkan terpisah dengan protokol seragam, karena #cite(<Geng_2024>, form: "prose") mencatat bahwa waktu persiapan model tidak selalu dihitung sehingga perbandingan beban komputasi antarmetode menjadi tidak setara.

== Pelaksanaan Penelitian
Pelaksanaan penelitian secara garis besar mengikuti tujuh tahap pada @fig:alir sebagai berikut.
+ Studi literatur dan penajaman celah. Memverifikasi hasil kajian literatur sistematis terhadap teks lengkap, terutama klaim keunggulan DFL dan cakupan #cite(<Pu_2026>, form: "prose") terhadap BAP-QCAP.
+ Perumusan model BAP-QCAP terintegrasi dua tahap berbasis skenario beserta skema horizon bergulir.
+ Penyiapan data historis, pengukuran galat ETA historis terhadap waktu kedatangan aktual, pembagian kronologis data latih, validasi, dan uji, serta pembangkitan instans sintetis yang dikalibrasi.
+ Pelatihan prediktor kuantil, kalibrasi #emph[conformal], dan pembangkitan skenario.
+ Pembelajaran DFL beserta pelatihan seluruh metode pembanding.
+ Evaluasi #emph[out-of-sample] melalui #emph[replay] historis, uji statistik, dan pelaporan waktu komputasi.
+ Analisis hasil, pengujian hipotesis, penarikan kesimpulan, dan penulisan tesis.

== Sistematika Tesis
Tesis ini disusun dalam lima bab sebagai berikut.
+ Bab I Pendahuluan memuat latar belakang, masalah penelitian (identifikasi masalah, rumusan masalah, tujuan, batasan masalah, asumsi, dan hipotesis), posisi penelitian, pendekatan dan metode, pelaksanaan penelitian, dan sistematika tesis.
+ Bab II Tinjauan Pustaka menguraikan keadaan terkini penelitian tentang DFL untuk keputusan terstruktur, integrasi keluaran probabilistik dengan optimasi, serta pemodelan ketidakpastian waktu pada BAP-QCAP, kemudian menegaskan posisi penelitian.
+ Bab III memaparkan formulasi model optimasi, prediktor probabilistik dan kalibrasi, kerangka DFL, serta rancangan eksperimen.
+ Bab IV menyajikan hasil eksperimen, analisis perbandingan antarmetode, pengujian hipotesis, dan pembahasan beban komputasi.
+ Bab V Kesimpulan memuat kesimpulan atas keempat tujuan penelitian, implikasi praktis, dan saran untuk penelitian lanjutan.