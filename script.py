"""Skrip naratif (100% asal) + pilihan syot.

Dalam TEXT:  '|' = pecahan kapsyen,  *perkataan* = highlight.
Tanda ini dibuang sebelum dipaparkan; semua perkataan lain kekal seperti skrip.

shots: (sumber, saat mula, pemberat tempoh, gerakan, transisi)
  gerakan : in | out | left | right | up
  transisi: fade | zoom | wipe | push
  FOTOn   : gambar daripada pengguna (assets/foto/n.jpg)
"""

SEGMENTS = [
    # ---------- PEMBUKAAN ----------
    dict(id="hook", mode="hook", pre=1.2, gap=0.9,
         text="Setiap *impian* bermula dengan sebuah *harapan*.",
         shots=[("0602", 146, 1, "in", "fade")]),
    dict(id="title", mode="title", hold=4.0, gap=0, text="",
         shots=[("0601", 86, 1, "out", "zoom")]),
    dict(id="perjalanan", text="Setiap *perjalanan* mempunyai | *kisahnya* yang tersendiri.",
         shots=[("0611", 3.2, 1, "in", "fade")]),
    dict(id="generasi", text="Dan setiap *generasi* memerlukan ruang | untuk membina *masa depan*.",
         shots=[("0625", 2.4, 1, "in", "fade")]),
    dict(id="kini", text="Kini, sebuah *lembaran baharu* pendidikan | bermula di daerah *Miri, Sarawak*.",
         shots=[("0601", 231, 1, "up", "wipe")]),
    dict(id="inilah", mode="reveal", hold=3.4, gap=0,
         text="Inilah... SEKOLAH MENENGAH KEBANGSAAN TUDAN!",
         shots=[("0602", 3, 0.27, "in", "fade"), ("0606", 21, 0.73, "in", "zoom")]),

    # ---------- HARAPAN & PERJALANAN ----------
    dict(id="kehadiran", gap=0.8,
         text="Kehadiran *SMK Tudan* membawa *harapan baharu* | kepada masyarakat setempat, | "
              "khususnya dalam menyediakan *peluang pendidikan* | kepada anak-anak di kawasan ini.",
         shots=[("0646", 1.6, 1, "in", "push"), ("0636", 1.6, 1, "right", "push"), ("0622", 5.0, 0.7, "left", "zoom")]),
    dict(id="sebalik", mode="timeline",
         text="Di sebalik terbinanya sekolah ini, | tersimpan sebuah *perjalanan panjang* | "
              "yang melibatkan *perancangan*, *usaha* | dan *komitmen* pelbagai pihak.",
         shots=[("0601", 52, 1, "in", "wipe"), ("0601", 62.5, 1, "out", "push")]),
    dict(id="penantian", mode="timeline", gap=1.0,
         text="Sebuah *penantian* yang akhirnya | menemukan titik *penyelesaian*.",
         shots=[("0601", 97, 1, "in", "zoom")]),

    # ---------- PENYERAHAN PROJEK ----------
    dict(id="serah1", mode="flow",
         text="Perjalanan ini menyaksikan satu *detik penting* | apabila projek pembinaan SMK Tudan | "
              "diserahkan oleh pihak *kontraktor* | kepada *Kementerian Pendidikan Malaysia*.",
         shots=[("0621", 0.6, 0.75, "in", "wipe"), ("0601", 4, 1, "right", "push"), ("0616", 1.6, .8, "in", "zoom")]),
    dict(id="serah2", mode="flow",
         text="Seterusnya, penyerahan diteruskan | daripada *Kementerian Pendidikan Malaysia* | "
              "kepada *Jabatan Pendidikan Negeri Sarawak*.",
         shots=[("0657", 0.2, 0.9, "left", "push"), ("0601", 112, 1, "in", "zoom")]),
    dict(id="serah3", mode="flow", gap=0.8,
         text="*Amanah* ini kemudiannya diserahkan | kepada *Pejabat Pendidikan Daerah Miri* | "
              "bagi memastikan persediaan dan pengoperasian | sekolah dapat dilaksanakan.",
         shots=[("0662", 0.4, 1, "right", "push"), ("0627", 3.2, 1, "in", "zoom"), ("0601", 70, 1.1, "up", "push")]),
    dict(id="tiga", mode="kinetic", gap=1.0,
         text="*Tiga* peringkat penyerahan. | *Satu* amanah besar. | *Satu* harapan untuk masa depan pendidikan.",
         shots=[("0601", 128, 1, "in", "push"), ("0601", 198, 1, "right", "push"), ("0601", 213, 1.3, "in", "zoom")]),

    # ---------- LAWATAN PEMIMPIN ----------
    dict(id="usaha",
         text="Usaha memastikan SMK Tudan *berfungsi dengan baik* | turut mendapat perhatian daripada | "
              "barisan *pemimpin tempatan* | dan *kepimpinan kerajaan*.",
         shots=[("0612", 1.4, 0.7, "in", "wipe"), ("0607", 0.6, 1, "in", "push"), ("FOTO4", 0, 1.3, "in", "zoom")]),
    dict(id="antara", mode="names", gap=1.2,
         text="Antara yang telah hadir *meninjau sendiri* | perkembangan serta keperluan sekolah ialah | "
              "Yang Berhormat *Chiew Choon Man*, | Yang Berhormat *Dato Sri Lee Kim Shin*, | "
              "serta Yang Berhormat *Datuk Mohamad bin Alamin*, | yang pernah berkhidmat sebagai | *Timbalan Menteri Pendidikan II Malaysia*. | "
              "Turut memberikan *perhatian* terhadap | pembangunan dan keperluan sekolah ialah | "
              "*Datuk Masyati binti Abang Ibrahim* | dari Kementerian Pendidikan Malaysia.",
         shots=[("0634", 0.1, 0.17, "in", "push"), ("FOTO1", 0, 0.83, "in", "zoom")]),
    dict(id="kunjungan",
         text="Kunjungan ini mencerminkan *perhatian* | terhadap *pembangunan*, kemudahan | "
              "dan *kelancaran pengoperasian* sekolah.",
         shots=[("0656", 3.9, 1.1, "in", "wipe"), ("0623", 0.4, 1, "in", "push")]),
    dict(id="komitmen", gap=1.0,
         text="Komitmen dan *kerjasama* pelbagai pihak amat penting | dalam memastikan sekolah ini | "
              "dapat memberikan *perkhidmatan pendidikan* | yang sewajarnya kepada masyarakat.",
         shots=[("0614", 0.3, 0.8, "in", "zoom"), ("0609", 2.0, 1, "right", "push"), ("0610", 1.5, 1, "left", "push"), ("0608", 0.6, 1, "in", "zoom")]),

    # ---------- KEMUDAHAN ----------
    dict(id="hadir",
         text="SMK Tudan hadir dengan *persekitaran* dan *kemudahan* | yang menjadi asas kepada pelaksanaan | "
              "proses *pengajaran dan pembelajaran*.",
         shots=[("0640", 1.0, 1, "in", "zoom"), ("0665", 1.4, 1, "right", "push")]),
    dict(id="ruang", mode="facility",
         text="Daripada *ruang pembelajaran*, | kemudahan *sokongan* | sehinggalah *persekitaran sekolah*, | "
              "setiap ruang memainkan peranan | dalam membentuk *pengalaman pendidikan* yang bermakna.",
         shots=[("0619", 3.0, 0.75, "in", "zoom"), ("0645", 1.0, 0.65, "in", "push"), ("0629", 1.8, 0.8, "right", "zoom"), ("0659", 4.0, 0.65, "left", "push"), ("0635", 1.6, 0.9, "in", "push")]),
    dict(id="ilmu", gap=1.1,
         text="Di sinilah *ilmu* diteroka, | *kemahiran* dibina | dan *potensi* murid dikembangkan.",
         shots=[("0620", 1.2, 1, "in", "zoom"), ("0632", 0.5, 0.9, "right", "push"), ("0644", 4.6, 1, "in", "zoom")]),

    # ---------- MASA DEPAN MURID ----------
    dict(id="bukan", gap=0.7,
         text="Sesungguhnya, sebuah sekolah | *bukan sekadar bangunan*.",
         shots=[("0624", 5.0, 1, "out", "wipe")]),
    dict(id="tempat", mode="dream", gap=0.7,
         text="Sekolah ialah tempat anak-anak membina *impian*, | membentuk *sahsiah* | "
              "dan mempersiapkan diri menghadapi | *cabaran* masa hadapan.",
         shots=[("0633", 3.6, 1, "in", "zoom"), ("0628", 0.8, 1, "right", "push"), ("0601", 219, 1.1, "up", "zoom")]),
    dict(id="bimbingan", gap=1.0,
         text="Dengan bimbingan *guru*, | sokongan *ibu bapa* | dan kerjasama *masyarakat*, | "
              "SMK Tudan berhasrat menjadi sebahagian | daripada *perjalanan kejayaan* setiap murid.",
         shots=[("0658", 0.3, 0.7, "in", "push"), ("0615", 0.1, 0.8, "left", "push"), ("0660", 0.4, 1.4, "right", "zoom")]),

    # ---------- JEMPUTAN ----------
    dict(id="kepada", text="Kepada *ibu bapa* dan *penjaga* | di sekitar daerah Miri...", gap=0.8,
         shots=[("0648", 2.4, 1, "in", "wipe"), ("0647", 6.2, 0.6, "in", "push")]),
    dict(id="alu",
         text="Kami *mengalu-alukan* kehadiran anak-anak anda | untuk menjadi sebahagian daripada | "
              "*keluarga besar* SMK Tudan.",
         shots=[("0639", 0.1, 0.9, "in", "zoom"), ("0664", 1.6, 0.9, "in", "push"), ("0654.JPG", 0, 1.1, "out", "zoom")]),
    dict(id="jadikan",
         text="Jadikan SMK Tudan *pilihan* | untuk meneruskan perjalanan pendidikan mereka.",
         shots=[("0649", 1.2, 0.9, "left", "push"), ("0601", 44, 0.8, "in", "zoom")]),
    dict(id="mari", gap=1.0,
         text="Mari bersama-sama membuka *lembaran baharu* | dan membina masa depan yang lebih *gemilang*.",
         shots=[("0601", 237, 1, "up", "fade")]),

    # ---------- PENUTUP ----------
    dict(id="tutup", mode="closing", gap=0.4, hold=4.2,
         text="SMK TUDAN. | Penantian berakhir, masa depan bermula. | Bersama membina potensi. | "
              "Bersama mencipta kecemerlangan! | SMK TUDAN – MIRI, SARAWAK.",
         shots=[("0605", 14, 1, "in", "wipe"), ("0606", 12, 1.15, "in", "fade")]),
]

# Kad video kecil di dalam panel garis masa: (sumber, saat mula)
KAD_MASA = [("0613", 0.4), ("0663", 0.6), ("0661", 0.4), ("0602", 60)]
# Nama dan jawatan seperti diberi oleh pengguna: (nama, jawatan, perkataan pencetus, kejadian ke-)
PEMIMPIN = [("YB Chiew Choon Man", "Ahli Parlimen P219 Miri<br>Timbalan Menteri Pelancongan, Seni dan Budaya Malaysia", "Yang", 1),
            ("YB Dato Sri Lee Kim Shin", "ADUN N.75 Senadin, Miri, Sarawak", "Yang", 2),
            ("YB Datuk Mohamad bin Alamin", "Pernah berkhidmat sebagai<br>Timbalan Menteri Pendidikan II Malaysia", "Yang", 3),
            ("Datuk Masyati binti Abang Ibrahim", "Kementerian Pendidikan Malaysia", "Masyati", 0)]
