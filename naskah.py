L = lambda baris, bg: [(s, m, bg) for s, m in baris]

PEMBUKA = [
    ("Narator", "Setelah Proklamasi Kemerdekaan Indonesia pada 17 Agustus 1945, rakyat di berbagai daerah menyambutnya dengan sukacita.", "intro_peace.jpg"),
    ("Narator", "Namun, situasi politik dan keamanan belum stabil. Jepang yang telah kalah dalam Perang Dunia II masih berada di Indonesia sambil menunggu kedatangan Sekutu untuk melucuti senjata mereka.", "intro_conflict.jpg"),
    ("Narator", "Dalam perjanjian internasional, Sekutu mendapat tugas untuk mengurus wilayah bekas jajahan Jepang, termasuk Indonesia, dengan mengirim AFNEI yang dipimpin Letnan Jenderal Sir Philip Christison.", "intro_conflict.jpg"),
    ("Narator", "Kedatangan pasukan Sekutu ke Indonesia sebenarnya bertujuan melucuti senjata tentara Jepang dan membebaskan tawanan perang.", "frontline.jpg"),
    ("Narator", "Namun, di balik misi tersebut, terselip ambisi Belanda yang tergabung dalam NICA untuk kembali menjajah Indonesia.", "frontline.jpg"),
    ("Narator", "Hal inilah yang kemudian memicu ketegangan di berbagai daerah, terutama di Surabaya, yang dikenal sebagai kota dengan semangat perlawanan tinggi.", "frontline.jpg"),
]

BAB1 = [
    ("Budi", "Teman-teman, kalian sudah lihat beritanya belum? Sekutu datang ke Indonesia hari ini."),
    ("Budi", "Mereka bilangnya ingin membebaskan tawanan perang, tapi…"),
    ("Budi", "Aku rasa niat mereka tidak hanya itu saja."),
    ("Yanto", "Kamu benar, Budi."),
    ("Yanto", "Lebih baik kita mempersiapkan diri."),
    ("Budi", "Baik, Yanto."),
    ("Narator", "Budi dan Yanto mempersiapkan perlengkapan mereka sebelum menuju barisan depan."),
    ("Narator", "Mereka membawa bambu runcing beserta senjata yang mereka buat sendiri."),
    ("Narator", "Membawa semangat membara dan harapan untuk menjaga kemerdekaan Indonesia."),
    ("Narator", "Sesuai dengan dugaan mereka, Belanda sebenarnya memiliki niat jahat untuk menguasai Indonesia."),
    ("Narator", "Setelah Brigadir Jenderal Mallaby tewas di sekitar Jembatan Merah Surabaya."),
    ("Narator", "Sekutu mengancam untuk melancarkan serangan besar-besaran."),
    ("Budi", "Kami tidak takut!"),
    ("Perwira Belanda", "Kalau begitu kalian rasakan akibatnya!"),
]

CABANG1_AWAL = [
    ("Perwira Belanda", "Berani-beraninya kalian tidak mematuhi kami!"),
    ("Perwira Belanda", "Inilah balasannya!"),
]

CABANG1_AKHIR = [
    ("Budi", "Kami tidak akan mundur!"),
    ("Yanto", "Budi! Ada kawan kita yang terjebak di rumah warga!"),
    ("Yanto", "Apa yang akan kita lakukan sekarang?"),
]

PILIHAN = {
    1: ["Tetap di Garis Depan (+Nyali)", "Membuka Jalur Evakuasi (+Harapan)", "Membuat Taktik Menyerang (+Gema)"],
    2: ["Menembus Jalur Berbahaya Demi Obat (+Nyali)", "Merawat Semua yang Luka Tanpa Membeda-bedakan (+Harapan)", "Menguatkan Semangat Pengungsi (+Gema)"],
    3: ["Menyiarkan Seruan Bertahan Hingga Titik Terakhir (+Nyali)", "Menyerukan Perlindungan Warga & Keselamatan Bersama (+Harapan)", "Menyatukan Seluruh Suara Arek & Rakyat Kota (+Gema)"],
}

CABANG1 = [
    [
        ("Perwira Belanda", "Kamu masih mau bertahan?"),
        ("Perwira Belanda", "Hahaha! Coba saja kalau bisa!"),
        ("Budi", "Akhirnya kita bisa mengalahkan Belanda!"),
        ("Yanto", "Jangan senang dulu, Budi! Masih ada lawan yang harus kita hadapi lagi!"),
        ("Budi", "Kamu benar, Yanto!"),
        ("Budi", "Ayo kita jaga tanah air tercinta ini!"),
        ("Narator", "Budi beserta temannya pun berjuang untuk melawan Belanda. Bertumpah darah pun tak bisa terelakkan. Bersama, mereka bertarung dan saling menjaga satu sama lain."),
    ],
    [
        ("Budi", "Lebih baik kita utamakan teman kita yang masih terjebak, Yanto!"),
        ("Yanto", "Kamu benar!"),
        ("Perwira Belanda", "Apakah kalian pikir bisa lari dariku?!"),
        ("Perwira Belanda", "Jangan berani untuk kabur!"),
        ("Budi", "Teman-teman! Segera pergi lewat sini!"),
        ("Budi", "Saling jaga satu lain!"),
        ("Narator", "Budi dan lainnya pun membuka jalur evakuasi, membantu teman-temannya yang terjebak. Dengan tindakan ini, banyak warga sipil yang terselamatkan."),
    ],
    L([
        ("Budi", "Kawan-kawanku! Dengarkan aku!"),
        ("Budi", "Aku punya rencana bagus. Tapi aku butuh bantuan dari kalian semua!"),
        ("Yanto", "Apa itu Budi?"),
        ("Budi", "Kita buat isyarat kentongan ke kawan kita di daerah sebelah, agar kita bisa menyerang secara serentak!"),
        ("Yanto", "Oke!"),
    ], "Background chapter 2.jpg") + [
        ("Perwira Belanda", "Hahaha! Apa kalian pikir bisa melawan kami?!"),
        ("Budi", "Kawan-kawan! Ini saatnya!"),
        ("Yanto", "Kita menang Budi!"),
        ("Budi", "Belum saatnya Yanto! Belanda masih belum mundur! Ayo kita bantu kawan lainnya!"),
        ("Narator", "Dengan persatuan rakyat Indonesia, Budi dan kawan-kawan berhasil menyerang balik Belanda. Tetapi ini masih belum berakhir. Masih ada tantangan yang menunggu mereka di masa depan."),
    ],
]

BAB2 = L([
    ("Narator", "Ketika pertarungan masih memanas dan pertumpah darah terjadi di mana-mana, ada tenaga medis yang ikut berjuang membantu rakyat Indonesia."),
    ("Putri", "Sari! Pasokan obat sudah menipis! Tapi masih banyak pejuang yang terluka."),
    ("Putri", "Selain itu, rakyat yang terluka mulai kehilangan semangatnya."),
    ("Putri", "Apa yang akan kita lakukan sekarang?"),
    ("Sari", "Tenanglah Putri! Aku pikirkan dulu langkah kita selanjutnya."),
], "Background chapter 2.jpg")

CABANG2 = [
    L([
        ("Sari", "Aku akan mencari obat Putri."),
        ("Putri", "Apa maksudmu? Di luar sana sangatlah berbahaya!"),
        ("Sari", "Tidak apa-apa! Aku pasti akan membawakan kalian semua obat."),
        ("Narator", "Perjalanan Sari dalam mencari obat sangatlah berbahaya. Banyak sekali rintangan yang menghalanginya."),
        ("Perwira Belanda", "Hey kamu! Mau ke mana?"),
        ("Sari", "Jangan halangi aku!"),
        ("Narator", "Sari berhasil membawa obat dan kembali dengan selamat. Kini mereka tidak khawatir kekurangan obat dan menolong banyak pejuang Indonesia."),
        ("Putri", "Terima kasih Sari! Berkatmu, banyak nyawa yang terselamatkan."),
        ("Sari", "Sama-sama, Putri. Aku senang hati bisa membantu Indonesia untuk ikut berjuang."),
    ], "Background chapter 2.jpg"),
    L([
        ("Sari", "Kita rawat semua orang yang terluka, Putri."),
        ("Putri", "Baiklah Sari."),
        ("Putri", "Sari! Ada orang yang terluka di luar sana! Bagaimana ini?"),
        ("Sari", "Aku akan selamatkan mereka, Putri."),
        ("Narator", "Sari segera pergi ke tempat korban terluka. Walaupun begitu, banyak sekali rintangan yang menghadangnya."),
        ("Perwira Belanda", "Hey kamu! Mau ke mana?"),
        ("Sari", "Jangan halangi aku!"),
        ("Narator", "Sari pun membawa korban yang terluka ke tempat aman. Dengan begitu, Sari bisa menyelamatkan banyak nyawa rakyat Indonesia."),
        ("Korban terluka", "Terima kasih telah menyelamatkan nyawa saya."),
        ("Sari", "Sama-sama."),
    ], "Background chapter 2.jpg"),
    L([
        ("Sari", "Kita harus mengembalikan semangat rakyat Indonesia, Putri!"),
        ("Sari", "Ayo kita beri dukungan kepada mereka yang berjuang dan yang terluka!"),
        ("Pikiran Jahat", "Kamu pikir bisa menguatkan semangat rakyat Indonesia?"),
        ("Pikiran Jahat", "Jangan mimpi!"),
        ("Narator", "Sari berhasil meningkatkan semangat rakyat Indonesia. Walaupun bukan pejuang di barisan depan, semangatnya untuk melindungi tanah air tetap membara. Banyak korban tergugah oleh dukungannya."),
    ], "Background chapter 2.jpg"),
]

BAB3 = [
    ("Narator", "Sore menjelang senja di Surabaya. Langit memerah oleh cahaya matahari terbenam dan asap tipis di kejauhan, sementara tekanan di sekitar pusat kota semakin rapat.", "chapter3_scene1.jpg"),
    ("Narator", "Banyak pejuang kelelahan dan korban berjatuhan. Rakyat dilanda kesedihan dan mulai kebingungan dengan nasib tanah air.", "chapter3_scene4.jpg"),
] + L([
    ("Narator", "Di sisi lain, Ratna masih memegang catatan kabar perjuangan serta mikrofon yang menghubungkan barisan pemuda dan pos relawan."),
    ("Hendra", "Ratna, jalur luar mulai terganggu dan sebagian kawan di sektor timur dengar kabar simpang siur. Kalau suara kita putus sekarang, banyak yang bisa kehilangan arah."),
    ("Ratna", "Suara kita nggak boleh mati, Hendra. Selama masih ada yang mau mendengar, kebenaran dan semangat kota ini harus terus disiarkan."),
    ("Ratna", "Satu kalimat yang tepat bisa membuat yang ragu berdiri tegak lagi dan bikin semua barisan sadar mereka nggak jalan sendirian."),
    ("Hendra", "Lalu apa yang harus kita lakukan sekarang, Ratna?"),
], "chapter3_scene2.jpg")

CABANG3 = [
    L([
        ("Ratna", "Buka jalur siarannya! Kita harus tetap menyiarkan seruan agar para pejuang di garis depan tidak goyah!"),
        ("Hendra", "Baik Ratna! Tapi kamu harus hati-hati. Banyak sekali musuh yang akan mencoba memutus siaran kita!"),
        ("Ratna", "Aku tidak takut!"),
        ("Perwira Belanda", "Jangan biarkan siaran ini terdengar oleh rakyat Indonesia!"),
        ("Narator", "Walaupun pasukan Belanda mencoba memutus siaran, Ratna dan teman-temannya tidak pantang menyerah dan tetap menyiarkannya ke seluruh rakyat Indonesia. Para pejuang yang sebelumnya pesimis kembali mendapatkan semangat."),
    ], "chapter3_scene4.jpg"),
    L([
        ("Ratna", "Masih banyak orang yang terluka, Hendra! Kita harus sisipkan info titik aman dan jalur medis di sela siaran!"),
        ("Ratna", "Warga dan yang terluka harus tahu ke mana harus berlindung."),
        ("Hendra", "Kamu benar, Ratna. Kita harus utamakan para korban dulu."),
    ], "chapter3_scene2.jpg") + [
        ("Perwira Belanda", "Jangan biarkan siaran ini terdengar oleh rakyat Indonesia!", "chapter3_scene4.jpg"),
        ("Narator", "Para pejuang yang terluka pun bisa dievakuasi berkat siaran Ratna dan teman-temannya. Rakyat tidak kehilangan semangat, dan Ratna terus menyuarakan kobaran semangat kepada mereka yang masih berjuang.", "chapter3_scene3.jpg"),
    ],
    L([
        ("Ratna", "Kita harus menyatukan seluruh rakyat Indonesia, Hendra! Kalau mereka terpecah belah, Indonesia bisa kalah!"),
        ("Hendra", "Tapi itu tidak akan mudah. Belanda terus mencoba membelah kita!"),
        ("Ratna", "Kita tidak boleh menyerah, Hendra! Kita panggil semua suara pemuda di kali, relawan di pos medis, sampai warga di gang-gang! Hari ini kita satu nama: Wira Nusa!"),
        ("Hendra", "Kamu keren Ratna! Bukan cuma satu sudut kota yang bersuara, tapi seluruh nadi perjuangan!"),
    ], "chapter3_scene2.jpg") + [
        ("Perwira Belanda", "Jangan biarkan siaran ini terdengar oleh rakyat Indonesia!", "chapter3_scene4.jpg"),
    ] + L([
        ("Narator", "Suara Ratna bergemuruh ke penghujung Nusantara, membangkitkan semangat rakyat yang berjuang dan membuat semua orang bersatu untuk mempertahankan kemerdekaan."),
        ("Ratna", "Kita berhasil, Hendra! Semua orang mulai bersatu!"),
        ("Hendra", "Dengan begini Indonesia bisa bangkit lagi!"),
    ], "chapter3_scene3.jpg"),
]

BONUS_PEMBUKA = [
    ("Narator", "Tanggal 19 September 1945. Ketika matahari mulai menyingsing dan pagi berubah menjadi siang, rakyat Indonesia dikejutkan oleh pengibaran bendera Belanda di atap Hotel Yamato.", "bonus_hotel_yamato_awal.jpg"),
    ("Narator", "Rakyat Indonesia mencoba berunding dengan Ploegman, pemimpin IEV. Akan tetapi, perundingan itu gagal dan ketegangan semakin memuncak.", "bonus_hotel_yamato_awal.jpg"),
    ("Hariyono", "Kusno! Ayo cepat! Kita harus segera menuju atap Hotel Yamato!"),
    ("Kusno Wibowo", "Oke, Yono! Tapi banyak sekali penjaga Belanda di dalam hotel ini!"),
    ("Hariyono", "Jangan takut, Kusno! Kita cari jalan menuju tangga atap. Tetap waspada!"),
    ("Hariyono", "MERDEKA!"),
    ("Kusno Wibowo", "MERDEKA!"),
    ("Narator", "Hariyono dan Kusno memasuki lorong-lorong Hotel Yamato. Lima penjaga Belanda berpatroli di antara ruangan dan persimpangan.", "bonus_koridor.jpg"),
]

BONUS_ATAP = L([
    ("Narator", "Setelah melewati lorong-lorong hotel, Hariyono dan Kusno akhirnya tiba di dekat tangga menuju atap."),
    ("Kusno Wibowo", "Yono! Tangga ke atap ada di depan kita!"),
    ("Hariyono", "Ayo! Kita hentikan pengibaran bendera itu!"),
], "bonus_koridor.jpg") + [("Narator", "Di hadapan mereka, Ploegman menghadang langkah kedua pemuda tersebut.", "bonus_atap.jpg")]

BONUS_PLOEGMAN = L([
    ("Ploegman", "Kami tidak akan pernah mengakui kedaulatan Indonesia!"),
    ("Hariyono", "Kami tidak akan membiarkan hal itu! Kemerdekaan Indonesia bukan untuk ditawar!"),
    ("Ploegman", "Kalau begitu, hadapi aku!"),
], "bonus_atap.jpg")

BONUS_SELESAI = L([
    ("Narator", "Pertarungan berakhir. Warna biru bendera Belanda telah dirobek hingga berkibar Merah Putih di atap Hotel Yamato!"),
    ("Kusno Wibowo", "Yono, bendera itu sudah kita robek birunya!"),
    ("Hariyono", "Benar, Kusno. Kita tidak boleh membiarkan merah putih terus diinjak-injak."),
    ("Narator", "Dengan tekad yang kuat, peristiwa Hotel Yamato akan terus dikenang sebagai simbol keberanian dan harga diri bangsa."),
], "bonus_ending.jpg")

ENDING = {
    "Gema": L([
        ("Narator", "GEMA MERDEKA WIRA NUSA"),
        ("Narator", "Pertempuran 10 November tidak hanya dikenang karena dentuman senjata, melainkan karena persatuan luar biasa antara pejuang di garis depan, relawan yang merawat, dan suara yang menyatukan semua orang."),
        ("Narator", "Kota berdiri tegak dengan martabat dan semangat bersama."),
    ], "ending_gema.jpg"),
    "Harapan": L([
        ("Narator", "FAJAR HARAPAN DI KOTA PAHLAWAN"),
        ("Narator", "Di tengah reruntuhan dan asap pertempuran, nyawa-nyawa berhasil diselamatkan, luka terobati, dan keluarga saling menguatkan."),
        ("Narator", "Ketika senja berganti fajar, harapan tumbuh paling kuat, menjadi fondasi kehidupan baru yang damai dan saling menjaga."),
    ], "ending_harapan.jpg"),
    "Nyali": L([
        ("Narator", "BARA SATRIA SEPULUH NOVEMBER"),
        ("Narator", "Dengan keberanian yang tak gentar, garis pertahanan dipertahankan hingga akhir."),
        ("Narator", "Kisah keteguhan hati di medan berat menjadi legenda abadi tentang pantang menyerah mempertahankan tanah air dan kehormatan."),
    ], "ending_nyali.jpg"),
}