#!/usr/bin/env python3
"""Pemeriksa slop dan salah tulis untuk teks bahasa Indonesia.

Pemakaian:
  python3 check.py draf.md
  python3 check.py --ragam resmi laporan.md
  cat caption.txt | python3 check.py -
  python3 check.py --json --ketat draf.md

Tingkat temuan:
  KERAS   melanggar larangan atau kaidah. Tulis ulang kalimatnya.
  TINJAU  butuh penilaian. Sah bila ada alasannya; ubah bila hanya kebiasaan.

Kode mengikuti Sepuluh Larangan Keras di SKILL.md (L1 sampai L10), ditambah
EJ (ejaan dan kata baku), TB (tata bahasa), KS (konsistensi), dan PG (pola
pengganti). Teks di dalam backtick dan blok kode dilewati, jadi kutipan contoh
bisa dibungkus backtick. Skrip ini hanya mengenali pola yang tampak dari kata
dan tanda baca. Spesifisitas, dasar klaim, dan ketepatan ragam tetap harus dibaca
sendiri: nol temuan tidak berarti teks sudah baik.

Hanya memakai pustaka standar Python 3.8+. Skrip ini hanya membaca berkas yang
disebut (atau stdin) dan mencetak temuan: tanpa akses jaringan, tanpa menulis
berkas, dan tanpa mengeksekusi isi teks yang diperiksa.
"""

import argparse
import json
import re
import statistics
import sys

HARD, REVIEW = "KERAS", "TINJAU"

# (kode, tingkat, nama, pola, saran)
RULES = [
    # ---- L1 pembuka klise
    ("L1", HARD, "pembuka klise zaman",
     r"\b(di|pada) (tengah )?(era|zaman) (yang )?(digital|modern|globalisasi|teknologi|informasi|disrupsi"
     r"|serba \w+|sekarang|kini|saat ini|transformasi digital|kecerdasan buatan|industri 4\.0|society 5\.0)\b"
     r"|\bseiring (dengan )?(perkembangan|kemajuan|pesatnya|berkembangnya|berjalannya) "
     r"(teknologi|zaman|waktu|ilmu pengetahuan|era)\b"
     r"|\bdewasa ini\b|\b(tidak|tak) (dapat|bisa) di[pm]ungkiri\b"
     r"|\bdalam dunia [^.,\n]{1,30} yang (terus|semakin|kian|serba) \w+\b"
     r"|\bdi tengah (hiruk[- ]pikuk|gempuran|derasnya arus|pesatnya)\b",
     "Hapus. Mulai dari fakta, angka, atau situasi yang khas topik ini."),
    ("L1", HARD, "pembuka pertanyaan basa-basi",
     r"\b(pernahkah|pernah ?kah|pernah (nggak|gak|enggak) sih) (anda|kamu|kalian|kita) "
     r"(bertanya-tanya|merasa|membayangkan|berpikir|mengalami)\b"
     r"|\btahukah (anda|kamu|kalian)\b"
     r"|\bsiapa (sih )?yang (tidak|tak|nggak|gak) (kenal|mengenal|tahu)\b"
     r"|\bseperti yang (sudah |telah )?kita (ketahui|tahu)\b",
     "Sebut faktanya langsung, atau ajukan pertanyaan yang memuat detail nyata."),
    # ---- L2 penutup ritual
    ("L2", HARD, "penutup ritual",
     r"\bsemoga (artikel|tulisan|informasi|penjelasan|ulasan|panduan) ini\b|\bsemoga bermanfaat\b"
     r"|\bsebagai (kesimpulan|penutup)\b|\bkesimpulannya\b"
     r"|\bdemikian(lah)? (artikel|pembahasan|ulasan|penjelasan|informasi)\b"
     r"|\bitulah (tadi )?(pembahasan|ulasan|penjelasan|beberapa|sejumlah)\b"
     r"|\bselamat mencoba\b|\btunggu apa lagi\b|\bjangan ragu untuk\b"
     r"|\bmari (kita )?bersama-sama\b"
     r"|\bdengan memahami (hal-hal|hal|penjelasan|uraian) (di atas|ini|tersebut)\b"
     r"|\bsemua (kembali|tergantung) (ke|kepada|pada) (anda|kamu|preferensi|kebutuhan|pilihan)\b"
     r"|\bmasa depan [^.\n]{1,40} (terlihat|tampak) (sangat )?(cerah|menjanjikan)\b",
     "Akhiri di kalimat terakhir yang berisi informasi, atau beri satu langkah konkret."),
    # ---- L3 paralelisme negatif
    ("L3", HARD, "paralelisme negatif",
     r"\b(bukan|tidak|tak|nggak|gak|enggak) (hanya|cuma|sekadar|sekedar|semata|melulu)\b"
     r"[^.!?\n]{0,120}?\b(tetapi|tapi|namun|melainkan)\b"
     r"|\bbukan (lagi )?(sekadar|sekedar)\b|\blebih dari (sekadar|sekedar)\b"
     r"|\bbukan lagi [^.!?\n]{1,60}?,? ?(melainkan|tetapi|tapi)\b"
     r"|\bbukan (soal|tentang)\b[^.!?\n]{0,80}?\b(melainkan|tapi|tetapi|ini) (soal|tentang)\b",
     "Pilih sisi yang benar dan tulis itu saja."),
    # ---- L5 kosakata slop
    ("L5", HARD, "kosakata slop",
     r"\bhiruk[- ]pikuk\b|\bkrusial\b|\bmenyelami\b|\bmenyelam lebih dalam\b|\bmengupas tuntas\b"
     r"|\bmenggali lebih dalam\b|\bmenggarisbawahi\b|\bgarda terdepan\b|\bmercusuar\b|\bpermadani\b"
     r"|\blanskap (digital|bisnis|industri|persaingan|teknologi|pendidikan|politik|media|ekonomi|pemasaran|kompetitif)\b"
     r"|\b(dalam|di) ranah\b|\bholistik\b|\bsinergi\b|\btransformatif\b|\bmenavigasi\b|\bberesonansi\b"
     r"|\bmembuka potensi\b|\bbukti nyata\b|\bgame[- ]changer\b|\bpengubah permainan\b"
     r"|\b(ke )?level (berikutnya|selanjutnya)\b|\btanpa hambatan\b|\b(secara|dengan) mulus\b"
     r"|\byang terus berkembang\b|\bsegudang\b|\bmengungkap (rahasia|misteri)\b"
     r"|\bmemainkan peran(an)?\b|\bmemegang peran(an)? (yang )?(sangat )?(penting|krusial|vital|kunci)\b",
     "Pakai kata biasa (penting, membahas, di, memakai) atau sebut faktanya."),
    ("L5", HARD, "kiasan puitis klise",
     r"\b(merajut|menenun|menyulam) (masa depan|asa|mimpi|kebersamaan|harapan|kisah|cerita|makna|kenangan)\b"
     r"|\bmenjelma (menjadi|sebagai)\b|\bsaksi bisu\b|\btak lekang oleh waktu\b|\bsurga tersembunyi\b"
     r"|\bmemanjakan (mata|lidah)\b|\bdenyut nadi\b|\bsimfoni\b",
     "Ganti kiasan dengan deskripsi konkret."),
    ("L5", HARD, "jembatan pemasaran klise",
     r"\b(kini|telah|sudah) hadir\b|\bhadir (sebagai|untuk menjawab|menjawab|memberikan solusi)\b"
     r"|\bsolusi (terbaik|tepat|jitu|lengkap|terpercaya|tepercaya|praktis|cerdas|all-in-one)\b"
     r"|\b(tak|tidak|nggak|gak) perlu (pusing|khawatir|repot|bingung|ribet) lagi\b"
     r"|\bsiap menemani\b|\brasakan (perbedaannya|sensasinya|pengalaman)\b"
     r"|\bbayangkan (jika|kalau|betapa|bila)\b"
     r"|\bjangan (sampai )?(lewatkan|ketinggalan|terlewat|kelewatan)\b"
     r"|\bpengalaman (yang )?(tak|tidak) terlupakan\b|\bdirancang khusus untuk\b"
     r"|\bpilihan (tepat|cerdas|terbaik)\b|\bwajib (dicoba|diketahui|dikunjungi|punya|dimiliki)\b"
     r"|\bkualitas terbaik\b|\bdengan bangga (mengumumkan|mempersembahkan|menghadirkan|memperkenalkan)\b",
     "Sebut produk dan tindakannya langsung; ganti janji dengan fakta dari brief."),
    # ---- L7 kalimat meta dan kata pengisi
    ("L7", HARD, "kalimat meta",
     r"\b(artikel|tulisan|panduan|pembahasan|makalah) ini akan (membahas|mengulas|menjelaskan|mengupas)\b"
     r"|\b(dalam|di|pada) (artikel|tulisan|pembahasan|kesempatan) (ini|kali ini),? "
     r"(kita|kami|saya|penulis|kamu|anda) akan\b"
     r"|\bmari (kita )?(simak|bahas|telusuri|kupas|lihat lebih)\b|\byuk,? (kita )?(simak|bahas|intip|kupas)\b"
     r"|\bsimak (ulasan|penjelasan|pembahasan|selengkapnya|sampai (habis|akhir|selesai))\b"
     r"|\btanpa berlama-lama\b|\bsebelum (membahas|masuk) lebih (lanjut|jauh|dalam)\b"
     r"|\bseperti yang (telah|sudah) (disebutkan|dijelaskan|dibahas)\b",
     "Hapus; langsung sampaikan isinya."),
    ("L7", HARD, "kata pengisi",
     r"\b(perlu|penting) (untuk )?(diingat|diketahui|dicatat|diperhatikan|digarisbawahi|dipahami) bahwa\b"
     r"|\bpatut dicatat\b|\bdapat dikatakan bahwa\b|\bmerupakan hal yang (sangat )?penting\b"
     r"|\btidak dapat dipisahkan dari\b",
     "Hapus; kalimatnya tetap berdiri."),
    ("L7", REVIEW, "kata pengisi",
     r"\b(tentunya|pastinya|sejatinya|pada dasarnya|pada hakikatnya|secara keseluruhan|dalam hal ini)\b",
     "Biasanya bisa dihapus tanpa mengubah makna."),
    ("L7", REVIEW, "pertanyaan dijawab sendiri",
     r"(^|[.!?]\s+)(hasilnya|kabar baiknya|masalahnya|jawabannya|artinya|faktanya|intinya|solusinya)\?\s"
     r"|\b(mengapa|kenapa) (ini|hal ini|itu) penting\?",
     "Ubah jadi pernyataan."),
    ("L7", REVIEW, "pembuka bertahap",
     r"(^|[.!?]\s+)(faktanya,|jujur saja,|sejujurnya,|begini,|menariknya,|yang menarik(nya)?,?"
     r"|inilah (kuncinya|intinya)|nah, ini dia|pertanyaannya:|kabar (baiknya|gembira(nya)?)( lagi)?[:,!])",
     "Hapus pengantarnya; sampaikan isinya."),
    # ---- L8 kabur
    ("L8", HARD, "atribusi kabur",
     r"\b(para|banyak|sejumlah|beberapa|sebagian) (ahli|pakar|peneliti|pengamat|orang)( \w+)? "
     r"(menilai|berpendapat|percaya|mengatakan|menyebut(kan)?|sepakat|meyakini)\b"
     r"|\b(sejumlah|banyak|beberapa|berbagai) (penelitian|studi|riset|survei|sumber) "
     r"(menunjukkan|membuktikan|menyebutkan|mengungkap(kan)?)\b"
     r"|\bmenurut (para ahli|para pakar|berbagai sumber)\b",
     "Sebut nama dan tahun, atau buang klaimnya."),
    ("L8", REVIEW, "lindung nilai bertumpuk",
     r"\b(mungkin|barangkali|bisa jadi|cenderung|relatif|agaknya)\b[^.!?\n]{0,25}"
     r"\b(mungkin|barangkali|bisa jadi|cenderung|relatif)\b",
     "Satu penanda ketidakpastian cukup."),
    # ---- L9 jejak asisten, menjilat, superlatif
    ("L9", HARD, "jejak asisten",
     r"(^|\n)\s*(tentu|tentu saja|baik|baiklah)[!,]\s+(berikut|ini dia|saya akan)\b"
     r"|\bsemoga membantu\b|\bsebagai (sebuah )?(model bahasa|asisten ai)\b"
     r"|\b(apakah (anda|kamu) (ingin|mau)|mau|perlu) saya "
     r"(buatkan|bantu|tambahkan|sesuaikan|lanjutkan|perpendek|ubah)\b"
     r"|\bsaya (juga )?bisa (membuatkan|menambahkan|menyesuaikan|menyusun)\b"
     r"|\bjika (ada|anda memiliki|kamu punya) pertanyaan (lain|lebih lanjut)\b",
     "Serahkan teksnya saja, tanpa pengantar dan tanpa tawaran lanjutan."),
    ("L9", HARD, "menjilat",
     r"\b(pertanyaan|ide|poin|pemikiran) yang (sangat )?(bagus|menarik|luar biasa|tepat)\b"
     r"|\b(anda|kamu) benar sekali\b",
     "Hapus; langsung jawab."),
    ("L9", REVIEW, "superlatif butuh bukti",
     r"\b(terbaik|termurah|terlengkap|tercepat|terdepan|terlaris|nomor satu"
     r"|no\. ?1|satu-satunya|revolusioner|dijamin)\b",
     "Sah hanya dengan bukti yang disebutkan (EPI butir 1.2.2); tanpa itu, ganti fakta."),
    # ---- L10 format dan jejak alat
    ("L10", HARD, "jejak alat",
     r"oaicite|contentReference|turn\d+(search|view|news)\d+|utm_source=(chatgpt|openai|claude|gemini|copilot)"
     r"|【[^】\n]*】|\[cite: ?\d+\]",
     "Hapus; itu sisa keluaran mesin."),
    ("L10", HARD, "templat belum diisi",
     r"\[(nama|tanggal|alamat|nomor|link|tautan|url|perusahaan|produk|merek|brand|kota|jabatan|judul|harga)"
     r"[^\]\n]{0,30}\](?!\()",
     "Isi dengan data nyata, atau tanyakan ke pengguna."),
    ("L10", HARD, "tanda seru ganda", r"!{2,}", "Satu tanda seru sudah keras."),
    ("L10", HARD, "hashtag generik",
     r"(?<!\w)#(fyp|foryou|foryoupage|viral|trending|xyzbca|fypシ)\b",
     "Pakai hashtag yang spesifik untuk isi unggahan."),
    # ---- EJ / TB
    ("EJ", HARD, "kata depan dirangkai",
     r"\b(dimana|kemana|disini|disitu|disana|diantara|diatas|dibawah|didalam|diluar|disamping"
     r"|kedalam|keatas|kebawah|kesana|kesini)\b",
     "Kata depan di/ke ditulis terpisah: di mana, di sini, ke dalam."),
    ("EJ", HARD, "gabungan kata",
     r"\b(terimakasih|tanggungjawab|kerjasama|orangtua|walikota|sosial media)\b",
     "terima kasih, tanggung jawab, kerja sama, orang tua, wali kota, media sosial."),
    ("TB", HARD, "yang mana / di mana sebagai penghubung",
     r"\byang (di ?)?mana\b",
     "Pakai yang, tempat, saat, sehingga, atau pecah kalimatnya."),
    ("TB", REVIEW, "di mana sebagai penghubung",
     r"\b\w{3,},? di mana (pengguna|kita|kami|anda|kamu|mereka|ia|dia|setiap|semua|para|orang)\b",
     "Kalau bukan pertanyaan tentang tempat: pakai tempat, yang, saat."),
    ("TB", HARD, "kopula ganda", r"\badalah merupakan\b|\bmerupakan adalah\b", "Pilih satu."),
    ("TB", REVIEW, "adalah + untuk", r"\badalah untuk\b", "'tujuannya adalah untuk X' menjadi 'tujuannya X'."),
    ("TB", HARD, "pleonasme",
     r"\bagar supaya\b|\bdemi untuk\b|\bnaik ke atas\b|\bturun ke bawah\b|\bmundur ke belakang\b"
     r"|\bmaju ke depan\b|\bsejak dari\b|\bmulai sejak\b|\bdalam rangka untuk\b|\bdisebabkan karena\b"
     r"|\bseperti misalnya\b|\bpara hadirin\b|\bsangat \w+ sekali\b|\bsaling \w+-me\w+\b",
     "Buang salah satu."),
    ("TB", HARD, "konjungsi ganda",
     r"\b(meskipun|walaupun|meski|walau)\b[^.!?\n]{3,100}?,\s*(tetapi|tapi|namun)\b"
     r"|\bkarena\b[^.!?\n]{3,100}?,\s*maka\b",
     "Satu konjungsi per hubungan."),
    ("TB", REVIEW, "subjek berkata depan",
     r"(^|[.!?]\s+)(bagi|kepada|dalam|dari|menurut|berdasarkan) [^.,!?\n]{3,60} "
     r"(menunjukkan|menyatakan|menyebutkan|membuktikan|mengatakan|memutuskan|dipersilakan)\b",
     "'Dalam laporan ini menunjukkan' menjadi 'Laporan ini menunjukkan'."),
    ("TB", REVIEW, "verba semu",
     r"\b(melakukan|memberikan|mengadakan) pe\w+an\b"
     r"|\bmengalami (peningkatan|penurunan|kenaikan)\b",
     "Verba tunggal lebih kuat: menganalisis, menjelaskan, naik."),
    ("TB", HARD, "kalque",
     r"\b(pada|di) (akhir|penghujung) hari\b|\bmembuat (sebuah )?perbedaan\b"
     r"|\bsemoga (email|surel|pesan) ini menemukan\b",
     "Pakai ungkapan Indonesia yang wajar."),
]

COMPILED_RULES = [(code, level, name, re.compile(pattern, re.IGNORECASE), advice)
                  for code, level, name, pattern, advice in RULES]

# Bentuk nonbaku -> baku. Rujukan akhir: KBBI Daring (kbbi.kemendikdasmen.go.id).
# Harus sama dengan references/standard-words.md.
NONSTANDARD = {
    "silahkan": "silakan", "sekedar": "sekadar", "resiko": "risiko", "praktek": "praktik",
    "analisa": "analisis", "ijin": "izin", "aktifitas": "aktivitas", "ambulan": "ambulans",
    "handal": "andal", "antri": "antre", "apotik": "apotek", "azas": "asas", "asik": "asyik",
    "atlit": "atlet", "otentik": "autentik", "cabe": "cabai", "cinderamata": "cendera mata",
    "detil": "detail", "diagnosa": "diagnosis", "efektifitas": "efektivitas", "ekstrim": "ekstrem",
    "elit": "elite", "hembus": "embus", "esei": "esai", "pebruari": "Februari", "pondasi": "fondasi",
    "frekwensi": "frekuensi", "hapal": "hafal", "hipotesa": "hipotesis", "ijasah": "ijazah",
    "himbau": "imbau", "hisap": "isap", "isteri": "istri", "jadual": "jadwal", "kaedah": "kaidah",
    "karir": "karier", "katagori": "kategori", "kuatir": "khawatir", "kawatir": "khawatir",
    "komplit": "komplet", "komplek": "kompleks", "konkrit": "konkret", "konsekwensi": "konsekuensi",
    "kreatifitas": "kreativitas", "produktifitas": "produktivitas", "kwalitas": "kualitas",
    "kwitansi": "kuitansi", "lembab": "lembap", "mahluk": "makhluk", "materai": "meterai",
    "milyar": "miliar", "nahkoda": "nakhoda", "nafas": "napas", "nasehat": "nasihat",
    "nopember": "November", "nomer": "nomor", "obyek": "objek", "faham": "paham", "perduli": "peduli",
    "fikir": "pikir", "propinsi": "provinsi", "rapih": "rapi", "respon": "respons",
    "rejeki": "rezeki", "seksama": "saksama", "syaraf": "saraf", "sekertaris": "sekretaris",
    "sintesa": "sintesis", "supir": "sopir", "standard": "standar", "subyek": "subjek",
    "survey": "survei", "tehnik": "teknik", "terlanjur": "telanjur", "terlentang": "telentang",
    "tentram": "tenteram", "teoritis": "teoretis", "trampil": "terampil", "hutang": "utang",
    "jaman": "zaman", "terpercaya": "tepercaya", "sholat": "salat", "shalat": "salat",
    "ramadhan": "Ramadan", "adzan": "azan", "mushola": "musala", "musholla": "musala",
}
# Bentuk yang hanya salah sebagai kata utuh (tidak diberi imbuhan otomatis).
WHOLE_WORD_ONLY = {
    "merubah": "mengubah", "dirubah": "diubah",
    "mempengaruhi": "memengaruhi", "mempesona": "memesona", "memerhatikan": "memperhatikan",
    "jum'at": "Jumat", "do'a": "doa",
}
# Hanya akar ini yang dicocokkan bersama imbuhan (beresiko, mempraktekkan, ketrampilan).
# Akar lain dicocokkan sebagai kata utuh agar "penelitian" tidak terbaca sebagai
# pen-elit-i-an.
AFFIXABLE = {
    "resiko", "praktek", "analisa", "ijin", "antri", "himbau", "hisap", "hembus", "nafas", "nasehat",
    "fikir", "faham", "hutang", "respon", "survey", "kuatir", "hapal", "perduli", "rapih", "trampil",
    "aktifitas", "silahkan", "handal",
}
PREFIX = r"(?:me|mem|men|meng|di|be|ber|ter|pe|pem|pen|peng|per|se|ke|memper|diper)?"
SUFFIX = r"(?:kan|i|an|nya|lah|kah|ku|mu){0,2}"


def _alternation(words):
    return "|".join(sorted(map(re.escape, words), key=len, reverse=True))


NONSTANDARD_RE = re.compile(
    r"\b(?:" + PREFIX + r"(" + _alternation(AFFIXABLE) + r")" + SUFFIX
    + r"|(" + _alternation(set(NONSTANDARD) - AFFIXABLE) + r")(?:nya)?)\b", re.IGNORECASE)
WHOLE_RE = re.compile(
    r"(?<![\w'])(" + "|".join(map(re.escape, WHOLE_WORD_ONLY)) + r")(?:nya|kan|lah)?(?![\w'])",
    re.IGNORECASE)

ADJECTIVES = {
    "cepat", "mudah", "murah", "aman", "nyaman", "terpercaya",
    "tepercaya", "terjangkau", "praktis", "efektif", "efisien", "inovatif",
    "kreatif", "inspiratif", "andal", "handal", "modern", "elegan",
    "berkualitas", "profesional", "terbaik", "lengkap", "canggih", "hemat",
    "fleksibel", "akurat", "transparan", "ramah", "responsif", "tangguh",
    "stabil", "simpel", "sederhana", "gampang", "lancar", "berkelanjutan",
    "terintegrasi", "optimal", "unggul", "dinamis", "adaptif", "kolaboratif",
}
TRIPLE_RE = re.compile(r"\b(\w+), (\w+),? (?:dan|serta|&) (\w+)\b", re.IGNORECASE)

STOPWORDS = {
    "dan", "atau", "yang", "di", "ke", "dari",
    "untuk", "dengan", "pada", "dalam", "bagi", "oleh",
    "tentang", "sebagai", "serta", "terhadap", "kepada", "karena",
    "agar", "supaya", "tetapi", "hingga", "sampai", "antara",
    "tanpa", "daripada",
}
TITLE_RE = re.compile(r"^\s*(?:#{1,6}\s+|(?:judul|title|headline|subjudul|h[1-6])\s*:\s*)(.+)$",
                      re.IGNORECASE)

TRANSITIONS = (
    "selain itu", "tidak hanya itu", "tak hanya itu", "terlebih lagi", "lebih lanjut", "lebih jauh",
    "tak kalah penting", "yang tidak kalah", "namun demikian", "oleh karena itu", "oleh sebab itu",
    "dengan demikian", "di sisi lain", "sementara itu", "adapun", "selanjutnya", "dalam hal ini",
    "pada akhirnya", "secara keseluruhan", "di samping itu", "maka dari itu", "dengan kata lain",
    "meski demikian", "meskipun demikian", "kendati demikian",
)
TRANSITION_RE = re.compile(r"^(" + "|".join(TRANSITIONS) + r")\b", re.IGNORECASE)

COLLOQUIAL_RE = re.compile(
    r"\b(nggak|gak|ga|enggak|banget|gimana|kayak|bikin|doang|udah|aja|dong|sih|deh|nih|lho|yuk|kok)\b",
    re.IGNORECASE)
EMOJI_RE = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B50\u2B06]")
HASHTAG_RE = re.compile(r"(?<![\w&])#(?!\d+\b)[A-Za-z0-9_]{2,}")
DASH_RE = re.compile(r"—|(?<=\s)–(?=\s)|(?<=\w) -- (?=\w)")
RANGE_DASH_RE = re.compile(r"(?<=\d)—(?=\d)|(?<=[A-Za-z])—(?=[A-Z])")
SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?…])[\"”')\]]*\s+")
QUOTE_RE = re.compile(r"[\"“][^\"”\n]*[\"”]")
FORMAL_REGISTERS = ("beku", "resmi", "konsultatif")


def clean_lines(text):
    """Yield (line_no, line) with front matter, code blocks, inline code, and URLs removed."""
    lines = text.splitlines()
    start = 0
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                start = i + 1
                break
    in_code = False
    for ni in range(start, len(lines)):
        body = lines[ni]
        if body.lstrip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        body = re.sub(r"`[^`\n]*`", lambda m: " " * len(m.group()), body)
        body = re.sub(r"\]\([^)\n]*\)", lambda m: "]" + " " * (len(m.group()) - 1), body)
        body = re.sub(r"https?://\S+", lambda m: " " * len(m.group()), body)
        yield ni + 1, body


def add_finding(findings, code, level, name, snippet, advice, line=0, col=0):
    findings.append({"kode": code, "tingkat": level, "nama": name, "kutipan": snippet.strip()[:90],
                     "saran": advice, "baris": line, "kolom": col})


def strip_markup(line):
    return re.sub(r"^\s*(>\s*)*([-*•]\s+|\d+[.)]\s+|#{1,6}\s+)?", "", line)


def title_text(lines, idx):
    """Return the title text when lines[idx] is a title, otherwise None.

    A title is a markdown '#' line, a line labelled 'Judul:', or an isolated line
    (blank lines around it) with no closing punctuation whose content words are
    mostly capitalised.
    """
    body = lines[idx][1]
    match = TITLE_RE.match(body)
    if match:
        return match.group(1)
    t = body.strip()
    if not t or len(t) > 110 or t[-1] in ".!?:,;" or t[0] in "#>|-*•" or "#" in t or t[0].isdigit() and t[1:2] in ".)":
        return None
    before = lines[idx - 1][1].strip() if idx > 0 else ""
    after = lines[idx + 1][1].strip() if idx + 1 < len(lines) else ""
    if before or after:
        return None
    words = re.findall(r"[A-Za-zÀ-ÿ'-]+", t)
    if len(words) < 3:
        return None
    content = [w for w in words if w.lower() not in STOPWORDS]
    if not content or sum(w[0].isupper() for w in content) / len(content) < 0.7:
        return None
    return t


def check_text(text, register=None, seo=False):
    """Return (findings, statistics)."""
    findings = []
    lines = list(clean_lines(text))
    formal = register in FORMAL_REGISTERS

    checked_length = False
    for idx, (no, body) in enumerate(lines):
        for code, level, name, rx, advice in COMPILED_RULES:
            for m in rx.finditer(body):
                add_finding(findings, code, level, name, m.group(), advice, no, m.start() + 1)

        for m in NONSTANDARD_RE.finditer(body):
            stem = (m.group(1) or m.group(2)).lower()
            add_finding(findings, "EJ", HARD, "kata tidak baku", m.group(),
                        f"Bentuk baku: {NONSTANDARD[stem]} (cek KBBI bila ragu).", no, m.start() + 1)
        for m in WHOLE_RE.finditer(body):
            add_finding(findings, "EJ", HARD, "kata tidak baku", m.group(),
                        f"Bentuk baku: {WHOLE_WORD_ONLY[m.group(1).lower()]}.", no, m.start() + 1)
        for m in re.finditer(r"(?<![\w@./-])anda\b", body):
            add_finding(findings, "EJ", HARD, "Anda tanpa kapital", m.group(),
                        "Anda selalu berhuruf kapital.", no, m.start() + 1)

        for m in TRIPLE_RE.finditer(body):
            if sum(w.lower() in ADJECTIVES for w in m.groups()) >= 2:
                add_finding(findings, "L4", HARD, "tripel kata sifat", m.group(),
                            "Pilih satu yang paling benar, atau ganti dengan bukti.", no, m.start() + 1)

        for m in DASH_RE.finditer(body):
            is_range = RANGE_DASH_RE.match(body, m.start()) is not None
            if is_range and not formal:
                add_finding(findings, "L10", REVIEW, "tanda pisah untuk rentang",
                            body[max(0, m.start() - 8):m.end() + 8],
                            "Sah menurut EYD V; paket ini menyarankan 'sampai'.", no, m.start() + 1)
            else:
                add_finding(findings, "L10", HARD, "tanda pisah sebagai tanda baca gaya",
                            body[max(0, m.start() - 12):m.end() + 12],
                            "Ganti koma, titik, atau kurung; rentang ditulis 'sampai'.", no, m.start() + 1)

        tail = strip_markup(body)
        if len(tail) > 3 and EMOJI_RE.match(tail):
            add_finding(findings, "L10", REVIEW, "emoji membuka baris", tail[:30],
                        "Emoji sebagai butir daftar atau hiasan judul: buang, kecuali penanda genre.", no, 1)

        title = title_text(lines, idx)
        if title and not title.isupper():
            if seo and not checked_length:
                checked_length = True
                if len(title.strip()) > 60:
                    add_finding(findings, "L10", REVIEW, "judul lebih dari 60 karakter",
                                f"{len(title.strip())} karakter",
                                "Sebagai title tag akan terpotong di hasil pencarian; patokan 50 sampai 60.", no, 1)
            words = re.findall(r"[A-Za-zÀ-ÿ0-9'/%-]+|[:?!]", title)
            for i, w in enumerate(words[1:], 1):
                if w[0].isupper() and w.lower() in STOPWORDS and words[i - 1] not in ":?!":
                    add_finding(findings, "L10", HARD, "kata tugas berhuruf kapital di judul", w,
                                "EYD V: kata tugas (dan, di, untuk, yang, ...) huruf kecil kecuali di awal judul.",
                                no, body.find(w) + 1)

        if formal:
            for m in COLLOQUIAL_RE.finditer(body):
                add_finding(findings, "KS", REVIEW, "kata percakapan di ragam formal", m.group(),
                            "Sesuaikan dengan ragam, kecuali di dalam kutipan.", no, m.start() + 1)

    # ---------- pemeriksaan seluruh teks
    all_text = "\n".join(body for _, body in lines)
    words = re.findall(r"[A-Za-zÀ-ÿ0-9'-]+", all_text)
    word_count = len(words)

    tags = HASHTAG_RE.findall(all_text)
    if len(tags) > 5:
        add_finding(findings, "L10", HARD, "hashtag berlebih", f"{len(tags)} hashtag",
                    "Maksimal 5 (batas Instagram dan TikTok); pilih 3 sampai 5 yang spesifik.")
    emoji_count = len(EMOJI_RE.findall(all_text))
    if emoji_count > 3 and "❌" not in all_text and "✅" not in all_text:
        add_finding(findings, "L10", REVIEW, "emoji banyak", f"{emoji_count} emoji",
                    "Maksimal 2 sampai 3 per caption, hanya bila menambah nada.")
    rule_lines = len(re.findall(r"(?m)^\s*(-{3,}|\*{3,}|_{3,})\s*$", all_text))
    if rule_lines >= 2:
        add_finding(findings, "L10", REVIEW, "garis pemisah antarbagian", f"{rule_lines} garis",
                    "Buang kecuali format medium menuntutnya.")
    label_bullets = len(re.findall(
        r"(?m)^\s*(?:[-*•]|\d+[.)])\s+\*\*[^*\n]+\*\*\s*:|^\s*(?:[-*•]|\d+[.)])\s+\*\*[^*\n]+:\*\*",
        all_text))
    if label_bullets >= 3:
        add_finding(findings, "L10", REVIEW, "butir berlabel tebal berulang", f"{label_bullets} butir",
                    "Pola 'label tebal: penjelasan' beruntun: tulis sebagai prosa atau daftar biasa.")
    heading_count = len(re.findall(r"(?m)^#{1,6}\s", all_text))
    if heading_count >= 2 and word_count < 300:
        add_finding(findings, "L10", REVIEW, "subjudul pada teks pendek",
                    f"{heading_count} judul, {word_count} kata",
                    "Teks di bawah 300 kata umumnya cukup prosa.")
    if re.search(r"[“”]", all_text) and '"' in all_text:
        add_finding(findings, "L10", REVIEW, "tanda petik campur", "kutip lurus dan keriting",
                    "Seragamkan satu gaya.")

    # paragraf dan transisi
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", all_text) if p.strip()]
    first_lines = [strip_markup(p.splitlines()[0]) for p in paragraphs]
    for i in range(1, len(first_lines)):
        a, b = TRANSITION_RE.match(first_lines[i - 1]), TRANSITION_RE.match(first_lines[i])
        if a and b:
            add_finding(findings, "L6", HARD, "dua paragraf beruntun dibuka transisi",
                        f"{a.group()} … / {b.group()} …",
                        "Sambungkan lewat isi; buang salah satu transisi.")
    counts = {}
    for t in TRANSITIONS:
        n = len(re.findall(r"\b" + re.escape(t) + r"\b", all_text, re.IGNORECASE))
        if n:
            counts[t] = n
    for t, n in counts.items():
        if n >= 2 and n > max(1, word_count // 400):
            add_finding(findings, "L6", REVIEW, "transisi berulang",
                        f"'{t}' {n} kali dalam {word_count} kata",
                        "Pakai sekali, atau biarkan urutan isi yang menyambung.")

    # sapaan dan kata ganti
    unquoted = QUOTE_RE.sub(" ", all_text)
    second = {"Anda": len(re.findall(r"\banda\b", unquoted, re.IGNORECASE)),
              "kamu": len(re.findall(r"\bkamu\b", unquoted, re.IGNORECASE)),
              "lo": len(re.findall(r"\b(lo|lu|elo)\b", unquoted))}
    used = {k: v for k, v in second.items() if v}
    if len(used) > 1:
        add_finding(findings, "KS", HARD, "sapaan tercampur",
                    ", ".join(f"{k} ({v})" for k, v in used.items()), "Satu teks satu sapaan.")
    first = {"saya": len(re.findall(r"\bsaya\b", unquoted, re.IGNORECASE)),
             "aku": len(re.findall(r"\baku\b", unquoted, re.IGNORECASE)),
             "gue": len(re.findall(r"\b(gue|gw|gua)\b", unquoted, re.IGNORECASE))}
    used = {k: v for k, v in first.items() if v}
    if len(used) > 1:
        add_finding(findings, "KS", REVIEW, "kata ganti orang pertama tercampur",
                    ", ".join(f"{k} ({v})" for k, v in used.items()), "Seragamkan sesuai ragam.")

    # rujukan kabur
    vague_count = len(re.findall(r"\b(hal ini|hal tersebut|tersebut)\b", all_text, re.IGNORECASE))
    if vague_count >= 3 and vague_count * 100 > word_count:
        add_finding(findings, "TB", REVIEW, "'hal ini/tersebut' berulang",
                    f"{vague_count} kali dalam {word_count} kata",
                    "Sebut bendanya langsung, atau gabungkan kalimatnya.")

    # ritme dan pola pengganti
    prose = [strip_markup(body) for _, body in lines
             if body.strip() and not body.lstrip().startswith(("#", "|"))]
    sentences = [s for p in prose for s in SENTENCE_SPLIT_RE.split(p) if len(re.findall(r"\w+", s)) >= 1]
    lengths = [len(re.findall(r"[A-Za-zÀ-ÿ0-9'-]+", s)) for s in sentences]
    if len(lengths) >= 6:
        mean = statistics.mean(lengths)
        spread = statistics.pstdev(lengths)
        if mean >= 10 and spread / mean < 0.28:
            add_finding(findings, "PG", REVIEW, "panjang kalimat seragam",
                        f"rata-rata {mean:.0f} kata, simpangan {spread:.1f}",
                        "Selingi kalimat pendek; gabung atau pecah beberapa kalimat.")
    streak = 0
    for length in lengths:
        streak = streak + 1 if length <= 3 else 0
        if streak == 3:
            add_finding(findings, "PG", REVIEW, "kalimat sangat pendek beruntun",
                        "3 kalimat ≤3 kata berturut-turut",
                        "Dramatisasi staccato adalah pengganti slop lama; gabungkan.")
            break
    prose_text = "\n".join(prose)
    colon_count = len(re.findall(r"(?<=[a-zà-ÿ]): (?=\S)", prose_text))
    if colon_count >= 3 and colon_count * 60 > word_count:
        add_finding(findings, "PG", REVIEW, "titik dua bertubi",
                    f"{colon_count} kali dalam {word_count} kata",
                    "Titik dua pembuka rincian wajar; titik dua 'pengumuman' yang berulang diganti kalimat biasa.")
    semicolons = prose_text.count(";")
    if semicolons >= 3 and semicolons * 100 > word_count:
        add_finding(findings, "PG", REVIEW, "titik koma bertubi",
                    f"{semicolons} kali dalam {word_count} kata", "Pecah jadi kalimat terpisah.")
    contrast = len(re.findall(r", bukan\b|\balih-alih\b|\bketimbang\b", prose_text, re.IGNORECASE))
    if contrast >= 3 and contrast * 120 > word_count:
        add_finding(findings, "PG", REVIEW, "kontras 'X, bukan Y' berulang",
                    f"{contrast} kali dalam {word_count} kata",
                    "Bentuk terbalik paralelisme negatif; nyatakan X saja bila Y tak pernah diduga pembaca.")

    findings.sort(key=lambda t: (t["baris"] == 0, t["baris"], t["kolom"]))
    stats = {"kata": word_count, "kalimat": len(lengths),
             "keras": sum(t["tingkat"] == HARD for t in findings),
             "tinjau": sum(t["tingkat"] == REVIEW for t in findings)}
    return findings, stats


def print_report(source, findings, stats):
    print(f"== {source}: {stats['kata']} kata, {stats['kalimat']} kalimat | "
          f"KERAS {stats['keras']}, TINJAU {stats['tinjau']}")
    for t in findings:
        where = f"{t['baris']}:{t['kolom']}" if t["baris"] else "teks"
        print(f"  {where:>8}  {t['tingkat']:<6} [{t['kode']}] {t['nama']}: \"{t['kutipan']}\"\n"
              f"            -> {t['saran']}")
    if not findings:
        print("  Tidak ada pola yang dikenali.")
    print("  Catatan: spesifisitas, dasar klaim, dan ketepatan ragam tidak bisa diperiksa skrip; baca ulang.")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Pemeriksa slop dan salah tulis bahasa Indonesia.")
    parser.add_argument("berkas", nargs="+", help="path berkas, atau - untuk stdin")
    parser.add_argument("--ragam", choices=["beku", "resmi", "konsultatif", "santai", "akrab"],
                        help="ragam teks; ragam formal memperketat tanda pisah dan kata percakapan")
    parser.add_argument("--seo", action="store_true",
                        help="periksa juga panjang judul pertama (patokan title tag 60 karakter)")
    parser.add_argument("--json", action="store_true", help="keluaran JSON")
    parser.add_argument("--keras-saja", action="store_true", help="sembunyikan temuan TINJAU")
    parser.add_argument("--ketat", action="store_true", help="kode keluar 1 bila ada temuan KERAS")
    args = parser.parse_args(argv)

    results, has_hard = [], False
    for path in args.berkas:
        if path == "-":
            text = sys.stdin.read()
        else:
            try:
                with open(path, encoding="utf-8") as handle:
                    text = handle.read()
            except OSError as error:
                parser.error(f"tidak bisa membaca {path}: {error.strerror or error}")
        findings, stats = check_text(text, args.ragam, args.seo)
        if args.keras_saja:
            findings = [t for t in findings if t["tingkat"] == HARD]
        has_hard = has_hard or stats["keras"] > 0
        results.append({"berkas": path, "statistik": stats, "temuan": findings})

    if args.json:
        json.dump(results, sys.stdout, ensure_ascii=False, indent=2)
        print()
    else:
        for item in results:
            print_report(item["berkas"], item["temuan"], item["statistik"])
    return 1 if (args.ketat and has_hard) else 0


if __name__ == "__main__":
    sys.exit(main())
