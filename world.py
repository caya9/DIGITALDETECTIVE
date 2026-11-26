"""
2D World, Rooms, Camera, Interactable Objects, Collectibles, and Collision System
for Digital Detective: Mystery of Cyber Town.
"""

import math
import os
import pygame
from settings import (
    IMAGES_DIR, BASE_WIDTH, BASE_HEIGHT, load_image, get_font,
    COLOR_CREAM, COLOR_PASTEL_PINK, COLOR_PASTEL_PURPLE, COLOR_PASTEL_BLUE,
    COLOR_PASTEL_MINT, COLOR_PASTEL_YELLOW, COLOR_TEXT_DARK, COLOR_TEXT_MUTED,
    COLOR_OUTLINE, COLOR_WHITE
)
from npc import NPC
from cases import CASES, get_case_by_id, is_case_unlocked

OBJ_DIR = os.path.join(IMAGES_DIR, "objects")


def obj_img(filename, scale_to=None):
    return load_image(os.path.join(OBJ_DIR, filename), scale_to)


class WorldObject:
    def __init__(
        self, obj_id, x, y, image_name, label,
        action_type="inspect", payload=None,
        solid=True, scale_to=None, evidence_id=None, glow_color=None
    ):
        self.obj_id = obj_id
        self.x = float(x)
        self.y = float(y)
        self.image = obj_img(image_name, scale_to)
        self.w, self.h = self.image.get_size()
        self.label = label
        self.action_type = action_type  # "inspect", "door", "solve_board", "decor"
        self.payload = payload or {}
        self.solid = solid
        self.evidence_id = evidence_id
        self.glow_color = glow_color

        # Collision footprint covers bottom half of object for pleasant 2.5D overlap
        self.collider = pygame.Rect(
            int(self.x - self.w * 0.42),
            int(self.y + self.h * 0.08),
            int(self.w * 0.84),
            int(self.h * 0.36),
        )

    def get_center(self):
        return (self.x, self.y + self.h * 0.1)

    def draw(self, surface, cam_x, cam_y, collected_ids=None, time_acc=0.0):
        dx = int(self.x - self.w // 2 - cam_x)
        dy = int(self.y - self.h // 2 - cam_y)

        # Subtle highlight pulse on uncollected evidence objects
        if self.evidence_id and collected_ids is not None and self.evidence_id not in collected_ids:
            pulse = 0.5 + 0.5 * math.sin(time_acc * 4.0)
            ring_r = int(max(self.w, self.h) * 0.52 + pulse * 5)
            ring_surf = pygame.Surface((ring_r * 2 + 8, ring_r * 2 + 8), pygame.SRCALPHA)
            pygame.draw.circle(ring_surf, (255, 224, 112, 95), (ring_r + 4, ring_r + 4), ring_r, 4)
            surface.blit(ring_surf, (int(self.x - cam_x) - ring_r - 4, int(self.y - cam_y) - ring_r - 4))

        surface.blit(self.image, (dx, dy))

        # Checkmark badge if evidence already collected
        if self.evidence_id and collected_ids is not None and self.evidence_id in collected_ids:
            bx = dx + self.w - 14
            by = dy + 10
            pygame.draw.circle(surface, COLOR_PASTEL_MINT, (bx, by), 12)
            pygame.draw.circle(surface, COLOR_OUTLINE, (bx, by), 12, 2)
            ck = get_font("bold", 14).render("OK", True, COLOR_TEXT_DARK)
            surface.blit(ck, ck.get_rect(center=(bx, by)))


class Collectible:
    def __init__(self, cid, kind, x, y):
        self.cid = cid
        self.kind = kind  # "coin" or "star"
        self.x = float(x)
        self.y = float(y)
        self.collected = False
        self.image = obj_img("coin.png" if kind == "coin" else "star.png", (38, 38))

    def draw(self, surface, cam_x, cam_y, time_acc=0.0):
        if self.collected:
            return
        bob = math.sin(time_acc * 4.0 + self.x * 0.02) * 5
        dx = int(self.x - 19 - cam_x)
        dy = int(self.y - 19 - cam_y + bob)
        surface.blit(self.image, (dx, dy))


class World:
    def __init__(self, progression):
        self.progression = progression
        self.map_id = "cyber_town"
        self.active_case_id = "case_01"
        self.width = 1640
        self.height = 1040
        self.bounds = pygame.Rect(36, 92, self.width - 72, self.height - 128)
        self.objects = []
        self.npcs = []
        self.collectibles = []
        self.collected_world_pickups = set()
        self.cam_x = 0.0
        self.cam_y = 0.0
        self.nearest_target = None  # ("object", WorldObject) or ("npc", NPC)
        self.theme_bg = (242, 234, 248)
        self.floor_accent = (228, 218, 240)

    def load_location(self, location_id, case_id=None, spawn_pos=None):
        self.map_id = location_id
        if case_id:
            self.active_case_id = case_id
        self.objects = []
        self.npcs = []
        self.collectibles = []
        self.nearest_target = None

        if location_id == "cyber_town":
            self._build_cyber_town()
            default_spawn = (820, 620)
        elif location_id == "room_lily":
            self._build_room_lily()
            default_spawn = (820, 790)
        elif location_id == "room_post":
            self._build_room_post()
            default_spawn = (820, 790)
        elif location_id == "room_lab_leo":
            self._build_room_leo()
            default_spawn = (820, 790)
        elif location_id == "room_research":
            self._build_room_research()
            default_spawn = (820, 790)
        elif location_id == "room_vault":
            self._build_room_vault()
            default_spawn = (820, 790)
        else:
            self._build_cyber_town()
            default_spawn = (820, 620)

        return spawn_pos or default_spawn

    def _add_pickup(self, pid, kind, x, y):
        if pid not in self.collected_world_pickups:
            self.collectibles.append(Collectible(pid, kind, x, y))

    def _build_cyber_town(self):
        self.width, self.height = 1680, 1080
        self.bounds = pygame.Rect(40, 120, self.width - 80, self.height - 160)
        self.theme_bg = (232, 242, 252)
        self.floor_accent = (212, 228, 246)

        completed = self.progression.data.get("completed_cases", [])

        # Central Digital Detective Agency HQ
        self.objects.append(WorldObject("hq", 820, 260, "building_agency.png", "Digital Detective Agency", "decor"))
        self.objects.append(WorldObject("hq_board", 970, 320, "evidence_board.png", "Papan Kasus Agensi", "open_case_map"))

        # Case 1..5 Doors / Buildings across Cyber Town Plaza
        case_spots = [
            ("case_01", 280, 310, "building_house.png", "Kamar Belajar Lily (Kasus 1)", "room_lily"),
            ("case_02", 520, 780, "building_cafe.png", "Cyber Post & Cafe (Kasus 2)", "room_post"),
            ("case_03", 1360, 310, "building_lab.png", "Lab Komputer Kampus (Kasus 3)", "room_lab_leo"),
            ("case_04", 1160, 780, "building_lab.png", "Cyber Research Lab (Kasus 4)", "room_research"),
            ("case_05", 820, 860, "server_terminal.png", "Ruang Arsip Rahasia (Kasus 5)", "room_vault"),
        ]
        for cid, bx, by, bimg, blabel, loc in case_spots:
            c_data = get_case_by_id(cid)
            unlocked = is_case_unlocked(c_data["number"], completed)
            if bimg != "server_terminal.png":
                self.objects.append(WorldObject(f"b_{cid}", bx, by - 40, bimg, blabel, "decor"))
                door_y = by + 65
            else:
                door_y = by
            door_lbl = f"Masuk: {c_data['code']} - {c_data['title']}" if unlocked else f"Terkunci (Selesaikan Kasus {c_data['number'] - 1})"
            self.objects.append(WorldObject(
                f"door_{cid}", bx, door_y, "door_portal.png", door_lbl,
                action_type="door", payload={"target": loc, "case_id": cid, "unlocked": unlocked}
            ))

        # Town decor
        for idx, (px, py) in enumerate([(150, 520), (420, 350), (1200, 360), (1500, 540), (690, 340), (960, 620)]):
            self.objects.append(WorldObject(f"plant_{idx}", px, py, "plant.png", "Tanaman Kota", "decor"))

        self.npcs.append(NPC("chief_nova", 730, 410, [
            "Selamat datang di Digital Detective Agency, Agen! Cyber Town sedang menghadapi 5 misteri digital.",
            "Berjalanlah di sekitar Cyber Town menggunakan WASD/Panah dan dekati pintu gedung untuk masuk ke lokasi kasus (tekan E).",
            "Tekan [N] kapan saja untuk membuka Detective Notebook dan melihat semua bukti yang sudah kamu kumpulkan!",
        ]))

        self._add_pickup("town_c1", "coin", 360, 540)
        self._add_pickup("town_c2", "coin", 1280, 540)
        self._add_pickup("town_s1", "star", 820, 490)

    def _build_room_base(self, bg_col, accent_col):
        self.width, self.height = 1520, 980
        self.bounds = pygame.Rect(54, 120, self.width - 108, self.height - 170)
        self.theme_bg = bg_col
        self.floor_accent = accent_col
        # Exit door back to Cyber Town
        self.objects.append(WorldObject(
            "exit_town", 760, 865, "door_portal.png", "Keluar ke Cyber Town Plaza",
            action_type="door", payload={"target": "cyber_town", "unlocked": True}
        ))
        # Plants
        self.objects.append(WorldObject("p_l", 120, 190, "plant.png", "Tanaman Hias", "decor"))
        self.objects.append(WorldObject("p_r", 1400, 190, "plant.png", "Tanaman Hias", "decor"))

    def _build_room_lily(self):
        self._build_room_base((255, 240, 245), (246, 224, 234))
        self.npcs.append(NPC("lily", 420, 340, [
            "Tolong aku, Detektif! Akun portal belajarku tiba-tiba tidak bisa dibuka pagi ini.",
            "Aku rasa password-ku diubah seseorang tadi malam. Coba periksa Komputer Desktop, Meja Catatanku, dan Laptop di ruangan ini!",
        ]))
        self.objects.append(WorldObject(
            "c1_pc", 340, 220, "desktop_pc.png", "Periksa Riwayat Login Komputer",
            action_type="inspect", evidence_id="c1_login_log",
            payload={"mode": "login_inspector", "case_id": "case_01", "evidence_id": "c1_login_log"}
        ))
        self.objects.append(WorldObject(
            "c1_desk", 760, 250, "desk.png", "Periksa Meja & Catatan Password",
            action_type="inspect", evidence_id="c1_weak_pass",
            payload={"mode": "document", "case_id": "case_01", "evidence_id": "c1_weak_pass",
                     "doc_title": "Sticky Note di Meja Lily",
                     "doc_lines": [
                         "Catatan Pengingat Akun Sekolah:",
                         "Username : lily_cybertown",
                         "Password : lily1234",
                         "",
                         "ANALISIS DETEKTIF:",
                         "- Panjang hanya 8 karakter dan memakai nama sendiri + angka berurutan!",
                         "- Password seperti ini bisa ditebak dalam hitungan detik.",
                     ]}
        ))
        self.objects.append(WorldObject(
            "c1_laptop", 1180, 250, "laptop.png", "Periksa Pesan di Laptop Lily",
            action_type="inspect", evidence_id="c1_unknown_ip",
            payload={"mode": "photo_evidence", "case_id": "case_01", "evidence_id": "c1_unknown_ip",
                     "doc_title": "Tangkapan Layar Pesan Semalam",
                     "doc_lines": [
                         "Pesan Masuk dari 'Admin_Help_09':",
                         "'Akunmu akan dihapus! Klik reset-akun-lily.xyz dan ketik password lamamu!'",
                         "",
                         "TEMUAN:",
                         "Lily sempat mengklik tautan palsu itu kemarin malam pukul 21:30 WIB.",
                         "Tak lama kemudian, perangkat asing (IP 198.51.100.77) masuk pukul 02:14 WIB!",
                     ]}
        ))
        self.objects.append(WorldObject(
            "c1_board", 1220, 560, "evidence_board.png", "Papan Panduan Keamanan Akun (2FA)",
            action_type="inspect", evidence_id="c1_2fa_note",
            payload={"mode": "document", "case_id": "case_01", "evidence_id": "c1_2fa_note",
                     "doc_title": "Poster Tips Keamanan Akun Digital",
                     "doc_lines": [
                         "1. Buat Password Kuat (>= 12 karakter: huruf besar, kecil, angka, simbol).",
                         "2. Jangan pernah gunakan tanggal lahir atau '1234'.",
                         "3. Aktifkan Autentikasi Dua Faktor (2FA) untuk lapisan kode OTP.",
                         "4. Jika diretas: logout semua sesi asing, ganti password, lalu aktifkan 2FA!",
                     ]}
        ))
        self.objects.append(WorldObject(
            "c1_solve", 290, 580, "server_terminal.png", "Selesaikan Kasus 01 (Lapor Solusi)",
            action_type="solve_case", payload={"case_id": "case_01"}
        ))
        self._add_pickup("r1_c1", "coin", 560, 520)
        self._add_pickup("r1_s1", "star", 980, 480)

    def _build_room_post(self):
        self._build_room_base((240, 246, 255), (222, 232, 248))
        self.npcs.append(NPC("maya", 410, 350, [
            "Detektif! Aku baru menerima email hadiah 1000 koin! Rasanya terlalu indah untuk jadi kenyataan...",
            "Bantu aku memeriksa amplop pesan, kotak masuk email di PC, dan tautan di laptop sebelum aku membalasnya!",
        ]))
        self.objects.append(WorldObject(
            "c2_pc", 360, 220, "desktop_pc.png", "Periksa Kotak Masuk Email",
            action_type="inspect", evidence_id="c2_fake_sender",
            payload={"mode": "email_inspector", "case_id": "case_02", "evidence_id": "c2_fake_sender"}
        ))
        self.objects.append(WorldObject(
            "c2_mail", 760, 260, "email_envelope.png", "Baca Isi Surat Hadiah",
            action_type="inspect", evidence_id="c2_scam_text",
            payload={"mode": "document", "case_id": "case_02", "evidence_id": "c2_scam_text",
                     "doc_title": "Salinan Isi Email Hadiah",
                     "doc_lines": [
                         "Subjek: [DARURAT] SELAMAT MENANG 1000 KOIN!!",
                         "",
                         "'Halo Warga! Anda menang undian rahasia! Balas segera dengan",
                         "PASSWORD & NOMOR IDENTITAS dalam 10 MENIT atau hadiah HANGUS!'",
                         "",
                         "CIRI PENIPUAN: Memaksa buru-buru (urgensi palsu) dan meminta data rahasia!",
                     ]}
        ))
        self.objects.append(WorldObject(
            "c2_laptop", 1160, 240, "laptop.png", "Periksa Alamat Tautan (URL)",
            action_type="inspect", evidence_id="c2_phish_link",
            payload={"mode": "photo_evidence", "case_id": "case_02", "evidence_id": "c2_phish_link",
                     "doc_title": "Pratinjau Tautan Berbahaya",
                     "doc_lines": [
                         "Teks tombol di email: [ KLAIM HADIAH RESMI ]",
                         "Alamat URL asli saat diarahkan kursor:",
                         "-> http://login-cybertown.fake-win.xyz/claim",
                         "",
                         "PERINGATAN: Situs resmi Cyber Town selalu memakai 'https://cybertown.gov.id'!",
                     ]}
        ))
        self.objects.append(WorldObject(
            "c2_board", 1220, 560, "evidence_board.png", "Papan Edukasi Anti-Phishing",
            action_type="inspect", evidence_id="c2_prize_banner",
            payload={"mode": "document", "case_id": "case_02", "evidence_id": "c2_prize_banner",
                     "doc_title": "Mengenal Phishing & Spam",
                     "doc_lines": [
                         "- Phishing adalah upaya menipu korban agar menyerahkan data sensitif.",
                         "- Cek domain pengirim dengan teliti (waspadai huruf diganti angka: cyb3r).",
                         "- Jangan klik tautan mencurigakan atau mengunduh lampiran tak dikenal.",
                     ]}
        ))
        self.objects.append(WorldObject(
            "c2_solve", 290, 580, "server_terminal.png", "Selesaikan Kasus 02 (Lapor Solusi)",
            action_type="solve_case", payload={"case_id": "case_02"}
        ))
        self._add_pickup("r2_c1", "coin", 640, 520)
        self._add_pickup("r2_s1", "star", 940, 540)

    def _build_room_leo(self):
        self._build_room_base((246, 242, 255), (230, 224, 246))
        self.npcs.append(NPC("leo_student", 410, 350, [
            "Aduh! File 'Tugas_Sains_Final.docx' milikku menghilang dari Desktop!",
            "Kemarin aku sempat merapikan folder dan memindahkan beberapa file. Ayo cek Lemari Folder dan Komputer Lab!",
        ]))
        self.objects.append(WorldObject(
            "c3_cabinet", 330, 230, "folder_cabinet.png", "Periksa Struktur Folder Leo",
            action_type="inspect", evidence_id="c3_folder_tree",
            payload={"mode": "folder_explorer", "case_id": "case_03", "evidence_id": "c3_folder_tree", "mode_variant": "tree"}
        ))
        self.objects.append(WorldObject(
            "c3_pc", 760, 230, "desktop_pc.png", "Cari File di Explorer Komputer",
            action_type="inspect", evidence_id="c3_search_clue",
            payload={"mode": "folder_explorer", "case_id": "case_03", "evidence_id": "c3_search_clue", "mode_variant": "search"}
        ))
        self.objects.append(WorldObject(
            "c3_desk", 1180, 260, "desk.png", "Periksa Catatan Ekstensi File",
            action_type="inspect", evidence_id="c3_file_ext",
            payload={"mode": "document", "case_id": "case_03", "evidence_id": "c3_file_ext",
                     "doc_title": "Panduan Ekstensi File Komputer",
                     "doc_lines": [
                         "Setiap file punya ekstensi (akhiran setelah tanda titik):",
                         "1. .docx / .pdf -> Dokumen tulisan & laporan tugas",
                         "2. .png / .jpg  -> File gambar atau foto",
                         "3. .exe         -> File program aplikasi (hati-hati jika dari sumber asing!)",
                     ]}
        ))
        self.objects.append(WorldObject(
            "c3_board", 1220, 560, "evidence_board.png", "Papan Tips Manajemen File",
            action_type="inspect", evidence_id="c3_recycle_bin",
            payload={"mode": "document", "case_id": "case_03", "evidence_id": "c3_recycle_bin",
                     "doc_title": "Tips Manajemen Data & Backup",
                     "doc_lines": [
                         "- Kelompokkan file dalam folder rapi (misal: Kuliah / Semester_3).",
                         "- Gunakan nama file yang jelas seperti 'Tugas_Sains_Final.docx'.",
                         "- Selalu buat salinan cadangan (backup) di cloud atau drive terpisah!",
                     ]}
        ))
        self.objects.append(WorldObject(
            "c3_solve", 290, 580, "server_terminal.png", "Selesaikan Kasus 03 (Lapor Solusi)",
            action_type="solve_case", payload={"case_id": "case_03"}
        ))
        self._add_pickup("r3_c1", "coin", 560, 560)
        self._add_pickup("r3_s1", "star", 960, 470)

    def _build_room_research(self):
        self._build_room_base((238, 250, 246), (218, 238, 232))
        self.npcs.append(NPC("dr_byte", 400, 350, [
            "Gawat, Detektif! Komputer riset di lab mendadak sangat lambat dan memunculkan makhluk virus ungu!",
            "Periksa Task Manager di Terminal Server, Desktop PC, dan tangkap jejak virusnya agar kita bisa melakukan karantina!",
        ]))
        self.objects.append(WorldObject(
            "c4_term", 340, 220, "server_terminal.png", "Periksa Daftar Program (Task Manager)",
            action_type="inspect", evidence_id="c4_process_list",
            payload={"mode": "malware_scanner", "case_id": "case_04", "evidence_id": "c4_process_list"}
        ))
        self.objects.append(WorldObject(
            "c4_pc", 760, 230, "desktop_pc.png", "Periksa File Unduhan Trojan",
            action_type="inspect", evidence_id="c4_trojan_file",
            payload={"mode": "photo_evidence", "case_id": "case_04", "evidence_id": "c4_trojan_file",
                     "doc_title": "Riwayat Unduhan Mencurigakan",
                     "doc_lines": [
                         "File diunduh: 'free_game_crack.exe' (dari situs tak resmi)",
                         "Jenis Malware: TROJAN",
                         "",
                         "ANALISIS:",
                         "Trojan menyamar sebagai aplikasi atau game gratis yang menarik,",
                         "lalu diam-diam menjalankan virus ketika dibuka!",
                     ]}
        ))
        self.objects.append(WorldObject(
            "c4_virus", 1140, 260, "virus_monster.png", "Periksa Jejak Cyber Virus Bug",
            action_type="inspect", evidence_id="c4_virus_alert",
            payload={"mode": "photo_evidence", "case_id": "case_04", "evidence_id": "c4_virus_alert",
                     "doc_title": "Analisis Perilaku Virus Lab",
                     "doc_lines": [
                         "Makhluk Virus 'CyberBug.v1' ditemukan menggandakan file sampah",
                         "dan memakan 95% kapasitas CPU komputer Dr. Byte!",
                         "",
                         "Solusi aman: Jangan panik, jangan jalankan file aneh lagi,",
                         "dan bersihkan memakai Antivirus resmi.",
                     ]}
        ))
        self.objects.append(WorldObject(
            "c4_board", 1220, 560, "evidence_board.png", "Protokol Penanganan Virus",
            action_type="inspect", evidence_id="c4_antivirus_shield",
            payload={"mode": "document", "case_id": "case_04", "evidence_id": "c4_antivirus_shield",
                     "doc_title": "Langkah Aman Menghadapi Malware",
                     "doc_lines": [
                         "1. Putuskan koneksi internet sementara agar virus tidak menyebar.",
                         "2. Jalankan Full Scan menggunakan Antivirus tepercaya.",
                         "3. Karantina atau hapus file berbahaya yang terdeteksi.",
                         "4. Hindari mengunduh aplikasi bajakan atau crack.",
                     ]}
        ))
        self.objects.append(WorldObject(
            "c4_solve", 290, 580, "server_terminal.png", "Selesaikan Kasus 04 (Lapor Solusi)",
            action_type="solve_case", payload={"case_id": "case_04"}
        ))
        self._add_pickup("r4_c1", "coin", 560, 510)
        self._add_pickup("r4_s1", "star", 940, 520)

    def _build_room_vault(self):
        self._build_room_base((244, 238, 255), (226, 216, 248))
        self.npcs.append(NPC("agent_cipher", 410, 350, [
            "Selamat datang di Ruang Arsip Rahasia, Detektif Muda.",
            "Aku menyembunyikan pesan keamanan Cyber Town dalam kode biner (0 dan 1). Periksa meja, papan ASCII, dan Terminal Dekoder!",
        ]))
        self.objects.append(WorldObject(
            "c5_desk", 350, 230, "desk.png", "Baca Kartu Pesan Biner",
            action_type="inspect", evidence_id="c5_binary_note",
            payload={"mode": "document", "case_id": "case_05", "evidence_id": "c5_binary_note",
                     "doc_title": "Kartu Kode Biner Agent Cipher",
                     "doc_lines": [
                         "Pesan Rahasia Cyber Town (4 Huruf):",
                         "",
                         "01010011   01000001   01000110   01000101",
                         "",
                         "Gunakan Tabel Konversi Biner-Huruf dan Terminal Dekoder",
                         "untuk mengungkap arti pesan rahasia ini!",
                     ]}
        ))
        self.objects.append(WorldObject(
            "c5_board", 760, 220, "evidence_board.png", "Periksa Tabel Biner-Huruf (ASCII)",
            action_type="inspect", evidence_id="c5_ascii_chart",
            payload={"mode": "photo_evidence", "case_id": "case_05", "evidence_id": "c5_ascii_chart",
                     "doc_title": "Tabel Referensi Biner ASCII (8-Bit)",
                     "doc_lines": [
                         "A = 01000001      E = 01000101",
                         "F = 01000110      H = 01001000",
                         "L = 01001100      O = 01001111",
                         "P = 01010000      S = 01010011",
                     ]}
        ))
        self.objects.append(WorldObject(
            "c5_term", 1180, 230, "server_terminal.png", "Buka Terminal Dekoder Biner",
            action_type="inspect", evidence_id="c5_secret_disk",
            payload={"mode": "binary_decoder", "case_id": "case_05", "evidence_id": "c5_secret_disk"}
        ))
        self.objects.append(WorldObject(
            "c5_laptop", 1200, 560, "laptop.png", "Pelajari Bit, Byte & Representasi Data",
            action_type="inspect", evidence_id="c5_cipher_key",
            payload={"mode": "document", "case_id": "case_05", "evidence_id": "c5_cipher_key",
                     "doc_title": "Bagaimana Komputer Membaca Data?",
                     "doc_lines": [
                         "- Komputer hanya mengenal dua sinyal listrik: 0 (Off) dan 1 (On).",
                         "- Satu angka 0 atau 1 disebut 1 Bit.",
                         "- Gabungan 8 Bit disebut 1 Byte, yang mewakili 1 karakter huruf/simbol.",
                     ]}
        ))
        self.objects.append(WorldObject(
            "c5_solve", 290, 580, "server_terminal.png", "Selesaikan Kasus 05 (Lapor Solusi)",
            action_type="solve_case", payload={"case_id": "case_05"}
        ))
        self._add_pickup("r5_c1", "coin", 560, 500)
        self._add_pickup("r5_s1", "star", 940, 510)

    def get_colliders(self):
        cols = [obj.collider for obj in self.objects if obj.solid]
        cols.extend(n.collider for n in self.npcs)
        return cols

    def update(self, dt, player, particles=None, audio=None):
        for n in self.npcs:
            n.update(dt)

        # Pick up coins/stars automatically on touch
        px, py = player.get_center()
        for col in self.collectibles:
            if not col.collected:
                dist = math.hypot(px - col.x, py - col.y)
                if dist < 44:
                    col.collected = True
                    self.collected_world_pickups.add(col.cid)
                    if col.kind == "coin":
                        self.progression.data["coins"] = self.progression.data.get("coins", 0) + 15
                    else:
                        self.progression.data["stars"] = self.progression.data.get("stars", 0) + 1
                        self.progression.data["xp"] = self.progression.data.get("xp", 0) + 20
                    self.progression.save_system.save()
                    if audio:
                        audio.play_sfx("collect")
                    if particles:
                        particles.emit_burst(col.x - self.cam_x, col.y - self.cam_y, (255, 224, 102), 14)

        # Find nearest interactable object or NPC within interaction radius
        best_dist = 96.0
        best = None
        for npc in self.npcs:
            nx, ny = npc.get_center()
            d = math.hypot(px - nx, py - ny)
            if d < best_dist:
                best_dist = d
                best = ("npc", npc)
        for obj in self.objects:
            if obj.action_type == "decor":
                continue
            ox, oy = obj.get_center()
            d = math.hypot(px - ox, py - oy)
            if d < best_dist:
                best_dist = d
                best = ("object", obj)
        self.nearest_target = best

        # Smooth camera follow clamped to world bounds
        target_cx = player.x - BASE_WIDTH / 2
        target_cy = player.y - BASE_HEIGHT / 2
        target_cx = max(0.0, min(float(self.width - BASE_WIDTH), target_cx))
        target_cy = max(0.0, min(float(self.height - BASE_HEIGHT), target_cy))
        self.cam_x += (target_cx - self.cam_x) * min(1.0, dt * 8.0)
        self.cam_y += (target_cy - self.cam_y) * min(1.0, dt * 8.0)

    def draw(self, surface, player, time_acc=0.0):
        # Floor tiles
        surface.fill(self.theme_bg)
        tile = 64
        start_x = -(int(self.cam_x) % tile)
        start_y = -(int(self.cam_y) % tile)
        for gx in range(start_x - tile, BASE_WIDTH + tile, tile):
            for gy in range(start_y - tile, BASE_HEIGHT + tile, tile):
                wx = gx + int(self.cam_x)
                wy = gy + int(self.cam_y)
                if ((wx // tile) + (wy // tile)) % 2 == 0:
                    pygame.draw.rect(surface, self.floor_accent, (gx, gy, tile, tile))

        # Top decorative wall strip
        wall_h = int(115 - self.cam_y)
        if wall_h > 0:
            wall_col = (212, 198, 238) if self.map_id != "cyber_town" else (188, 218, 248)
            pygame.draw.rect(surface, wall_col, (0, 0, BASE_WIDTH, wall_h))
            pygame.draw.line(surface, COLOR_OUTLINE, (0, wall_h), (BASE_WIDTH, wall_h), 3)

        # Center rug in rooms
        if self.map_id != "cyber_town":
            rug = pygame.Rect(int(480 - self.cam_x), int(410 - self.cam_y), 560, 290)
            pygame.draw.rect(surface, COLOR_CREAM, rug, border_radius=28)
            pygame.draw.rect(surface, COLOR_PASTEL_PINK, rug.inflate(-16, -16), width=5, border_radius=22)
            pygame.draw.rect(surface, COLOR_OUTLINE, rug, width=2, border_radius=28)
        else:
            # Plaza pathway cross in Cyber Town
            road_h = pygame.Rect(int(180 - self.cam_x), int(530 - self.cam_y), 1320, 120)
            road_v = pygame.Rect(int(760 - self.cam_x), int(340 - self.cam_y), 120, 520)
            pygame.draw.rect(surface, COLOR_CREAM, road_h, border_radius=24)
            pygame.draw.rect(surface, COLOR_CREAM, road_v, border_radius=24)

        # Draw collectibles
        for col in self.collectibles:
            col.draw(surface, self.cam_x, self.cam_y, time_acc)

        # Depth-sort objects, NPCs, and Player by Y coordinate
        collected_ids = set(self.progression.get_case_evidence_ids(self.active_case_id))
        drawables = []
        for obj in self.objects:
            drawables.append((obj.y + obj.h * 0.3, "obj", obj))
        for npc in self.npcs:
            drawables.append((npc.y + 38, "npc", npc))
        drawables.append((player.y + 38, "player", player))
        drawables.sort(key=lambda item: item[0])

        for _, kind, item in drawables:
            if kind == "obj":
                item.draw(surface, self.cam_x, self.cam_y, collected_ids, time_acc)
            elif kind == "npc":
                item.draw(surface, self.cam_x, self.cam_y, time_acc)
            else:
                item.draw(surface, self.cam_x, self.cam_y)

        # Draw floating "[E] ..." interaction prompt on nearest target
        if self.nearest_target:
            kind, target = self.nearest_target
            tx, ty = target.get_center()
            sx = int(tx - self.cam_x)
            sy = int(ty - 66 - self.cam_y + math.sin(time_acc * 5.0) * 3)
            label = f"[E] Bicara: {target.name}" if kind == "npc" else f"[E] {target.label}"
            f_prompt = get_font("bold", 15)
            txt_surf = f_prompt.render(label, True, COLOR_TEXT_DARK)
            pill = txt_surf.get_rect(center=(sx, sy)).inflate(22, 12)
            pill.clamp_ip(pygame.Rect(16, 76, BASE_WIDTH - 32, BASE_HEIGHT - 96))
            pygame.draw.rect(surface, COLOR_PASTEL_YELLOW, pill, border_radius=12)
            pygame.draw.rect(surface, COLOR_OUTLINE, pill, width=2, border_radius=12)
            surface.blit(txt_surf, txt_surf.get_rect(center=pill.center))
