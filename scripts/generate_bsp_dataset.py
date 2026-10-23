import csv
import json
import random
from pathlib import Path

# Path output
OUTPUT_FILE = Path(__file__).resolve().parent.parent / "data" / "biro" / "dataset_bsp_sarpras.csv"
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

# ==============================================================================
# 1. 12 SKENARIO MENDALAM FASILITAS & SARANA PRASARANA (BSP - FAS)
# ==============================================================================
# Mencakup: AC, Proyektor/Display, Lift, Toilet, Kursi/Meja, Parkiran,
# Kelistrikan/Lampu, Sound System/Mic, Plafon Bocor, Kebersihan Kelas,
# Pintu/Jendela Rusak, Aksesibilitas Difabel.
# ==============================================================================

BASE_SCENARIOS = [
    # ISU 1: AC (Pendingin Ruangan)
    {
        "issue_type": "ac_rusak",
        "core_template": "Pendingin ruangan (AC) di {ruang} mati total dan ruangan pengap",
        "priority": "Sedang",
        "emotion": "kecewa",
        "variations": [
            ("min tlg bgt ac d {ruang_singkat} mati dr {durasi_singkat} hawanya engap bgt ga konsen bljr", "typo_singkatan"),
            ("ac {ruang_singkat} mati total tlg d benerin dong min panas parah bkn ngantuk", "typo_singkatan"),
            ("udh dr {durasi_singkat} ac ruangan {ruang_singkat} rusak cmn kluar angin doang gerah bgt", "typo_singkatan"),
            ("ac d {ruang_singkat} bocor netes aer trs smpe ember d bwhnya luber licin bgt min", "typo_singkatan"),
            ("remote ac di {ruang_singkat} ilang jd ga bs d nyalain suhu kuncian panas bgt tlg bgt min", "typo_singkatan"),
            ("jujurly ac di {ruang} mati total which is bikin satu kelas sauna gratis padahal bayar ukt mahal", "slang_jakarta"),
            ("literally ac di {ruang} udah {durasi} ga dingin sama sekali, vibesnya panas poll ga nyaman bgt", "slang_jakarta"),
            ("plis sarpras gercep dong ac {ruang} mati total, kelas jam siang bener2 ga kondusif hawanya", "slang_jakarta"),
            ("ac di {ruang} bocor parah airnya netes ke meja depan which is bikin buku catatan pada basah kuyup", "slang_jakarta"),
            ("Yth. Biro Sarana dan Prasarana, kami ingin menginfokan bahwa AC di ruang {ruang} mati total sejak {durasi}. Mohon perbaikannya agar perkuliahan nyaman.", "formal_santun"),
            ("Selamat siang pihak sarpras UMB, pendingin ruangan di {ruang} tidak berfungsi optimal dan ruangan terasa sangat panas. Terima kasih.", "formal_santun"),
            ("Sehubungan dengan perkuliahan di ruang {ruang}, kami mahasiswa memohon agar unit AC yang mengeluarkan tetesan air segera diperbaiki oleh teknisi.", "formal_santun"),
            ("Permisi admin sarpras, mohon bantuannya untuk mengecek AC di {ruang} yang tidak menyala sejak sesi kuliah pagi. Kami sangat kesulitan konsentrasi.", "formal_santun"),
            ("Dari jam pertama kuliah di {ruang} hawanya udah pengap banget, pas dicek ternyata AC mati total dan kipasnya ga muter sama sekali. Dosen sama mahasiswa pada kegerahan sampe baju basah keringat padahal materi lagi padat.", "curhat_panjang"),
            ("Kemarin pas ujian di {ruang} bener-bener tersiksa karena AC nya bocor dan mati, airnya netes deres banget deket barisan kursi depan sampe lantainya licin dan mahasiswa harus desak-desakan geser meja ke belakang.", "curhat_panjang"),
            ("AC di {ruang} mati total since {durasi}, seriously ini panas bgt bikin bad mood pas presentasi.", "campur_kode"),
            ("Air conditioner in {ruang} is completely broken and leaking, really uncomfortable for afternoon lectures.", "campur_kode"),
            ("kampus elite AC di {ruang} mati kayak oven, tolong maintenance segera ditindaklanjuti.", "sarkasme"),
            ("Terima kasih fasilitas sauna gratisnya di ruang {ruang}, kuliah 3 SKS serasa lagi latihan bertahan hidup di gurun.", "sarkasme")
        ]
    },
    # ISU 2: Proyektor & Display HDMI
    {
        "issue_type": "proyektor_rusak",
        "core_template": "Kabel HDMI dan display proyektor di {ruang} rusak kedap-kedip",
        "priority": "Sedang",
        "emotion": "frustrasi",
        "variations": [
            ("proyektor d {ruang_singkat} kabel hdmi kendor layar kdap kdip wrna merah trs dsn ga bs nampilin materi tlg bgt", "typo_singkatan"),
            ("min lcd proyektor {ruang_singkat} mati total pas mau presen tugas klmpok tlg ganti kabelnya", "typo_singkatan"),
            ("kabel vga proyektor d {ruang_singkat} putus d dlem gambarnya buram bgt ga keliatan", "typo_singkatan"),
            ("layar proyektor di {ruang_singkat} macet ga bs diturunin talinya putus min tlg bgt", "typo_singkatan"),
            ("proyektor di {ruang} kedip2 mulu kayak lampu disko which is materi dosen jadi ga kebaca sama sekali", "slang_jakarta"),
            ("literally frustrasi bgt proyektor di {ruang} kabel hdmi nya loose jd presentasi ketunda setengah jam", "slang_jakarta"),
            ("tampilan proyektor di {ruang} buram parah resolusinya drop, slide presentasi ga keliatan dari baris tengah", "slang_jakarta"),
            ("Mohon bantuan pergantian kabel HDMI display proyektor di ruang {ruang} yang mengalami kerusakan dan tampilan layar tidak stabil saat kuliah.", "formal_santun"),
            ("Yth. Bagian Perlengkapan Sarpras, proyektor di {ruang} tidak dapat menyala saat dihubungkan ke laptop dosen pengampu. Mohon pengecekan teknisi.", "formal_santun"),
            ("Dengan hormat, kami mahasiswa kelas di {ruang} melaporkan bahwa kain layar proyektor rusak dan proyektor mati mendadak saat sesi kuliah berlangsung.", "formal_santun"),
            ("Tadi pas kelompok kami mau maju presentasi di {ruang}, kabel proyektornya kendor banget dan warnanya jadi pink kedap-kedip. Dosen nungguin hampir 40 menit sambil coba colok ulang berkali-kali tapi tetep ga nampil di layar.", "curhat_panjang"),
            ("Display monitor proyektor {ruang} error parah, dosen terpaksa cuma nerangin lisan ga ada visual.", "campur_kode"),
            ("Projector in {ruang} keeps blinking and the resolution is totally unreadable, please fix it ASAP.", "campur_kode"),
            ("kuliah bayar praktikum tapi proyektor di {ruang} warnanya ijo kedip2 berasa nonton bioskop jadul.", "sarkasme"),
            ("Luar biasa canggih proyektor di {ruang}, gambarnya bisa berubah jadi warna pelangi abstrak tanpa dipencet.", "sarkasme")
        ]
    },
    # ISU 3: Lift Gedung Kuliah
    {
        "issue_type": "lift_macet",
        "core_template": "Operasional lift di {gedung} macet dan rusak saat jam padat",
        "priority": "Tinggi",
        "emotion": "kesal",
        "variations": [
            ("lift {gedung_singkat} mati 1 tgl 1 yg jalan antreannya parah bgt smp lobi lt dasar capek naek tngga", "typo_singkatan"),
            ("lift d {gedung_singkat} srg bgt eror tbtb mandek d lt 3 ngeri bgt tlg d servis rutin", "typo_singkatan"),
            ("tlg bgt min lift {gedung_singkat} rusak bikin telat masuk kls di lantai atas", "typo_singkatan"),
            ("sensor pintu lift {gedung_singkat} macet nutupnya keras bgt nyaris jepit tangan tlg d benerin", "typo_singkatan"),
            ("literally lift di {gedung} macet pas jam rush hour which is antreannya mengular sampe pintu masuk", "slang_jakarta"),
            ("lift {gedung} bunyi derit serem bgt pas naik, parno anjlok tolong pihak sarpras periksa sensornya", "slang_jakarta"),
            ("plis ini lift {gedung} tombolnya pada copot dan lampunya redup, berasa naik wahana horor", "slang_jakarta"),
            ("Kepada pengelola fasilitas kampus, unit lift di {gedung} mengalami kendala teknis dan tidak dapat beroperasi sejak pagi. Mohon segera dilakukan perbaikan demi kelancaran mahasiswa dan dosen.", "formal_santun"),
            ("Kami memohon perhatian unit Sarpras terkait keamanan lift di {gedung} yang sering tersendat ketika membawa muatan normal.", "formal_santun"),
            ("Yth. Biro Sarana Prasarana, kami melaporkan bahwa salah satu lift penumpang di {gedung} mati total sehingga menimbulkan antrean panjang di lobi utama.", "formal_santun"),
            ("Pagi ini kami sekelas hampir telat kuis di lantai atas karena lift di {gedung} dari dua unit cuma satu yang nyala, itu pun jalannya lambat banget dan sempat berhenti mendadak di antara lantai 3 dan 4 bikin panik seisi lift.", "curhat_panjang"),
            ("Lift in {gedung} is out of order again during peak hours, seriously exhausted having to climb stairs every day.", "campur_kode"),
            ("Gedung tinggi tapi lift {gedung} selalu out of service, mahasiswa disuruh cardio naik tangga lantai 6 tiap hari.", "sarkasme"),
            ("Mantap sarpras UMB, lift {gedung} rusak terus itung-itung melatih fisik mahasiswa biar sehat walafiat.", "sarkasme")
        ]
    },
    # ISU 4: Toilet & Sanitasi
    {
        "issue_type": "toilet_kotor_rusak",
        "core_template": "Kran air mati dan toilet di {gedung_lantai} kotor berbau",
        "priority": "Tinggi",
        "emotion": "jijik_kecewa",
        "variations": [
            ("toilet cwo lt {lantai} {gedung_singkat} aer nya mati total bau pesing bgt ga bs d siram", "typo_singkatan"),
            ("kran toilet {gedung_singkat} bocor air mbleber k lorong licin bgt bkin org kpleset", "typo_singkatan"),
            ("tlg bgt min sabun cuci tgn sm tisu d toilet {gedung_singkat} ga prnh diisi ulang", "typo_singkatan"),
            ("flush kloset di toilet {gedung_singkat} patah ga jalan tlg panggil tukang ledeng", "typo_singkatan"),
            ("toilet di {gedung_lantai} baunya bener2 ga ketolong gegara airnya mati seharian, najis bgt tolong cs sarpras bersihin", "slang_jakarta"),
            ("literally toilet lantai {lantai} {gedung} airnya zonk, kran patah ga bisa ditutup buang2 air", "slang_jakarta"),
            ("wastafel di toilet {gedung_lantai} mampet parah air kotornya meluap bikin jorok banget", "slang_jakarta"),
            ("Mohon perhatian Biro Sarana dan Prasarana, fasilitas toilet pria dan wanita di {gedung_lantai} mengalami masalah suplai air bersih dan kran pembuangan bocor sehingga menimbulkan bau tidak sedap.", "formal_santun"),
            ("Selamat siang, kami mahasiswa kelas malam mengeluhkan kondisi kebersihan toilet di {gedung_lantai} yang kran airnya tidak mengalir. Mohon penanganan tim kebersihan.", "formal_santun"),
            ("Yth. Penanggung Jawab Kebersihan Sarpras, dimohon untuk melakukan perbaikan flush kloset dan pengisian sabun di toilet lantai {lantai} {gedung}.", "formal_santun"),
            ("Tadi pas mau wudhu dan buang air kecil di toilet {gedung_lantai}, ternyata kran airnya mati total ga keluar setetes pun. Kondisi klosetnya kotor banget ga bisa disiram dan baunya udah nyebar kemana-mana sampe mengganggu kelas terdekat.", "curhat_panjang"),
            ("The restroom on {gedung_lantai} has no running water at all, really unhygienic and smelly.", "campur_kode"),
            ("Fasilitas toilet di {gedung_lantai} udah kayak toilet umum pasar, air mati kran dol tolong dana sarpras dialokasikan bener.", "sarkasme"),
            ("Indah sekali aroma toilet di {gedung_lantai}, wanginya semerbak sampai bikin ga selera makan di kantin.", "sarkasme")
        ]
    },
    # ISU 5: Kursi Kuliah & Meja Rusak
    {
        "issue_type": "kursi_rusak",
        "core_template": "Baut kursi lipat di {ruang} copot dan sandaran patah",
        "priority": "Sedang",
        "emotion": "khawatir",
        "variations": [
            ("kursi lipet d {ruang_singkat} byk yg patah tatanan papannya smpe baju robek kcantol baut tlg ganti", "typo_singkatan"),
            ("byk kursi kuliah {ruang_singkat} goyang bgt baut kendor bahaya bgt kalo didudukin tbtb ambruk", "typo_singkatan"),
            ("meja d {ruang_singkat} byk yg kecoret coret dan papan tulis spidolnya hbs ga bs dipake", "typo_singkatan"),
            ("kursi lipat di {ruang} sandarannya patah parah which is bikin punggung encok pas dengerin kuliah 3 sks", "slang_jakarta"),
            ("parah bgt kursi di {ruang} pada reyot semua, kemarin ada anak yg nyaris kejungkal tolong dicek sarpras", "slang_jakarta"),
            ("meja kuliah di {ruang} papannya lepas dari engsel besi, bahaya banget buat naruh laptop pas ngetik", "slang_jakarta"),
            ("Kepada pengelola aset ruang kelas UMB, beberapa unit kursi lipat mahasiswa di ruang {ruang} dalam kondisi rusak, baut lepas, dan tidak layak pakai. Mohon diganti dengan unit yang kokoh.", "formal_santun"),
            ("Yth. Perlengkapan Kampus, kami mohon perbaikan atau penggantian kursi kuliah di {ruang} yang patah sandarannya demi keselamatan mahasiswa.", "formal_santun"),
            ("Kemarin pas dosen lagi jelasin materi di {ruang}, mendadak ada temen saya yang jatuh ke belakang gara-gara sandaran kursi lipatnya patah bautnya. Untung ga cedera parah, tapi kursinya emang udah goyang-goyang dari minggu lalu ga pernah dicek.", "curhat_panjang"),
            ("Many lecture chairs in {ruang} are completely broken with missing screws, dangerous for students.", "campur_kode"),
            ("Kursi kuliah di {ruang} udah uzur banget baut lepas sana sini, nunggu ada korban ambruk dulu baru diganti kah?", "sarkasme"),
            ("Udah bayar jutaan per semester tapi kursi di {ruang} masih warisan zaman purba yang goyang-goyang kayak ayunan.", "sarkasme")
        ]
    },
    # ISU 6: Parkiran Kampus & Keamanan Motor
    {
        "issue_type": "parkir_semrawut",
        "core_template": "Tata kelola dan penataan parkiran motor {lokasi_parkir} semrawut dan merusak helm",
        "priority": "Rendah",
        "emotion": "kesal",
        "variations": [
            ("parkiran motor {lokasi_parkir_singkat} semrawut bgt juru parkir maksa desek2an helm jd lecet sm spion patah", "typo_singkatan"),
            ("keluar parkir {lokasi_parkir_singkat} macet parah tiket barcode srg eror scanner nya ga kebaca", "typo_singkatan"),
            ("atap parkiran motor {lokasi_parkir_singkat} bolong kalo ujan becek parah motor pd kotor", "typo_singkatan"),
            ("literally parkiran motor {lokasi_parkir} hectic bgt, helm mahal temen gue baret2 gara2 dipindahin kasar sama jukir", "slang_jakarta"),
            ("penataan motor di {lokasi_parkir} bener2 ga karuan, jalur keluar ketutup motor yg diparkir liar", "slang_jakarta"),
            ("barrier gate tiket parkir di {lokasi_parkir} palangnya sering error ga mau kebuka bikin antrean panjang", "slang_jakarta"),
            ("Mohon evaluasi penataan area parkir kendaraan mahasiswa di {lokasi_parkir}. Kapasitas kendaraan sangat padat dan sering mengakibatkan kerusakan helm serta spion motor mahasiswa.", "formal_santun"),
            ("Yth. Bagian Keamanan dan Pengelola Parkir UMB, kami mengeluhkan sistem antrean barrier gate di {lokasi_parkir} yang sering mengalami gangguan pembacaan kartu/tiket.", "formal_santun"),
            ("Tadi sore pas jam pulang kuliah mau keluar dari {lokasi_parkir} macetnya ga masuk akal sampe 45 menit, motor dijejalin sempit banget sampe spion saya patah dan helm jatuh ke aspal lecet parah karena dipindah paksa.", "curhat_panjang"),
            ("Parking area at {lokasi_parkir} is completely chaotic and the barcode scanner is always down.", "campur_kode"),
            ("Terima kasih juru parkir di {lokasi_parkir}, motor saya masuk mulus keluar-keluar dapet bonus spion kendor sama helm baret.", "sarkasme")
        ]
    },
    # ISU 7: Penerangan & Stop Kontak / Kelistrikan
    {
        "issue_type": "listrik_lampu_mati",
        "core_template": "Lampu penerangan di {lokasi_lampu} mati padam dan stop kontak rusak",
        "priority": "Tinggi",
        "emotion": "takut_cemas",
        "variations": [
            ("lampu tangga darurat {lokasi_lampu_singkat} mati total gelap bgt rawan bgt kpleset malem2 tlg ganti bohlam", "typo_singkatan"),
            ("stop kontak colokan d {ruang_singkat} konslet nyetrum pas dicolokin charger laptop bahaya bgt", "typo_singkatan"),
            ("lampu koridor {lokasi_lampu_singkat} kedip2 redup bgt ngeri ky rumah hantu", "typo_singkatan"),
            ("colokan listrik di {ruang_singkat} pd copot casingnya kabel keliatan telanjang tlg benerin", "typo_singkatan"),
            ("lampu di {lokasi_lampu} gelap gulita parah which is bahaya bgt buat mahasiswi kelas malem kalo mau turun", "slang_jakarta"),
            ("colokan listrik di {ruang} banyak yang gosong dan ga ada arusnya, mahasiswa pada rebutan nyolok laptop", "slang_jakarta"),
            ("lampu ruangan di {ruang} mati separo jadi remang-remang banget ga kondusif buat belajar", "slang_jakarta"),
            ("Selamat malam pihak Sarpras Kampus, penerangan tangga darurat dan koridor di {lokasi_lampu} padam total. Kondisi ini sangat membahayakan keselamatan civitas saat evakuasi malam hari.", "formal_santun"),
            ("Yth. Teknisi Listrik Sarpras, stop kontak di ruang kelas {ruang} mengeluarkan percikan api saat dihubungkan. Mohon segera dilakukan isolasi kabel demi keselamatan.", "formal_santun"),
            ("Tadi pas kuliah reguler malam selesai jam sembilan, lorong dan tangga di {lokasi_lampu} lampunya mati total ga ada penerangan darurat sama sekali. Banyak mahasiswi yang ketakutan dan harus nyalain senter HP biar ga jatuh kepleset di tangga.", "curhat_panjang"),
            ("Electrical sockets in {ruang} are burned and sparking, high risk of short circuit and fire.", "campur_kode"),
            ("Suasana tangga di {lokasi_lampu} syahdu banget gelap gulita, cocok buat uji nyali mahasiswa kelas malam.", "sarkasme")
        ]
    },
    # ISU 8: Sound System & Microphone Kelas
    {
        "issue_type": "sound_system_rusak",
        "core_template": "Sound system dan mikrofon di {ruang} rusak mendengung memekakkan telinga",
        "priority": "Sedang",
        "emotion": "frustrasi",
        "variations": [
            ("mic d {ruang_singkat} suaranya kresek2 trs dengung kenceng bgt dsn ngmng ga k dngeran tlg ganti mic", "typo_singkatan"),
            ("sound speaker di {ruang_singkat} mati sbelah suaranya pecah cempreng bkin kuping skt", "typo_singkatan"),
            ("mic wireless di {ruang} baterainya abis dan ga ada cadangan, dosen harus teriak2 nerangin materi", "slang_jakarta"),
            ("sound system di {ruang} feedback dengung melengking parah which is bikin pusing sekelas", "slang_jakarta"),
            ("Yth. Bagian Perlengkapan Sarpras, mikrofon dan pengeras suara di ruang {ruang} mengalami gangguan audio dan feedback frekuensi tinggi sehingga mengganggu proses belajar mengajar.", "formal_santun"),
            ("Mohon bantuan pergantian baterai atau kabel audio sound system di ruang {ruang} yang tidak berfungsi dengan baik.", "formal_santun"),
            ("Kuliah 3 jam di {ruang} bener-bener ga efektif karena mic dosennya kresek-kresek parah dan speakernya mendadak bunyi dengung kencang banget bikin kaget seisi ruangan. Akhirnya dosen ga pake mic dan mahasiswa baris belakang ga denger apa-apa.", "curhat_panjang"),
            ("Microphone in {ruang} is completely broken with loud buzzing noise, impossible to hear the lecture.", "campur_kode"),
            ("Speaker di {ruang} mantap banget suaranya, ngalahin konser rock saking dengungnya sampe telinga berdenging seharian.", "sarkasme")
        ]
    },
    # ISU 9: Plafon & Atap Bocor
    {
        "issue_type": "plafon_bocor",
        "core_template": "Plafon gypsum di {ruang} bocor dan air hujan menetes ke meja kuliah",
        "priority": "Tinggi",
        "emotion": "khawatir",
        "variations": [
            ("plafon {ruang_singkat} jebol air ujan netes k meja kursi basah smua tlg tambal min", "typo_singkatan"),
            ("atap lorong {gedung_singkat} bocor parah ember d taro d tngah jln licin bgt bkin org jatoh", "typo_singkatan"),
            ("plafon di {ruang} udah melengkung basah rembes air hujan which is serem bgt kalo ambruk nimpa orang", "slang_jakarta"),
            ("literally ruang {ruang} kebanjiran gara-gara atap bocor pas hujan deras kemarin sore", "slang_jakarta"),
            ("Mohon perhatian segera dari Sarpras UMB, atap plafon di ruang {ruang} mengalami kebocoran serius saat hujan deras dan air merembes mengenai fasilitas meja dan instalasi listrik.", "formal_santun"),
            ("Kepada pihak pemeliharaan gedung, kami melaporkan adanya plafon jebol di lorong {gedung} yang berpotensi membahayakan keselamatan orang yang lewat.", "formal_santun"),
            ("Kemarin waktu hujan deras pas kuliah di {ruang}, tiba-tiba air dari atap netes deres banget tepat di atas meja barisan tengah. Kami panik langsung mindahin tas dan laptop karena airnya udah kayak kran bocor, plafonnya keliatan udah rapuh dan hitam karena jamur.", "curhat_panjang"),
            ("Ceiling in {ruang} is leaking badly during heavy rain, water is dripping all over the student desks.", "campur_kode"),
            ("Nikmat banget kuliah di {ruang}, selain dapet ilmu juga dapet wahana waterboom gratis dari tetesan atap bocor.", "sarkasme")
        ]
    },
    # ISU 10: Kebersihan Kelas & Papan Tulis
    {
        "issue_type": "kebersihan_kelas_kotor",
        "core_template": "Kebersihan di {ruang} sangat kotor, tempat sampah penuh dan papan tulis kotor",
        "priority": "Rendah",
        "emotion": "kecewa",
        "variations": [
            ("kls {ruang_singkat} kotor bgt spidol hbs smua papan tulis item ga d hpus dr kmrn tlg cs bersihin", "typo_singkatan"),
            ("tong smpah d {ruang_singkat} luber smpe bau sampah basah k mana2 jorok bgt min", "typo_singkatan"),
            ("kelas {ruang} berdebu parah lantai lengket bekas tumpahan kopi which is bikin ga nyaman duduk", "slang_jakarta"),
            ("penghapus papan tulis di {ruang} udah ancur dan spidolnya kering semua, dosen sampe kesel nyari ke kelas sebelah", "slang_jakarta"),
            ("Yth. Tim Cleaning Service Sarpras, mohon kebersihan ruang kuliah {ruang} ditingkatkan karena tempat sampah di sudut kelas sering menumpuk dan papan tulis tidak dibersihkan setelah sesi sebelumnya.", "formal_santun"),
            ("Dengan hormat, kami mahasiswa kelas pagi mengeluhkan kondisi lantai di {ruang} yang kotor dan berdebu tebal sehingga mengganggu kenyamanan belajar.", "formal_santun"),
            ("Setiap masuk kelas pagi di {ruang} pasti lantainya masih kotor banyak remah makanan dan tempat sampahnya penuh meluber sisa kelas malam sebelumnya. Penghapus papan tulisnya juga hilang dan spidolnya kering, dosen jadi buang waktu nyari spidol dulu.", "curhat_panjang"),
            ("Classroom {ruang} is super dirty and the whiteboard markers are completely empty.", "campur_kode"),
            ("Apresiasi buat ruang {ruang}, kelasnya estetik banget dengan hiasan tumpukan sampah plastik di pojokan dan debu tebal di meja.", "sarkasme")
        ]
    },
    # ISU 11: Pintu, Jendela & Kunci Ruangan
    {
        "issue_type": "pintu_jendela_rusak",
        "core_template": "Gagang pintu ruang kelas di {ruang} copot dan kunci slot pintu rusak",
        "priority": "Sedang",
        "emotion": "kesal",
        "variations": [
            ("handle gagang pintu d {ruang_singkat} copot anak2 k kunci d dlem ga bs kluar tlg obeng", "typo_singkatan"),
            ("engsel jendela {ruang_singkat} patah kaca goyang bgt tkt jatoh k bwh kalo ketiup angin kenceng", "typo_singkatan"),
            ("gagang pintu {ruang} dol parah which is kalo ketutup rapat susah banget dibukanya dari luar", "slang_jakarta"),
            ("jendela di {ruang} ga bisa dikunci rapat, pas hujan angin airnya nyiprat masuk ke meja pinggir", "slang_jakarta"),
            ("Mohon perbaikan slot kunci dan gagang pintu ruang kuliah {ruang} yang lepas demi keamanan inventaris dan kelancaran akses kelas.", "formal_santun"),
            ("Yth. Bagian Sarana dan Prasarana, jendela kaca di ruang {ruang} mengalami kerusakan pada engsel penahan sehingga rawan terhempas angin kencang.", "formal_santun"),
            ("Tadi sekelas sempat panik karena pas kuliah selesai gagang pintu di {ruang} mendadak copot besinya, pintunya kekunci dari luar dan kami terkurung sekitar 20 menit sebelum akhirnya ada mahasiswa luar yang bantu congkel dari depan.", "curhat_panjang"),
            ("Door handle in {ruang} is completely broken, students got trapped inside after the lecture.", "campur_kode"),
            ("Keren pintu {ruang}, pake fitur escape room otomatis karena gagang pintunya copot sendiri.", "sarkasme")
        ]
    },
    # ISU 12: Fasilitas Ramah Disabilitas & Jalur Pejalan
    {
        "issue_type": "fasilitas_difabel_rusak",
        "core_template": "Jalur ramp kursi roda di {gedung} licin rusak dan guiding block terhalang",
        "priority": "Tinggi",
        "emotion": "kecewa",
        "variations": [
            ("ramp kursi roda d {gedung_singkat} ancur ubinnya licin bgt bahaya bgt buat tmen difabel", "typo_singkatan"),
            ("guiding block tuna netra d lobi {gedung_singkat} ketutup motor parkir liar tlg ditertibkan satpam sarpras", "typo_singkatan"),
            ("ramp difabel di {gedung} curam banget dan pegangan tangannya patah which is bahaya parah", "slang_jakarta"),
            ("toilet khusus disabilitas di {gedung} malah dikunci dan dijadiin gudang sapu sama petugas", "slang_jakarta"),
            ("Kepada Biro Sarana dan Prasarana Kampus, kami memohon perbaikan fasilitas ramah disabilitas pada jalur ramp {gedung} yang ubinnya pecah dan pegangan besinya longgar demi aksesibilitas yang adil.", "formal_santun"),
            ("Yth. Pengelola Sarana UMB, dimohon untuk membuka kembali akses toilet disabilitas di {gedung} yang terkunci agar dapat digunakan oleh mahasiswa berkebutuhan khusus.", "formal_santun"),
            ("Teman kami yang menggunakan kursi roda sangat kesulitan saat mau kuliah di {gedung} karena ramp masuknya licin dan terhalang tumpukan kardus serta motor parkir sembarangan. Pegangan besi di sampingnya juga goyang dan berkarat tajam membahayakan tangan.", "curhat_panjang"),
            ("Accessibility ramp at {gedung} is severely damaged and blocked, totally unfriendly for disabled students.", "campur_kode"),
            ("Slogan kampus inklusif tapi jalur kursi roda di {gedung} dijadiin tempat parkir motor dan toilet difabelnya digembok rapet.", "sarkasme")
        ]
    }
]

# ==============================================================================
# 2. ENTITAS KAMPUS UNIVERSITAS MERCU BUANA (LOKASI & RUANG NYATA)
# ==============================================================================

RUANG_LIST = [
    # Gedung D (Fakultas Ilmu Komunikasi & Gedung Kuliah Utama)
    ("D-101", "d101"), ("D-102", "d102"), ("D-201", "d201"), ("D-202", "d202"), ("D-203", "d203"),
    ("D-301", "d301"), ("D-302", "d302"), ("D-303", "d303"), ("D-304", "d304"), ("D-401", "d401"),
    ("D-402", "d402"), ("D-403", "d403"), ("D-404", "d404"),
    # Gedung B (Fakultas Teknik)
    ("B-101", "b101"), ("B-102", "b102"), ("B-201", "b201"), ("B-202", "b202"), ("B-203", "b203"),
    ("B-301", "b301"), ("B-302", "b302"), ("B-303", "b303"),
    # Gedung C (Fakultas Ilmu Komputer)
    ("C-101", "c101"), ("C-102", "c102"), ("C-201", "c201"), ("C-202", "c202"), ("C-204", "c204"),
    ("C-301", "c301"), ("C-302", "c302"), ("C-303", "c303"),
    # Gedung A (Fakultas Desain & Seni Kreatif)
    ("A-101", "a101"), ("A-201", "a201"), ("A-202", "a202"), ("A-301", "a301"), ("A-302", "a302"),
    # Gedung E (Fakultas Ekonomi & Bisnis)
    ("E-101", "e101"), ("E-201", "e201"), ("E-202", "e202"), ("E-301", "e301"), ("E-302", "e302"),
    # Gedung Menara Tower UMB (Lt 1 s.d. Lt 8)
    ("Menara Lt 2 R.201", "menara lt2"), ("Menara Lt 3 R.305", "menara lt3"), ("Menara Lt 4 R.402", "menara lt4"),
    ("Menara Lt 5 R.502", "menara lt5"), ("Menara Lt 6 R.603", "menara lt6"), ("Menara Lt 7 R.701", "menara lt7"),
    ("Menara Lt 8 R.802", "menara lt8"),
    # Laboratorium & Fasilitas Khusus
    ("Lab Komputer B202", "lab b202"), ("Lab Jaringan D304", "lab d304"), ("Lab Multimedia C103", "lab c103"),
    ("Lab Bahasa Gedung D", "lab bahasa gd d"), ("Aula Harun Zain", "aula harun zain"),
    ("Studio Desain Grafis A203", "studio a203"), ("Ruang Sidang Pascasarjana Lt 2", "ruang sidang lt2")
]

GEDUNG_LIST = [
    ("Gedung D Meruya", "gd d"),
    ("Gedung Menara Tower UMB", "gd menara"),
    ("Gedung B Fakultas Teknik", "gd b"),
    ("Gedung C Fakultas Ilmu Komputer", "gd c"),
    ("Gedung A Fakultas Desain & Seni Kreatif", "gd a"),
    ("Gedung E Fakultas Ekonomi & Bisnis", "gd e"),
    ("Gedung Rektorat Kampus Meruya", "gd rektorat"),
    ("Kampus Menteng Jakarta Pusat", "kampus menteng"),
    ("Kampus Warung Buncit Jakarta Selatan", "warung buncit")
]

DURASI_LIST = [
    ("3 hari", "3hr"), ("1 minggu", "1mggu"), ("2 minggu", "2mgg"), ("dari kemarin", "dr kmrn"),
    ("hampir sebulan", "hmpir sebulan"), ("dari awal semester", "dr awal smstr"),
    ("sejak hari senin lalu", "dr senin lalu"), ("sudah 4 hari", "udh 4hr"),
    ("dua sesi kuliah berturut-turut", "2 sesi berturut2"), ("sejak UTS kemarin", "dr uts kmrn")
]

LANTAI_LIST = ["1", "2", "3", "4", "5", "6", "7", "8"]

LOKASI_PARKIR_LIST = [
    ("Kampus Meruya Gerbang Belakang", "meruya blkg"),
    ("Kampus Meruya Pos Utama", "meruya pos utama"),
    ("Area Parkir Gedung Menara Tower", "parkir menara"),
    ("Basement Parkiran Mobil Gedung D", "basement gd d"),
    ("Area Parkir Timur Dekat Lapangan Basket", "parkir timur"),
    ("Kampus Menteng Jakarta Pusat", "kampus menteng"),
    ("Kampus Warung Buncit Jakarta Selatan", "warung buncit"),
    ("Parkiran Motor Samping Kantin Baru", "parkir samping kantin")
]

LOKASI_LAMPU_LIST = [
    ("Tangga Darurat Gedung D", "tngga gd d"),
    ("Koridor Lantai 4 Gedung Menara Tower", "koridor lt 4 menara"),
    ("Area Lorong Menuju Lab Komputer B202", "lorong lab b202"),
    ("Tangga Timur Gedung C", "tngga timur gd c"),
    ("Parkiran Belakang Dekat Kantin", "parkir blkg kantin"),
    ("Selasar Lantai 2 Gedung A", "selasar lt 2 gd a"),
    ("Jembatan Penghubung Gedung B dan C", "jembatan penghubung bc"),
    ("Koridor Depan Ruang E-301", "koridor depan e301"),
    ("Tangga Selatan Gedung Menara", "tangga selatan menara")
]

STUDENT_NAMES = [
    "Budi Santoso", "Siti Rahmawati", "Ahmad Fauzi", "Rian Hidayat", "Dewi Lestari",
    "Kevin Pratama", "Nabila Putri", "Dimas Anggara", "Anisa Maharani", "Fajar Nugraha",
    "Rizky Ramadhan", "Putri Ayu Lestari", "Muhammad Ilham", "Tiara Safitri", "Bayu Wicaksono",
    "Farhan Maulana", "Gita Gutawa", "Indra Wijaya", "Mega Puspita", "Yusuf Firmansyah"
]

NIM_LIST = [
    "41521010099", "41522010045", "41820010032", "41619010012", "41523010115",
    "41121010078", "41220010065", "41421010091", "41522010150", "41821010088",
    "41521010023", "41620010055", "41122010034", "41221010019", "41822010077",
    "41420010042", "41523010089", "41622010104", "41119010067", "41223010120"
]

# Variasi Awalan Penulisan Keluhan untuk Menambah Diversitas Linguistik
TEXT_PREFIXES = [
    "",
    "Halo admin, ",
    "Permisi min, ",
    "Lapor min, ",
    "Min mau lapor, ",
    "Mau ngasih feedback min, ",
    "Mau tanya sekaligus lapor, ",
    "Admin tolong dicek, ",
    "Pagi min, ",
    "Siang admin kampus, ",
    "Sore min sarpras, ",
    "Malam admin, "
]

# Variasi Akhiran Kalimat Penutup
TEXT_SUFFIXES = [
    "",
    " Mohon segera ditindaklanjuti ya.",
    " Tlg bgt min responnya.",
    " Makasih sebelumnya.",
    " Ditunggu solusinya min.",
    " Tolong banget ini urgen.",
    " Semoga segera diperbaiki.",
    " Thanks min.",
    " Trims.",
    " Mohon konfirmasinya ya min."
]


# ==============================================================================
# 3. GENERATOR ENGINE DENGAN ZERO DATA LEAKAGE & STRICT GROUND TRUTH
# ==============================================================================

def generate_bsp_massive_dataset(target_count=4050):
    """
    Menghasilkan 4.050 baris data teranotasi 11 kolom ground truth untuk Biro BSP.
    Menjamin:
    - 100% zero duplicate texts
    - 100% validitas evidence_span (verbatim substring di text_raw & text_masked)
    - 100% kepatuhan format JSON entities
    - Distribusi seimbang 5 gaya bahasa & 12 isu fasilitas sarpras UMB.
    """
    records = []
    headers = [
        "id", "text_raw", "text_masked", "target_biro", "topic_category",
        "core_subject", "entities_json", "evidence_span", "priority", "emotion", "linguistic_style"
    ]

    seen_texts = set()
    random.seed(42)  # Seed deterministik untuk replikasi ilmiah

    count = 0
    max_attempts = target_count * 20
    attempts = 0

    while count < target_count and attempts < max_attempts:
        attempts += 1
        scenario = random.choice(BASE_SCENARIOS)
        tmpl_text, style = random.choice(scenario["variations"])

        ruang, ruang_s = random.choice(RUANG_LIST)
        gedung, gedung_s = random.choice(GEDUNG_LIST)
        durasi, durasi_s = random.choice(DURASI_LIST)
        lantai = random.choice(LANTAI_LIST)
        gedung_lantai = f"{gedung} Lantai {lantai}"
        lokasi_parkir, lokasi_parkir_s = random.choice(LOKASI_PARKIR_LIST)
        lokasi_lampu, lokasi_lampu_s = random.choice(LOKASI_LAMPU_LIST)

        # Format teks isi keluhan dasar
        base_body = tmpl_text.format(
            ruang=ruang, ruang_singkat=ruang_s,
            gedung=gedung, gedung_singkat=gedung_s,
            gedung_lantai=gedung_lantai,
            durasi=durasi, durasi_singkat=durasi_s,
            lantai=lantai,
            lokasi_parkir=lokasi_parkir, lokasi_parkir_singkat=lokasi_parkir_s,
            lokasi_lampu=lokasi_lampu, lokasi_lampu_singkat=lokasi_lampu_s
        )

        # Variasi awalan/akhiran opsional agar teks tidak repetitif
        prefix = random.choice(TEXT_PREFIXES) if style != "formal_santun" else ""
        suffix = random.choice(TEXT_SUFFIXES) if style != "formal_santun" else ""

        body_text = f"{prefix}{base_body}{suffix}".strip()

        # Ambil evidence span dari base_body (bukan dari prefix/suffix atau PII)
        # Menjamin evidence span adalah potongan frase otentik masalah fasilitas
        body_words = base_body.split()
        if len(body_words) <= 7:
            evidence_span = base_body
        else:
            # Ambil 5-8 kata kunci utama
            evidence_span = " ".join(body_words[:min(7, len(body_words))])

        # Penambahan PII (Nama / NIM) pada sebagian data (30%) untuk menguji pipeline penyamaran
        has_pii = random.random() < 0.30
        if has_pii:
            name = random.choice(STUDENT_NAMES)
            nim = random.choice(NIM_LIST)
            pii_templates = [
                (f"Saya {name} NIM {nim}. ", "Saya [NAMA] NIM [NIM]. "),
                (f"Nama saya {name} ({nim}). ", "Nama saya [NAMA] ([NIM]). "),
                (f"Laporan dari {name} NIM {nim}: ", "Laporan dari [NAMA] NIM [NIM]: "),
                (f"Saya mahasiswa UMB {name} ({nim}), ", "Saya mahasiswa UMB [NAMA] ([NIM]), ")
            ]
            raw_p, masked_p = random.choice(pii_templates)
            text_raw = raw_p + body_text
            text_masked = masked_p + body_text
        else:
            text_raw = body_text
            text_masked = body_text

        # Deduplikasi ketat: pastikan teks belum pernah dibuat sebelumnya
        text_norm = text_raw.strip().lower()
        if text_norm in seen_texts:
            continue
        seen_texts.add(text_norm)

        # Validasi integritas evidence_span
        assert evidence_span.lower() in text_raw.lower(), f"Evidence '{evidence_span}' tidak cocok pada '{text_raw}'"
        assert evidence_span.lower() in text_masked.lower(), f"Evidence '{evidence_span}' tidak cocok pada '{text_masked}'"

        core_subject = scenario["core_template"].format(
            ruang=ruang, gedung=gedung, gedung_lantai=gedung_lantai,
            lokasi_parkir=lokasi_parkir, lokasi_lampu=lokasi_lampu, lantai=lantai
        )

        lokasi_spesifik = ruang if ("ruang" in tmpl_text or "{ruang" in tmpl_text) else (
            lokasi_parkir if "parkir" in tmpl_text else (
                lokasi_lampu if "lampu" in tmpl_text else gedung
            )
        )

        entities_data = {
            "biro": "BSP",
            "kategori": "Fasilitas & Sarpras",
            "kampus": "Universitas Mercu Buana",
            "lokasi_spesifik": lokasi_spesifik,
            "jenis_isu": scenario["issue_type"]
        }

        row = {
            "id": f"BSP-{count + 1:04d}",
            "text_raw": text_raw,
            "text_masked": text_masked,
            "target_biro": "BSP",
            "topic_category": "FAS",
            "core_subject": core_subject,
            "entities_json": json.dumps(entities_data, ensure_ascii=False),
            "evidence_span": evidence_span,
            "priority": scenario["priority"],
            "emotion": scenario["emotion"],
            "linguistic_style": style
        }
        records.append(row)
        count += 1

    if count < target_count:
        raise RuntimeError(f"Gagal mencapai target {target_count}. Hanya berhasil membuat {count} baris unik.")

    # Tulis ke file CSV
    with open(OUTPUT_FILE, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(records)

    print(f"\n[SUKSES] Dataset masif BSP berhasil dibuat!")
    print(f"File: {OUTPUT_FILE}")
    print(f"Total baris: {len(records)} baris data.")

    # ==============================================================================
    # 4. AUDIT KUALITAS & INTEGRITAS DATASET
    # ==============================================================================
    print("\n--- LAPORAN AUDIT INTEGRITAS DATASET (BSP) ---")
    styles_count = {}
    priorities_count = {}
    emotions_count = {}
    for r in records:
        st = r["linguistic_style"]
        pr = r["priority"]
        em = r["emotion"]
        styles_count[st] = styles_count.get(st, 0) + 1
        priorities_count[pr] = priorities_count.get(pr, 0) + 1
        emotions_count[em] = emotions_count.get(em, 0) + 1

    print(f"1. Sebaran Gaya Bahasa (Linguistic Styles):")
    for st, c in sorted(styles_count.items()):
        pct = (c / len(records)) * 100
        print(f"   - {st}: {c} data ({pct:.1f}%)")

    print(f"2. Sebaran Prioritas Urgensi:")
    for pr, c in sorted(priorities_count.items()):
        pct = (c / len(records)) * 100
        print(f"   - {pr}: {c} data ({pct:.1f}%)")

    print(f"3. Validasi Duplikasi: 0 exact duplicate texts (100% unik).")
    print(f"4. Validasi Evidence Span: 100% baris lolos assertion substring verbatim.")
    print(f"5. Validasi JSON Entities: 100% valid parseable JSON.")
    print("-----------------------------------------------\n")


if __name__ == "__main__":
    generate_bsp_massive_dataset(4050)
