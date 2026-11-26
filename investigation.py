"""
Interactive Investigation Panels for inspecting documents, emails, login history,
folders & file extensions, malware processes, and binary codes.
"""

import os
import pygame
from settings import (
    BASE_WIDTH, BASE_HEIGHT, IMAGES_DIR, get_font, load_image,
    COLOR_CREAM, COLOR_PASTEL_PINK, COLOR_PINK_DEEP, COLOR_PASTEL_PURPLE,
    COLOR_PURPLE_DEEP, COLOR_PASTEL_BLUE, COLOR_BLUE_DEEP, COLOR_PASTEL_MINT,
    COLOR_MINT_DEEP, COLOR_PASTEL_YELLOW, COLOR_CORAL, COLOR_TEXT_DARK,
    COLOR_TEXT_MUTED, COLOR_WHITE, COLOR_OUTLINE
)
from cases import get_case_by_id
from quiz import wrap_text


class InvestigationPanel:
    def __init__(self, progression, audio, particles, toasts):
        self.progression = progression
        self.audio = audio
        self.particles = particles
        self.toasts = toasts

        self.active = False
        self.mode = "document"
        self.case_id = "case_01"
        self.evidence_id = None
        self.payload = {}

        # Interactive states for specialized tools
        self.selected_log_idx = None
        self.email_inspected_flags = set()
        self.current_folder = "Documents"
        self.found_missing_file = False
        self.malware_scanned = False
        self.binary_decoded = False

    def open(self, obj_payload):
        self.active = True
        self.payload = obj_payload
        self.mode = obj_payload.get("mode", "document")
        self.case_id = obj_payload.get("case_id", "case_01")
        self.evidence_id = obj_payload.get("evidence_id")

        self.selected_log_idx = None
        self.email_inspected_flags = set()
        self.current_folder = "Documents"
        self.found_missing_file = False
        self.malware_scanned = False
        self.binary_decoded = False
        self.audio.play_sfx("click")

    def close(self):
        self.active = False
        self.audio.play_sfx("click")

    def _get_evidence_meta(self):
        case_data = get_case_by_id(self.case_id)
        for ev in case_data["evidence"]:
            if ev["id"] == self.evidence_id:
                return ev
        return None

    def _collect_current_evidence(self):
        if not self.evidence_id:
            return
        is_new = self.progression.record_evidence(self.case_id, self.evidence_id)
        ev = self._get_evidence_meta()
        if is_new and ev:
            self.audio.play_sfx("collect")
            self.particles.emit_burst(BASE_WIDTH // 2, BASE_HEIGHT - 120, (255, 224, 102), 24)
            self.toasts.push("Bukti Baru Disimpan!", ev["name"], COLOR_PASTEL_MINT)
        else:
            self.audio.play_sfx("click")
        self.active = False

    def handle_event(self, event, mouse_pos):
        if not self.active:
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.close()
            return
        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return

        panel = pygame.Rect(140, 74, 1000, 576)
        close_btn = pygame.Rect(panel.right - 52, panel.y + 14, 36, 36)
        collect_btn = pygame.Rect(panel.centerx - 170, panel.bottom - 68, 340, 48)

        if close_btn.collidepoint(mouse_pos):
            self.close()
            return

        if collect_btn.collidepoint(mouse_pos):
            self._collect_current_evidence()
            return

        # Tool-specific click interactions
        if self.mode == "login_inspector":
            for i in range(4):
                row_r = pygame.Rect(panel.x + 48, panel.y + 150 + i * 58, 904, 48)
                if row_r.collidepoint(mouse_pos):
                    self.selected_log_idx = i
                    self.audio.play_sfx("click")
                    return

        elif self.mode == "email_inspector":
            spots = [
                ("sender", pygame.Rect(panel.x + 56, panel.y + 132, 888, 44)),
                ("body", pygame.Rect(panel.x + 56, panel.y + 190, 888, 120)),
                ("link", pygame.Rect(panel.x + 56, panel.y + 324, 888, 56)),
            ]
            for tag, r in spots:
                if r.collidepoint(mouse_pos):
                    self.email_inspected_flags.add(tag)
                    self.audio.play_sfx("click")
                    return

        elif self.mode == "folder_explorer":
            folders = ["Documents", "Downloads", "Temp_Backup", "Recycle_Bin"]
            for i, fname in enumerate(folders):
                f_rect = pygame.Rect(panel.x + 48, panel.y + 145 + i * 56, 230, 46)
                if f_rect.collidepoint(mouse_pos):
                    self.current_folder = fname
                    if fname == "Temp_Backup":
                        self.found_missing_file = True
                    self.audio.play_sfx("click")
                    return

        elif self.mode == "malware_scanner":
            scan_btn = pygame.Rect(panel.x + 620, panel.y + 390, 290, 48)
            if scan_btn.collidepoint(mouse_pos):
                self.malware_scanned = True
                self.audio.play_sfx("correct")
                return

        elif self.mode == "binary_decoder":
            dec_btn = pygame.Rect(panel.centerx - 140, panel.y + 350, 280, 48)
            if dec_btn.collidepoint(mouse_pos):
                self.binary_decoded = True
                self.audio.play_sfx("correct")
                return

    def draw(self, surface, mouse_pos):
        if not self.active:
            return

        dim = pygame.Surface((BASE_WIDTH, BASE_HEIGHT), pygame.SRCALPHA)
        dim.fill((46, 36, 68, 175))
        surface.blit(dim, (0, 0))

        panel = pygame.Rect(140, 74, 1000, 576)
        pygame.draw.rect(surface, (108, 90, 140), panel.move(0, 6), border_radius=24)
        pygame.draw.rect(surface, COLOR_CREAM, panel, border_radius=24)
        pygame.draw.rect(surface, COLOR_OUTLINE, panel, width=3, border_radius=24)

        header = pygame.Rect(panel.x, panel.y, panel.w, 64)
        pygame.draw.rect(surface, COLOR_PASTEL_BLUE, header, border_top_left_radius=24, border_top_right_radius=24)
        pygame.draw.line(surface, COLOR_OUTLINE, (panel.x, header.bottom), (panel.right, header.bottom), 3)

        ev = self._get_evidence_meta()
        title_map = {
            "document": self.payload.get("doc_title", "Dokumen Investigasi"),
            "photo_evidence": self.payload.get("doc_title", "Foto Bukti Digital"),
            "login_inspector": "Pemeriksa Riwayat Login & Keamanan Akun",
            "email_inspector": "Pemeriksa Email Masuk (Anti-Phishing)",
            "folder_explorer": "Penjelajah Folder & Ekstensi File",
            "malware_scanner": "Pemindai Program & Antivirus Lab",
            "binary_decoder": "Terminal Dekoder Bilangan Biner",
        }
        surface.blit(get_font("cartoon", 24).render(title_map.get(self.mode, "Panel Investigasi"), True, COLOR_TEXT_DARK),
                     (panel.x + 26, panel.y + 17))

        close_btn = pygame.Rect(panel.right - 52, panel.y + 14, 36, 36)
        pygame.draw.rect(surface, COLOR_PASTEL_PINK, close_btn, border_radius=10)
        pygame.draw.rect(surface, COLOR_OUTLINE, close_btn, width=2, border_radius=10)
        xs = get_font("bold", 18).render("X", True, COLOR_TEXT_DARK)
        surface.blit(xs, xs.get_rect(center=close_btn.center))

        # Body content per mode
        if self.mode in ("document", "photo_evidence"):
            self._draw_doc_or_photo(surface, panel, ev)
        elif self.mode == "login_inspector":
            self._draw_login_inspector(surface, panel)
        elif self.mode == "email_inspector":
            self._draw_email_inspector(surface, panel)
        elif self.mode == "folder_explorer":
            self._draw_folder_explorer(surface, panel)
        elif self.mode == "malware_scanner":
            self._draw_malware_scanner(surface, panel)
        elif self.mode == "binary_decoder":
            self._draw_binary_decoder(surface, panel)

        # Collect evidence button
        already = self.evidence_id and self.progression.has_evidence(self.case_id, self.evidence_id)
        collect_btn = pygame.Rect(panel.centerx - 170, panel.bottom - 68, 340, 48)
        btn_col = COLOR_PASTEL_MINT if not already else COLOR_PASTEL_YELLOW
        pygame.draw.rect(surface, btn_col, collect_btn, border_radius=16)
        pygame.draw.rect(surface, COLOR_OUTLINE, collect_btn, width=3, border_radius=16)
        btxt = "Tutup (Sudah Ada di Notebook)" if already else "Simpan Bukti ke Notebook!"
        bs = get_font("bold", 18).render(btxt, True, COLOR_TEXT_DARK)
        surface.blit(bs, bs.get_rect(center=collect_btn.center))

    def _draw_doc_or_photo(self, surface, panel, ev):
        card = pygame.Rect(panel.x + 48, panel.y + 88, 904, 385)
        bg = COLOR_WHITE if self.mode == "document" else (240, 246, 255)
        pygame.draw.rect(surface, bg, card, border_radius=18)
        pygame.draw.rect(surface, COLOR_OUTLINE, card, width=2, border_radius=18)

        if ev:
            icon = load_image(ev["icon"], (88, 88))
            surface.blit(icon, (card.x + 28, card.y + 28))

        lines = self.payload.get("doc_lines", [])
        ty = card.y + 34
        for line in lines:
            for wline in (wrap_text(line, get_font("regular", 20), 730) if line else [""]):
                surface.blit(get_font("regular", 20).render(wline, True, COLOR_TEXT_DARK), (card.x + 138, ty))
                ty += 30

    def _draw_login_inspector(self, surface, panel):
        surface.blit(get_font("bold", 17).render("Klik baris riwayat login untuk menganalisis aktivitas mencurigakan:", True, COLOR_TEXT_MUTED),
                     (panel.x + 48, panel.y + 92))
        logs = [
            ("Kemarin 16:05 WIB", "Laptop Lily (Rumah)", "192.168.1.12", "Normal", False),
            ("Kemarin 19:40 WIB", "Tablet Lily (Rumah)", "192.168.1.15", "Normal", False),
            ("Hari Ini 02:14 WIB", "Perangkat Asing (Unknown OS)", "198.51.100.77", "MENCURIGAKAN!", True),
            ("Hari Ini 07:05 WIB", "Laptop Lily (Gagal Login)", "192.168.1.12", "Password Diubah", False),
        ]
        for i, (tm, dev, ip, status, bad) in enumerate(logs):
            r = pygame.Rect(panel.x + 48, panel.y + 150 + i * 58, 904, 48)
            sel = (self.selected_log_idx == i)
            bg = (255, 206, 218) if (bad and sel) else (COLOR_PASTEL_BLUE if sel else COLOR_WHITE)
            pygame.draw.rect(surface, bg, r, border_radius=12)
            pygame.draw.rect(surface, COLOR_OUTLINE, r, width=2, border_radius=12)
            txt = f"{tm}   |   {dev}   |   IP: {ip}   |   [{status}]"
            surface.blit(get_font("bold" if bad else "regular", 16).render(txt, True, COLOR_PINK_DEEP if bad else COLOR_TEXT_DARK),
                         (r.x + 18, r.y + 13))

        analysis_box = pygame.Rect(panel.x + 48, panel.y + 392, 904, 92)
        pygame.draw.rect(surface, COLOR_PASTEL_YELLOW, analysis_box, border_radius=14)
        pygame.draw.rect(surface, COLOR_OUTLINE, analysis_box, width=2, border_radius=14)
        if self.selected_log_idx == 2:
            msg = "TEMUAN KUAT! Login pukul 02:14 WIB dari IP asing 198.51.100.77 membuktikan akun Lily dibobol saat ia tidur!"
        elif self.selected_log_idx is not None:
            msg = "Aktivitas ini berasal dari perangkat Lily sendiri. Coba klik baris pukul 02:14 WIB untuk memeriksa IP asing!"
        else:
            msg = "Petunjuk: Perhatikan jam login yang tidak biasa dan alamat IP yang berbeda dari jaringan rumah Lily."
        ty = analysis_box.y + 18
        for line in wrap_text(msg, get_font("bold", 16), 860):
            surface.blit(get_font("bold", 16).render(line, True, COLOR_TEXT_DARK), (analysis_box.x + 20, ty))
            ty += 24

    def _draw_email_inspector(self, surface, panel):
        surface.blit(get_font("bold", 16).render("Klik bagian Pengirim, Isi Pesan, atau Tautan untuk mengecek tanda Phishing:", True, COLOR_TEXT_MUTED),
                     (panel.x + 48, panel.y + 88))
        # Sender
        s_rect = pygame.Rect(panel.x + 56, panel.y + 132, 888, 44)
        pygame.draw.rect(surface, (255, 212, 224) if "sender" in self.email_inspected_flags else COLOR_WHITE, s_rect, border_radius=12)
        pygame.draw.rect(surface, COLOR_OUTLINE, s_rect, width=2, border_radius=12)
        surface.blit(get_font("bold", 17).render("Dari: HadiahResmi <promo@cyb3r-pr1ze-win.xyz>", True, COLOR_TEXT_DARK), (s_rect.x + 16, s_rect.y + 10))

        # Body
        b_rect = pygame.Rect(panel.x + 56, panel.y + 190, 888, 120)
        pygame.draw.rect(surface, (255, 228, 184) if "body" in self.email_inspected_flags else COLOR_WHITE, b_rect, border_radius=12)
        pygame.draw.rect(surface, COLOR_OUTLINE, b_rect, width=2, border_radius=12)
        body_lines = [
            "Subjek: SELAMAT! ANDA MENANG 1000 KOIN CYBER!",
            "Halo Maya, Anda terpilih menang undian rahasia! Segera kirimkan PASSWORD",
            "dan data identitas Anda dalam 10 MENIT atau hadiah langsung hangus!",
        ]
        by = b_rect.y + 14
        for bl in body_lines:
            surface.blit(get_font("regular", 17).render(bl, True, COLOR_TEXT_DARK), (b_rect.x + 16, by))
            by += 32

        # Link
        l_rect = pygame.Rect(panel.x + 56, panel.y + 324, 888, 56)
        pygame.draw.rect(surface, (255, 212, 224) if "link" in self.email_inspected_flags else COLOR_PASTEL_BLUE, l_rect, border_radius=12)
        pygame.draw.rect(surface, COLOR_OUTLINE, l_rect, width=2, border_radius=12)
        surface.blit(get_font("bold", 17).render("Tautan: http://login-cybertown.fake-win.xyz/claim", True, COLOR_TEXT_DARK), (l_rect.x + 16, l_rect.y + 16))

        # Inspection verdict
        v_rect = pygame.Rect(panel.x + 56, panel.y + 394, 888, 92)
        pygame.draw.rect(surface, COLOR_PASTEL_YELLOW, v_rect, border_radius=14)
        pygame.draw.rect(surface, COLOR_OUTLINE, v_rect, width=2, border_radius=14)
        notes = []
        if "sender" in self.email_inspected_flags:
            notes.append("[!] Domain pengirim 'cyb3r-pr1ze-win.xyz' PALSU (bukan @cybertown.gov.id).")
        if "body" in self.email_inspected_flags:
            notes.append("[!] Bahasa mendesak 10 menit + meminta password adalah ciri khas penipuan.")
        if "link" in self.email_inspected_flags:
            notes.append("[!] Tautan mengarah ke situs palsu 'fake-win.xyz' yang berbahaya!")
        if not notes:
            notes.append("Klik ketiga kotak di atas untuk mengungkap seluruh tanda email phishing.")
        ny = v_rect.y + 12
        for n in notes[:3]:
            surface.blit(get_font("bold", 15).render(n, True, COLOR_TEXT_DARK), (v_rect.x + 16, ny))
            ny += 25

    def _draw_folder_explorer(self, surface, panel):
        surface.blit(get_font("bold", 16).render("Klik folder di sebelah kiri untuk mencari 'Tugas_Sains_Final.docx':", True, COLOR_TEXT_MUTED),
                     (panel.x + 48, panel.y + 92))
        folders = {
            "Documents": ["Catatan_Rapat.txt", "Foto_Kelas.png", "Jadwal_Kuliah.pdf"],
            "Downloads": ["installer_musik.exe", "Poster_Lomba.png"],
            "Temp_Backup": ["Semester_3 / Tugas_Sains_Final.docx  <-- DITEMUKAN!", "Draft_Sains.docx"],
            "Recycle_Bin": ["Draft_Lama.txt", "Screenshot_01.png"],
        }
        for i, fname in enumerate(folders.keys()):
            fr = pygame.Rect(panel.x + 48, panel.y + 145 + i * 56, 230, 46)
            active = (self.current_folder == fname)
            pygame.draw.rect(surface, COLOR_PASTEL_YELLOW if active else COLOR_WHITE, fr, border_radius=12)
            pygame.draw.rect(surface, COLOR_OUTLINE, fr, width=2, border_radius=12)
            surface.blit(get_font("bold", 16).render(f"[Folder] {fname}", True, COLOR_TEXT_DARK), (fr.x + 14, fr.y + 12))

        view = pygame.Rect(panel.x + 300, panel.y + 145, 652, 240)
        pygame.draw.rect(surface, COLOR_WHITE, view, border_radius=16)
        pygame.draw.rect(surface, COLOR_OUTLINE, view, width=2, border_radius=16)
        surface.blit(get_font("bold", 18).render(f"Isi Folder: {self.current_folder}/", True, COLOR_PURPLE_DEEP), (view.x + 20, view.y + 16))
        fy = view.y + 60
        for item in folders[self.current_folder]:
            highlight = "Tugas_Sains_Final.docx" in item
            col = COLOR_MINT_DEEP if highlight else COLOR_TEXT_DARK
            surface.blit(get_font("bold" if highlight else "regular", 17).render(f"• {item}", True, col), (view.x + 28, fy))
            fy += 42

        status = pygame.Rect(panel.x + 48, panel.y + 402, 904, 82)
        pygame.draw.rect(surface, COLOR_PASTEL_MINT if self.found_missing_file else COLOR_PASTEL_PURPLE, status, border_radius=14)
        pygame.draw.rect(surface, COLOR_OUTLINE, status, width=2, border_radius=14)
        msg = (
            "BERHASIL! File tugas '.docx' ditemukan aman di folder Temp_Backup/Semester_3/!"
            if self.found_missing_file
            else "Telusuri folder satu per satu untuk menemukan file '.docx' milik Leo."
        )
        surface.blit(get_font("bold", 17).render(msg, True, COLOR_TEXT_DARK), (status.x + 20, status.y + 28))

    def _draw_malware_scanner(self, surface, panel):
        surface.blit(get_font("bold", 16).render("Daftar program berjalan di Cyber Research Lab:", True, COLOR_TEXT_MUTED),
                     (panel.x + 48, panel.y + 92))
        procs = [
            ("lab_notes.txt", "1% CPU", "Aman (Dokumen Teks)", False),
            ("science_calc.app", "2% CPU", "Aman (Kalkulator Lab)", False),
            ("free_game_crack.exe", "95% CPU", "BAHAYA! Trojan Malware!", True),
            ("antivirus_shield.sys", "4% CPU", "Aman (Pelindung Sistem)", False),
        ]
        for i, (pname, cpu, desc, bad) in enumerate(procs):
            r = pygame.Rect(panel.x + 48, panel.y + 135 + i * 58, 550, 48)
            bg = (255, 206, 218) if (bad and self.malware_scanned) else COLOR_WHITE
            pygame.draw.rect(surface, bg, r, border_radius=12)
            pygame.draw.rect(surface, COLOR_OUTLINE, r, width=2, border_radius=12)
            surface.blit(get_font("bold" if bad else "regular", 15).render(f"{pname}  ({cpu})  -  {desc}", True, COLOR_TEXT_DARK),
                         (r.x + 14, r.y + 13))

        # Cute cartoon virus card
        vcard = pygame.Rect(panel.x + 620, panel.y + 135, 290, 238)
        pygame.draw.rect(surface, COLOR_PASTEL_PURPLE, vcard, border_radius=18)
        pygame.draw.rect(surface, COLOR_OUTLINE, vcard, width=2, border_radius=18)
        vimg = load_image(os.path.join(IMAGES_DIR, "objects", "virus_monster.png"), (120, 120))
        surface.blit(vimg, (vcard.centerx - 60, vcard.y + 20))
        st = "TERKARANTINA!" if self.malware_scanned else "CyberBug Terdeteksi!"
        surface.blit(get_font("bold", 18).render(st, True, COLOR_TEXT_DARK), (vcard.x + 48, vcard.y + 156))
        surface.blit(get_font("regular", 14).render("Sumber: free_game_crack.exe", True, COLOR_TEXT_DARK), (vcard.x + 42, vcard.y + 188))

        scan_btn = pygame.Rect(panel.x + 620, panel.y + 390, 290, 48)
        pygame.draw.rect(surface, COLOR_PASTEL_MINT if self.malware_scanned else COLOR_PASTEL_YELLOW, scan_btn, border_radius=14)
        pygame.draw.rect(surface, COLOR_OUTLINE, scan_btn, width=2, border_radius=14)
        st_lbl = "Pemindaian Selesai!" if self.malware_scanned else "Jalankan Antivirus Scan"
        ss = get_font("bold", 17).render(st_lbl, True, COLOR_TEXT_DARK)
        surface.blit(ss, ss.get_rect(center=scan_btn.center))

    def _draw_binary_decoder(self, surface, panel):
        surface.blit(get_font("bold", 17).render("Terjemahkan kode biner 8-bit Agent Cipher ke huruf ASCII:", True, COLOR_TEXT_MUTED),
                     (panel.x + 48, panel.y + 92))
        ref_box = pygame.Rect(panel.x + 48, panel.y + 132, 904, 72)
        pygame.draw.rect(surface, COLOR_WHITE, ref_box, border_radius=14)
        pygame.draw.rect(surface, COLOR_OUTLINE, ref_box, width=2, border_radius=14)
        surface.blit(get_font("mono", 18).render("Tabel:  S = 01010011   |   A = 01000001   |   F = 01000110   |   E = 01000101",
                                                True, COLOR_PURPLE_DEEP), (ref_box.x + 28, ref_box.y + 23))

        codes = [("01010011", "S"), ("01000001", "A"), ("01000110", "F"), ("01000101", "E")]
        for i, (bits, ch) in enumerate(codes):
            cbox = pygame.Rect(panel.x + 92 + i * 212, panel.y + 224, 186, 106)
            pygame.draw.rect(surface, COLOR_PASTEL_MINT if self.binary_decoded else (58, 48, 86), cbox, border_radius=16)
            pygame.draw.rect(surface, COLOR_OUTLINE, cbox, width=2, border_radius=16)
            bs = get_font("mono", 20).render(bits, True, COLOR_TEXT_DARK if self.binary_decoded else (158, 244, 206))
            surface.blit(bs, bs.get_rect(center=(cbox.centerx, cbox.y + 32)))
            res = ch if self.binary_decoded else "?"
            rs = get_font("cartoon", 34).render(res, True, COLOR_TEXT_DARK if self.binary_decoded else COLOR_PASTEL_YELLOW)
            surface.blit(rs, rs.get_rect(center=(cbox.centerx, cbox.y + 74)))

        dec_btn = pygame.Rect(panel.centerx - 140, panel.y + 350, 280, 48)
        pygame.draw.rect(surface, COLOR_PASTEL_MINT if self.binary_decoded else COLOR_PASTEL_YELLOW, dec_btn, border_radius=14)
        pygame.draw.rect(surface, COLOR_OUTLINE, dec_btn, width=2, border_radius=14)
        lbl = "Pesan Terungkap: SAFE!" if self.binary_decoded else "Dekode Pesan Biner!"
        ls = get_font("bold", 18).render(lbl, True, COLOR_TEXT_DARK)
        surface.blit(ls, ls.get_rect(center=dec_btn.center))

        note = "Setiap 8 angka biner (1 byte) mewakili 1 karakter huruf pada komputer!"
        surface.blit(get_font("bold", 16).render(note, True, COLOR_TEXT_MUTED), (panel.x + 195, panel.y + 422))
