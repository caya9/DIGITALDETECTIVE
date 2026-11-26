"""
Complete definitions of all 5 educational mystery cases in Digital Detective: Mystery of Cyber Town.
Each case contains story intro, location, evidence items, interactive tool data,
NPC dialogues, multi-type quiz questions with explanations, and conclusion text.
"""

import os
from settings import IMAGES_DIR

EVIDENCE_IMG_DIR = os.path.join(IMAGES_DIR, "evidence")


def ev_icon(filename):
    return os.path.join(EVIDENCE_IMG_DIR, filename)


CASES = [
    {
        "id": "case_01",
        "number": 1,
        "code": "CASE 01",
        "title": "The Hacked Account",
        "subtitle": "Akun Lily Dibobol!",
        "topic": "Password Kuat, Autentikasi 2 Faktor & Keamanan Akun",
        "location_id": "room_lily",
        "location_name": "Kamar Belajar Lily",
        "victim_npc": "lily",
        "required_evidence_count": 3,
        "story_intro": [
            "Pagi ini, Digital Detective Agency menerima laporan darurat dari Lily, seorang siswi di Cyber Town.",
            "Lily panik karena tidak bisa masuk ke akun portal belajarnya. Password-nya berubah tanpa sepengetahuannya!",
            "Tugasmu: Periksa kamar belajar Lily, cek riwayat login komputer, temukan minimal 3 barang bukti penting, lalu amankan akunnya!",
        ],
        "evidence": [
            {
                "id": "c1_login_log",
                "name": "Riwayat Login Mencurigakan",
                "description": "Log menunjukkan login sukses pukul 02:14 WIB dari perangkat tak dikenal (IP 198.51.100.77) saat Lily sedang tidur.",
                "icon": ev_icon("ev_login_log.png"),
                "required": True,
                "case_title": "CASE 01: The Hacked Account",
            },
            {
                "id": "c1_weak_pass",
                "name": "Catatan Password Lemah",
                "description": "Sticky note di meja bertuliskan 'lily1234'. Password terlalu pendek, mudah ditebak, dan tanpa simbol!",
                "icon": ev_icon("ev_weak_pass.png"),
                "required": True,
                "case_title": "CASE 01: The Hacked Account",
            },
            {
                "id": "c1_unknown_ip",
                "name": "Jejak Sesi Perangkat Asing",
                "description": "Laptop Lily mencatat tautan reset palsu yang diklik kemarin malam sehingga peretas mendapat akses.",
                "icon": ev_icon("ev_unknown_ip.png"),
                "required": True,
                "case_title": "CASE 01: The Hacked Account",
            },
            {
                "id": "c1_2fa_note",
                "name": "Panduan Keamanan 2FA",
                "description": "Poster keamanan: Autentikasi Dua Faktor (2FA) menambah kode OTP sehingga peretas gagal masuk meski tahu password.",
                "icon": ev_icon("ev_2fa_note.png"),
                "required": False,
                "case_title": "CASE 01: The Hacked Account",
            },
        ],
        "quiz": [
            {
                "type": "multiple_choice",
                "question": "Dari bukti riwayat login dan catatan meja Lily, mengapa akunnya mudah diretas?",
                "options": [
                    "Menggunakan password lemah 'lily1234' dan tanpa 2FA",
                    "Monitor komputernya terlalu terang",
                    "Lily login pada siang hari dari rumahnya",
                    "Nama akunnya menggunakan huruf kecil",
                ],
                "answer": 0,
                "explanation": "Password seperti 'lily1234' sangat mudah ditebak oleh peretas. Password kuat harus panjang (minimal 12 karakter) dengan kombinasi huruf besar, kecil, angka, dan simbol!",
            },
            {
                "type": "true_false",
                "question": "Benar atau Salah: Mengaktifkan Autentikasi Dua Faktor (2FA) membantu melindungi akun meskipun password sempat bocor.",
                "options": ["Benar", "Salah"],
                "answer": 0,
                "explanation": "Benar! Dengan 2FA, siapa pun yang login tetap membutuhkan kode verifikasi tambahan (seperti OTP atau aplikasi autentikator), bukan hanya password.",
            },
            {
                "type": "ordering",
                "question": "Susun urutan tindakan pengamanan yang paling tepat saat akun diretas!",
                "items": [
                    "Ganti password menjadi kombinasi kuat dan unik",
                    "Keluarkan (logout) semua sesi perangkat asing",
                    "Aktifkan Autentikasi Dua Faktor (2FA)",
                ],
                "correct_order": [1, 0, 2],
                "explanation": "Pertama keluarkan sesi asing agar peretas terputus, segera ganti ke password baru yang kuat, lalu aktifkan 2FA sebagai pelindung ganda!",
            },
        ],
        "conclusion": "Kerja bagus, Detektif! Berkat analisismu, sesi peretas berhasil diputus, Lily mengganti password menjadi passphrase kuat, dan mengaktifkan 2FA!",
        "base_xp": 150,
        "base_coins": 80,
    },
    {
        "id": "case_02",
        "number": 2,
        "code": "CASE 02",
        "title": "The Fake Email",
        "subtitle": "Jebakan Hadiah Palsu!",
        "topic": "Phishing, Spam & Keamanan Internet",
        "location_id": "room_post",
        "location_name": "Cyber Post & Cafe",
        "victim_npc": "maya",
        "required_evidence_count": 3,
        "story_intro": [
            "Maya, warga Cyber Town, sangat gembira karena mendapat email bertuliskan 'SELAMAT! ANDA MENANG 1000 KOIN CYBER!'",
            "Namun email itu memintanya mengklik tautan aneh dan memasukkan password serta data pribadinya dalam 10 menit.",
            "Selidiki Cyber Post & Cafe! Periksa pengirim email, isi pesan, serta tautannya sebelum Maya tertipu!",
        ],
        "evidence": [
            {
                "id": "c2_fake_sender",
                "name": "Alamat Pengirim Mencurigakan",
                "description": "Email mengaku dari Cyber Town Resmi, tapi alamat aslinya 'promo@cyb3r-pr1ze-win.xyz' (bukan domain resmi).",
                "icon": ev_icon("ev_fake_sender.png"),
                "required": True,
                "case_title": "CASE 02: The Fake Email",
            },
            {
                "id": "c2_scam_text",
                "name": "Pesan Mendesak & Minta PIN",
                "description": "Isi surat memaksa korban mengirim password dan nomor identitas dalam 10 menit agar hadiah tidak hangus.",
                "icon": ev_icon("ev_scam_text.png"),
                "required": True,
                "case_title": "CASE 02: The Fake Email",
            },
            {
                "id": "c2_phish_link",
                "name": "Tautan Palsu (Phishing URL)",
                "description": "Saat diperiksa, tombol 'Klaim Hadiah' mengarah ke 'http://login-cybertown.fake-win.xyz', bukan situs resmi.",
                "icon": ev_icon("ev_phish_link.png"),
                "required": True,
                "case_title": "CASE 02: The Fake Email",
            },
            {
                "id": "c2_prize_banner",
                "name": "Ciri-Ciri Email Phishing",
                "description": "Papan informasi: Phishing menyamar sebagai pihak tepercaya untuk mencuri data pribadi atau password korban.",
                "icon": ev_icon("ev_prize_banner.png"),
                "required": False,
                "case_title": "CASE 02: The Fake Email",
            },
        ],
        "quiz": [
            {
                "type": "spot_suspicious",
                "question": "Pilih elemen paling mencurigakan yang membuktikan email hadiah Maya adalah PHISHING!",
                "options": [
                    "Pengirim: promo@cyb3r-pr1ze-win.xyz",
                    "Judul: Pemberitahuan Jam Buka Cafe",
                    "Tautan resmi: https://cybertown.gov.id",
                    "Salam pembuka: Halo Warga Cyber Town",
                ],
                "answer": 0,
                "explanation": "Domain 'cyb3r-pr1ze-win.xyz' mengganti huruf dengan angka (typosquatting) untuk menipu pembaca agar tampak seperti situs resmi.",
            },
            {
                "type": "multiple_choice",
                "question": "Apa tujuan utama dari serangan phishing seperti email yang diterima Maya?",
                "options": [
                    "Mempercepat koneksi Wi-Fi warga",
                    "Mencuri data pribadi, password, atau informasi sensitif korban",
                    "Membersihkan folder sampah di komputer",
                    "Mengirim pembaruan sistem operasi resmi",
                ],
                "answer": 1,
                "explanation": "Phishing adalah penipuan digital di mana pelaku menyamar sebagai pihak tepercaya (bank, sekolah, hadiah resmi) untuk mencuri data penting korban.",
            },
            {
                "type": "true_false",
                "question": "Benar atau Salah: Jika menerima email hadiah mencurigakan, kita sebaiknya langsung mengklik tautannya untuk mengecek kebenarannya.",
                "options": ["Benar", "Salah"],
                "answer": 1,
                "explanation": "Salah! Jangan pernah mengklik tautan atau lampiran dari email mencurigakan. Tandai sebagai spam/phishing, hapus, atau verifikasi lewat situs resmi secara manual.",
            },
        ],
        "conclusion": "Hebat! Maya batal mengirim datanya dan langsung melaporkan email tersebut sebagai phishing. Warga Cyber Town kini lebih waspada!",
        "base_xp": 170,
        "base_coins": 90,
    },
    {
        "id": "case_03",
        "number": 3,
        "code": "CASE 03",
        "title": "The Missing Files",
        "subtitle": "File Tugas Menghilang!",
        "topic": "File, Folder, Ekstensi File & Manajemen Data",
        "location_id": "room_lab_leo",
        "location_name": "Lab Komputer Kampus",
        "victim_npc": "leo_student",
        "required_evidence_count": 3,
        "story_intro": [
            "Leo, seorang mahasiswa Cyber Town, panik karena file tugas kuliahnya 'Tugas_Sains_Final.docx' hilang dari Desktop!",
            "Padahal ia harus mengumpulkannya sore ini. Ia punya banyak folder yang belum rapi dan beberapa file dengan ekstensi berbeda.",
            "Bantu Leo menjelajahi folder komputer, mencari nama file, mengenali ekstensi yang tepat, dan memulihkan tugasnya!",
        ],
        "evidence": [
            {
                "id": "c3_folder_tree",
                "name": "Peta Struktur Folder",
                "description": "Komputer Leo memiliki folder Documents, Downloads, Temp_Backup, dan Recycle_Bin dengan banyak file tercampur.",
                "icon": ev_icon("ev_folder_tree.png"),
                "required": True,
                "case_title": "CASE 03: The Missing Files",
            },
            {
                "id": "c3_search_clue",
                "name": "Lokasi File Tugas Ditemukan",
                "description": "Hasil pencarian menemukan 'Tugas_Sains_Final.docx' tersimpan di folder 'Temp_Backup/Semester_3/'!",
                "icon": ev_icon("ev_search_clue.png"),
                "required": True,
                "case_title": "CASE 03: The Missing Files",
            },
            {
                "id": "c3_file_ext",
                "name": "Identifikasi Ekstensi File",
                "description": "Ekstensi '.docx' adalah dokumen teks, '.png' gambar, sedangkan '.exe' adalah program yang bisa dijalankan.",
                "icon": ev_icon("ev_file_ext.png"),
                "required": True,
                "case_title": "CASE 03: The Missing Files",
            },
            {
                "id": "c3_recycle_bin",
                "name": "Catatan Backup & Kerapian",
                "description": "Menyimpan file di folder bernama jelas (misal: Kuliah/Tugas) dan membuat backup mencegah file hilang.",
                "icon": ev_icon("ev_recycle_bin.png"),
                "required": False,
                "case_title": "CASE 03: The Missing Files",
            },
        ],
        "quiz": [
            {
                "type": "matching",
                "question": "Cocokkan ekstensi file dengan fungsinya yang benar!",
                "pairs": [
                    {".docx": "Dokumen Teks / Tugas"},
                    {".png": "File Gambar"},
                    {".exe": "Program Aplikasi"},
                ],
                "explanation": "Ekstensi file (huruf setelah titik) memberi tahu komputer jenis file tersebut: .docx untuk dokumen kata, .png untuk gambar, dan .exe untuk program yang dapat dieksekusi.",
            },
            {
                "type": "multiple_choice",
                "question": "Di folder manakah file 'Tugas_Sains_Final.docx' milik Leo berhasil ditemukan saat investigasi?",
                "options": [
                    "Temp_Backup/Semester_3/",
                    "Music/Playlist_Santai/",
                    "System32/Drivers/",
                    "Wallpaper_HD/",
                ],
                "answer": 0,
                "explanation": "File tugas Leo ternyata dipindahkan otomatis ke folder Temp_Backup/Semester_3/. Fitur pencarian nama file sangat membantu saat kita lupa lokasi folder!",
            },
            {
                "type": "true_false",
                "question": "Benar atau Salah: Folder berfungsi sebagai wadah untuk mengelompokkan file agar mudah ditemukan dan dikelola.",
                "options": ["Benar", "Salah"],
                "answer": 0,
                "explanation": "Benar! Struktur folder yang rapi (seperti memisahkan folder Tugas, Foto, dan Backup) membuat manajemen data jauh lebih aman dan efisien.",
            },
        ],
        "conclusion": "Mantap! File 'Tugas_Sains_Final.docx' berhasil ditemukan dan dirapikan ke folder Tugas Kuliah beserta salinan cadangannya!",
        "base_xp": 180,
        "base_coins": 100,
    },
    {
        "id": "case_04",
        "number": 4,
        "code": "CASE 04",
        "title": "The Mysterious Virus",
        "subtitle": "Komputer Lab Terinfeksi!",
        "topic": "Virus Komputer, Malware & Antivirus",
        "location_id": "room_research",
        "location_name": "Cyber Research Lab",
        "victim_npc": "dr_byte",
        "required_evidence_count": 3,
        "story_intro": [
            "Alarm berbunyi di Cyber Research Lab! Dr. Byte melaporkan komputer risetnya mendadak lemot dan muncul jendela pop-up aneh.",
            "Seekor makhluk virus kartun jahil terlihat berkeliaran di sistem! Diduga ada program berbahaya menyusup setelah seseorang mengunduh file tak resmi.",
            "Periksa daftar program, temukan file malware-nya, dan tentukan langkah antivirus yang aman!",
        ],
        "evidence": [
            {
                "id": "c4_process_list",
                "name": "Proses Mencurigakan (95% CPU)",
                "description": "Task Manager menunjukkan 'free_game_crack.exe' berjalan diam-diam dan memakan 95% tenaga komputer.",
                "icon": ev_icon("ev_process_list.png"),
                "required": True,
                "case_title": "CASE 04: The Mysterious Virus",
            },
            {
                "id": "c4_trojan_file",
                "name": "Malware Trojan Tersamar",
                "description": "Program tersebut menyamar sebagai game gratis (Trojan) padahal menyebarkan virus ke folder lab.",
                "icon": ev_icon("ev_trojan_file.png"),
                "required": True,
                "case_title": "CASE 04: The Mysterious Virus",
            },
            {
                "id": "c4_virus_alert",
                "name": "Jejak Virus Cyber Bug",
                "description": "Pemeriksaan langsung pada terminal terinfeksi menunjukkan virus menggandakan file aneh di folder Downloads.",
                "icon": ev_icon("ev_virus_alert.png"),
                "required": True,
                "case_title": "CASE 04: The Mysterious Virus",
            },
            {
                "id": "c4_antivirus_shield",
                "name": "Protokol Karantina Antivirus",
                "description": "Langkah aman: putuskan jaringan sementara, lakukan Full Scan dengan Antivirus, lalu karantina & hapus malware.",
                "icon": ev_icon("ev_antivirus_shield.png"),
                "required": False,
                "case_title": "CASE 04: The Mysterious Virus",
            },
        ],
        "quiz": [
            {
                "type": "spot_suspicious",
                "question": "Dari daftar program di komputer Dr. Byte, manakah yang merupakan MALWARE?",
                "options": [
                    "notepad_notes.txt (1% CPU)",
                    "free_game_crack.exe (95% CPU)",
                    "science_calculator.app (2% CPU)",
                    "antivirus_shield.sys (4% CPU)",
                ],
                "answer": 1,
                "explanation": "'free_game_crack.exe' berasal dari sumber bajakan/tidak resmi dan menguras CPU secara tidak wajar—ciri khas malware Trojan!",
            },
            {
                "type": "ordering",
                "question": "Urutkan langkah aman menangani komputer yang terinfeksi virus!",
                "items": [
                    "Jalankan pemindaian penuh (Full Scan) Antivirus",
                    "Putuskan koneksi internet agar virus tidak menyebar",
                    "Karantina atau hapus file malware yang terdeteksi",
                ],
                "correct_order": [1, 0, 2],
                "explanation": "Putuskan koneksi terlebih dahulu untuk mencegah penyebaran atau pencurian data, lalu pindai dengan antivirus dan karantina/hapus malware!",
            },
            {
                "type": "multiple_choice",
                "question": "Apa fungsi utama program Antivirus?",
                "options": [
                    "Membuat file bajakan menjadi gratis",
                    "Mendeteksi, mencegah, dan menghapus virus atau malware",
                    "Menghapus seluruh foto kenangan secara otomatis",
                    "Mengganti warna layar menjadi gelap",
                ],
                "answer": 1,
                "explanation": "Antivirus bekerja seperti penjaga keamanan digital yang memindai file berbahaya, mengkarantina malware, dan melindungi sistem secara real-time.",
            },
        ],
        "conclusion": "Virus Cyber Bug berhasil dikarantina dan dibersihkan! Komputer Cyber Research Lab kembali sehat dan cepat!",
        "base_xp": 200,
        "base_coins": 110,
    },
    {
        "id": "case_05",
        "number": 5,
        "code": "CASE 05",
        "title": "The Secret Message",
        "subtitle": "Pesan Rahasia Biner!",
        "topic": "Bilangan Biner & Representasi Data",
        "location_id": "room_vault",
        "location_name": "Ruang Arsip Rahasia",
        "victim_npc": "agent_cipher",
        "required_evidence_count": 3,
        "story_intro": [
            "Kasus terakhir membawa kita ke Ruang Arsip Rahasia! Agen misterius bernama Agent Cipher meninggalkan sebuah pesan penting.",
            "Pesan itu tidak ditulis dengan huruf biasa, melainkan deretan angka 0 dan 1 yang disebut bilangan biner!",
            "Kumpulkan kartu biner, tabel konversi karakter, dan pecahkan pesan rahasia untuk menyelamatkan Cyber Town!",
        ],
        "evidence": [
            {
                "id": "c5_binary_note",
                "name": "Kartu Pesan Biner",
                "description": "Kartu bertuliskan kode biner 4 huruf: 01010011  01000001  01000110  01000101.",
                "icon": ev_icon("ev_binary_note.png"),
                "required": True,
                "case_title": "CASE 05: The Secret Message",
            },
            {
                "id": "c5_ascii_chart",
                "name": "Tabel Kode Biner-Huruf",
                "description": "Referensi ASCII: A=01000001, E=01000101, F=01000110, H=01001000, S=01010011.",
                "icon": ev_icon("ev_ascii_chart.png"),
                "required": True,
                "case_title": "CASE 05: The Secret Message",
            },
            {
                "id": "c5_secret_disk",
                "name": "Hasil Dekode Terminal Arsip",
                "description": "Pesan biner 01010011 01000001 01000110 01000101 berhasil diterjemahkan menjadi kata: 'SAFE'!",
                "icon": ev_icon("ev_secret_disk.png"),
                "required": True,
                "case_title": "CASE 05: The Secret Message",
            },
            {
                "id": "c5_cipher_key",
                "name": "Pengetahuan Bit dan Byte",
                "description": "Komputer menyimpan semua teks, gambar, dan suara sebagai bit (0 dan 1). 8 bit membentuk 1 byte (1 karakter).",
                "icon": ev_icon("ev_cipher_key.png"),
                "required": False,
                "case_title": "CASE 05: The Secret Message",
            },
        ],
        "quiz": [
            {
                "type": "code_decode",
                "question": "Pecahkan kode biner berikut menggunakan panduan: A=01000001, E=01000101, F=01000110, S=01010011",
                "prompt_code": "01010011   01000001   01000110   01000101",
                "answer_text": "SAFE",
                "options": ["SAFE", "HACK", "CODE", "LOCK"],
                "explanation": "01010011 = S, 01000001 = A, 01000110 = F, 01000101 = E. Digabungkan menjadi 'SAFE' (Cyber Town Aman)!",
            },
            {
                "type": "multiple_choice",
                "question": "Angka apa saja yang digunakan dalam sistem bilangan biner komputer?",
                "options": [
                    "0 sampai 9",
                    "Hanya 0 dan 1",
                    "Huruf A sampai Z",
                    "1 sampai 8",
                ],
                "answer": 1,
                "explanation": "Sistem biner (basis 2) hanya menggunakan dua angka: 0 (mati/off) dan 1 (nyala/on) yang menjadi dasar seluruh data komputer.",
            },
            {
                "type": "matching",
                "question": "Cocokkan istilah representasi data dengan artinya!",
                "pairs": [
                    {"Bit": "Satuan terkecil (0 atau 1)"},
                    {"Byte": "Kumpulan 8 bit"},
                    {"ASCII": "Standar kode huruf menjadi angka"},
                ],
                "explanation": "1 bit bernilai 0 atau 1; 8 bit membentuk 1 byte; dan standar ASCII memetakan setiap huruf/simbol ke kode biner tertentu.",
            },
        ],
        "conclusion": "Luar biasa! Pesan rahasia 'SAFE' adalah konfirmasi bahwa seluruh sistem Cyber Town kini terlindungi! Kamu layak menyandang gelar Master Digital Detective!",
        "base_xp": 250,
        "base_coins": 150,
    },
]


def get_case_by_id(case_id):
    for c in CASES:
        if c["id"] == case_id:
            return c
    return CASES[0]


def is_case_unlocked(case_number, completed_cases):
    if case_number == 1:
        return True
    prev_id = f"case_{case_number - 1:02d}"
    return prev_id in completed_cases
