"""Skrip naratif (100% asal) + pilihan syot.

Dalam TEXT:  '|' = pecahan kapsyen,  *perkataan* = highlight.
Tanda ini dibuang sebelum dipaparkan; semua perkataan lain kekal seperti skrip.

shots: (sumber, saat mula, pemberat tempoh, gerakan, transisi)
  gerakan : in | out | left | right | up
  transisi: fade | zoom | wipe
"""

SEGMENTS = [
    # ---------- PEMBUKAAN ----------
    dict(id="hook", mode="hook", pre=1.2, gap=0.9,
         text="Setiap *impian* bermula dengan sebuah *harapan*.",
         shots=[("0602", 146, 1, "in", "fade")]),
    dict(id="title", mode="title", hold=4.0, gap=0, text="",
         shots=[("0605", 3, 1, "out", "zoom")]),
    dict(id="perjalanan", text="Setiap *perjalanan* mempunyai | *kisahnya* yang tersendiri.",
         shots=[("0611", 3.2, 1, "in", "fade")]),
    dict(id="generasi", text="Dan setiap *generasi* memerlukan ruang | untuk membina *masa depan*.",
         shots=[("0625", 2.4, 1, "in", "fade")]),
    dict(id="kini", text="Kini, sebuah *lembaran baharu* pendidikan | bermula di daerah *Miri, Sarawak*.",
         shots=[("0601", 231, 1, "up", "wipe")]),
    dict(id="inilah", mode="reveal", hold=3.4, gap=0,
         text="Inilah... SEKOLAH MENENGAH KEBANGSAAN TUDAN!",
         shots=[("0647", 5.4, 0.27, "in", "fade"), ("0606", 6, 0.73, "in", "zoom")]),

    # ---------- HARAPAN & PERJALANAN ----------
    dict(id="kehadiran", gap=0.8,
         text="Kehadiran *SMK Tudan* membawa *harapan baharu* | kepada masyarakat setempat, | "
              "khususnya dalam menyediakan *peluang pendidikan* | kepada anak-anak di kawasan ini.",
         shots=[("0602", 30, 1, "right", "fade"), ("0646", 1.6, 1, "in", "fade"), ("0621", 0.6, 1, "left", "fade")]),
    dict(id="sebalik", mode="timeline",
         text="Di sebalik terbinanya sekolah ini, | tersimpan sebuah *perjalanan panjang* | "
              "yang melibatkan *perancangan*, *usaha* | dan *komitmen* pelbagai pihak.",
         shots=[("0601", 4, 1, "in", "wipe")]),
    dict(id="penantian", mode="timeline", gap=1.0,
         text="Sebuah *penantian* yang akhirnya | menemukan titik *penyelesaian*.",
         shots=[("0601", 22, 1, "in", "fade")]),

    # ---------- PENYERAHAN PROJEK ----------
    dict(id="serah1", mode="flow",
         text="Perjalanan ini menyaksikan satu *detik penting* | apabila projek pembinaan SMK Tudan | "
              "diserahkan oleh pihak *kontraktor* | kepada *Kementerian Pendidikan Malaysia*.",
         shots=[("0602", 60, 1, "in", "wipe")]),
    dict(id="serah2", mode="flow",
         text="Seterusnya, penyerahan diteruskan | daripada *Kementerian Pendidikan Malaysia* | "
              "kepada *Jabatan Pendidikan Negeri Sarawak*.",
         shots=[("0602", 76, 1, "in", "fade")]),
    dict(id="serah3", mode="flow", gap=0.8,
         text="*Amanah* ini kemudiannya diserahkan | kepada *Pejabat Pendidikan Daerah Miri* | "
              "bagi memastikan persediaan dan pengoperasian | sekolah dapat dilaksanakan.",
         shots=[("0602", 104, 1, "in", "fade")]),
    dict(id="tiga", mode="kinetic", gap=1.0,
         text="*Tiga* peringkat penyerahan. | *Satu* amanah besar. | *Satu* harapan untuk masa depan pendidikan.",
         shots=[("0602", 128, 1, "in", "fade")]),

    # ---------- LAWATAN PEMIMPIN ----------
    dict(id="usaha",
         text="Usaha memastikan SMK Tudan *berfungsi dengan baik* | turut mendapat perhatian daripada | "
              "barisan *pemimpin tempatan* | dan *kepimpinan kerajaan*.",
         shots=[("0612", 1.4, 0.7, "in", "wipe"), ("0607", 0.6, 1, "in", "fade"), ("0609", 2.6, 1, "right", "fade")]),
    dict(id="antara", mode="names", gap=0.9,
         text="Antara yang telah hadir *meninjau sendiri* | perkembangan serta keperluan sekolah ialah | "
              "Yang Berhormat *Chiew*, | Yang Berhormat *Lee*, | Yang Berhormat *Timbalan Menteri Pendidikan* | "
              "serta Datu *Mashitah*.",
         shots=[("0634", 0.1, 0.3, "in", "fade"), ("0601", 10, 0.7, "in", "fade")]),
    dict(id="kunjungan",
         text="Kunjungan ini mencerminkan *perhatian* | terhadap *pembangunan*, kemudahan | "
              "dan *kelancaran pengoperasian* sekolah.",
         shots=[("0656", 3.9, 1.1, "in", "wipe"), ("0623", 0.4, 1, "in", "fade")]),
    dict(id="komitmen", gap=1.0,
         text="Komitmen dan *kerjasama* pelbagai pihak amat penting | dalam memastikan sekolah ini | "
              "dapat memberikan *perkhidmatan pendidikan* | yang sewajarnya kepada masyarakat.",
         shots=[("0614", 0.3, 0.9, "in", "fade"), ("0610", 1.5, 0.9, "left", "fade"), ("0653.JPG", 0, 1.2, "in", "fade")]),

    # ---------- KEMUDAHAN ----------
    dict(id="hadir",
         text="SMK Tudan hadir dengan *persekitaran* dan *kemudahan* | yang menjadi asas kepada pelaksanaan | "
              "proses *pengajaran dan pembelajaran*.",
         shots=[("0636", 1.6, 1.1, "right", "zoom"), ("0640", 2.6, 1, "in", "fade")]),
    dict(id="ruang", mode="facility",
         text="Daripada *ruang pembelajaran*, | kemudahan *sokongan* | sehinggalah *persekitaran sekolah*, | "
              "setiap ruang memainkan peranan | dalam membentuk *pengalaman pendidikan* yang bermakna.",
         shots=[("0619", 3.0, 0.75, "in", "zoom"), ("0645", 1.0, 0.65, "in", "zoom"), ("0665", 3.0, 0.75, "right", "zoom"),
                ("0659", 4.0, 0.7, "left", "fade"), ("0629", 1.8, 1.1, "in", "fade")]),
    dict(id="ilmu", gap=1.1,
         text="Di sinilah *ilmu* diteroka, | *kemahiran* dibina | dan *potensi* murid dikembangkan.",
         shots=[("0620", 1.2, 1, "in", "fade"), ("0633", 4.6, 0.9, "in", "fade"), ("0644", 4.6, 1, "in", "fade")]),

    # ---------- MASA DEPAN MURID ----------
    dict(id="bukan", gap=0.7,
         text="Sesungguhnya, sebuah sekolah | *bukan sekadar bangunan*.",
         shots=[("0602", 154, 1, "out", "wipe")]),
    dict(id="tempat", mode="dream", gap=0.7,
         text="Sekolah ialah tempat anak-anak membina *impian*, | membentuk *sahsiah* | "
              "dan mempersiapkan diri menghadapi | *cabaran* masa hadapan.",
         shots=[("0601", 13, 1, "in", "fade")]),
    dict(id="bimbingan", gap=1.0,
         text="Dengan bimbingan *guru*, | sokongan *ibu bapa* | dan kerjasama *masyarakat*, | "
              "SMK Tudan berhasrat menjadi sebahagian | daripada *perjalanan kejayaan* setiap murid.",
         shots=[("0658", 0.3, 0.7, "in", "fade"), ("0655.JPG", 0, 1.0, "in", "fade"), ("0622", 5.0, 0.85, "right", "fade"),
                ("0646", 3.0, 1, "in", "fade")]),

    # ---------- JEMPUTAN ----------
    dict(id="kepada", text="Kepada *ibu bapa* dan *penjaga* | di sekitar daerah Miri...", gap=0.8,
         shots=[("0648", 2.4, 1, "in", "wipe"), ("0647", 6.2, 0.6, "in", "fade")]),
    dict(id="alu",
         text="Kami *mengalu-alukan* kehadiran anak-anak anda | untuk menjadi sebahagian daripada | "
              "*keluarga besar* SMK Tudan.",
         shots=[("0639", 0.1, 0.9, "in", "fade"), ("0664", 1.6, 0.9, "in", "fade"), ("0652.JPG", 0, 0.95, "out", "fade")]),
    dict(id="jadikan",
         text="Jadikan SMK Tudan *pilihan* | untuk meneruskan perjalanan pendidikan mereka.",
         shots=[("0624", 7.4, 0.9, "left", "fade"), ("0649", 2.4, 0.7, "in", "fade")]),
    dict(id="mari", gap=1.0,
         text="Mari bersama-sama membuka *lembaran baharu* | dan membina masa depan yang lebih *gemilang*.",
         shots=[("0601", 237, 1, "up", "fade")]),

    # ---------- PENUTUP ----------
    dict(id="tutup", mode="closing", gap=0.4, hold=4.2,
         text="SMK Tudan. | Penantian berakhir, masa depan bermula. | Bersama membina potensi. | "
              "Bersama mencipta kecemerlangan! | SMK TUDAN – MIRI, SARAWAK.",
         shots=[("0605", 14, 1, "in", "wipe"), ("0606", 12, 1.15, "in", "fade")]),
]
