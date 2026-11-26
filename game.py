"""
Main Game State Machine and Screen Renderer for Digital Detective: Mystery of Cyber Town.
Coordinates Main Menu, Character Select, Case Select, Exploration, Investigation,
Notebook, Quizzes, Rewards, Settings, Pause, How To Play, and About screens.
"""

import math
import os
import sys
import time
import pygame

from settings import (
    BASE_WIDTH, BASE_HEIGHT, FPS, GAME_TITLE, AVAILABLE_RESOLUTIONS,
    IMAGES_DIR, CHARACTERS, get_font, load_image, get_character_by_id,
    COLOR_CREAM, COLOR_PASTEL_PINK, COLOR_PINK_DEEP, COLOR_PASTEL_PURPLE,
    COLOR_PURPLE_DEEP, COLOR_PASTEL_BLUE, COLOR_BLUE_DEEP, COLOR_PASTEL_MINT,
    COLOR_MINT_DEEP, COLOR_PASTEL_YELLOW, COLOR_GOLD, COLOR_CORAL,
    COLOR_TEXT_DARK, COLOR_TEXT_MUTED, COLOR_WHITE, COLOR_OUTLINE
)
from audio import AudioManager
from save_system import SaveSystem
from progression import ProgressionManager
from cases import CASES, get_case_by_id, is_case_unlocked
from player import Player
from npc import DialogueBox
from world import World
from ui import Button, Slider, ParticleSystem, ToastManager, GameplayHUD
from notebook import DetectiveNotebook
from investigation import InvestigationPanel
from quiz import QuizSystem, wrap_text


class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption(GAME_TITLE)

        self.save_system = SaveSystem()
        self.audio = AudioManager()
        self.progression = ProgressionManager(self.save_system)

        # Apply saved settings
        st = self.save_system.data["settings"]
        self.audio.set_music_volume(st.get("music_volume", 0.55))
        self.audio.set_sfx_volume(st.get("sfx_volume", 0.70))
        self.fullscreen = bool(st.get("fullscreen", False))
        res = tuple(st.get("resolution", [1280, 720]))
        if res not in AVAILABLE_RESOLUTIONS:
            res = (1280, 720)
        self.resolution = res

        self.display_surface = None
        self._apply_display_mode()
        self.canvas = pygame.Surface((BASE_WIDTH, BASE_HEIGHT)).convert_alpha()
        self.clock = pygame.time.Clock()

        self.state = "MAIN_MENU"
        self.prev_state = "MAIN_MENU"
        self.time_acc = 0.0
        self.transition_alpha = 0.0

        # Gameplay systems
        self.particles = ParticleSystem()
        self.toasts = ToastManager()
        self.hud = GameplayHUD()
        self.world = World(self.progression)
        self.player = Player(820, 620, self.save_system.data.get("character_id", "detective_1"))
        self.dialogue = DialogueBox(self.audio)
        self.notebook = DetectiveNotebook(self.progression, self.audio)
        self.investigation = InvestigationPanel(self.progression, self.audio, self.particles, self.toasts)
        self.quiz = None

        self.active_case = CASES[0]
        self.case_start_time = time.time()
        self.last_reward_info = None
        self.last_new_achievements = []
        self.reset_confirm = False

        self._init_ui_screens()
        self.audio.play_music("menu_theme")

    def _apply_display_mode(self):
        flags = pygame.FULLSCREEN if self.fullscreen else 0
        self.display_surface = pygame.display.set_mode(self.resolution, flags)

    def _to_virtual_pos(self, pos):
        win_w, win_h = self.display_surface.get_size()
        if win_w <= 0 or win_h <= 0:
            return (0, 0)
        vx = int(pos[0] * BASE_WIDTH / win_w)
        vy = int(pos[1] * BASE_HEIGHT / win_h)
        return (vx, vy)

    def _change_state(self, new_state):
        self.prev_state = self.state
        self.state = new_state
        self.transition_alpha = 255.0
        if new_state in ("MAIN_MENU", "CHARACTER_SELECT", "CASE_SELECT", "HOW_TO_PLAY", "ABOUT", "SETTINGS"):
            if self.prev_state != "PAUSED":
                self.audio.play_music("menu_theme")
        elif new_state == "PLAYING":
            if self.world.map_id == "cyber_town":
                self.audio.play_music("town_theme")
            else:
                self.audio.play_music("investigation_theme")

    def _init_ui_screens(self):
        # Main Menu Buttons (6 items)
        self.menu_buttons = [
            ("new_game", Button((110, 240, 270, 56), "New Game", COLOR_PASTEL_PINK, COLOR_PASTEL_YELLOW, 22)),
            ("continue", Button((110, 310, 270, 56), "Continue", COLOR_PASTEL_BLUE, COLOR_PASTEL_YELLOW, 22)),
            ("how_to_play", Button((110, 380, 270, 56), "How to Play", COLOR_PASTEL_PURPLE, COLOR_PASTEL_YELLOW, 22)),
            ("settings", Button((110, 450, 270, 56), "Settings", COLOR_PASTEL_MINT, COLOR_PASTEL_YELLOW, 22)),
            ("about", Button((110, 520, 270, 56), "About Game", COLOR_PASTEL_PURPLE, COLOR_PASTEL_YELLOW, 22)),
            ("exit", Button((110, 590, 270, 56), "Exit", (255, 198, 198), COLOR_CORAL, 22)),
        ]

        # Back / Common buttons
        self.btn_back = Button((40, 30, 150, 48), "<< Kembali", COLOR_PASTEL_PURPLE, COLOR_PASTEL_PINK, 18)
        self.btn_char_confirm = Button((BASE_WIDTH // 2 - 160, 628, 320, 56), "Pilih & Mulai Petualangan >>",
                                       COLOR_PASTEL_MINT, COLOR_PASTEL_YELLOW, 20)

        # Settings widgets
        st = self.save_system.data["settings"]
        self.slider_music = Slider(380, 220, 520, "Volume Musik", st.get("music_volume", 0.55))
        self.slider_sfx = Slider(380, 310, 520, "Volume Efek Suara (SFX)", st.get("sfx_volume", 0.70))
        self.btn_fullscreen = Button((380, 375, 250, 52), "Fullscreen: OFF", COLOR_PASTEL_BLUE, COLOR_PASTEL_PINK, 18)
        self.btn_resolution = Button((650, 375, 250, 52), "Resolusi: 1280x720", COLOR_PASTEL_PURPLE, COLOR_PASTEL_PINK, 18)
        self.btn_reset_prog = Button((380, 458, 520, 52), "Reset Progress Pemain", (255, 196, 196), COLOR_CORAL, 18)

        # Pause Menu buttons
        cx = BASE_WIDTH // 2 - 160
        self.pause_buttons = [
            ("resume", Button((cx, 200, 320, 54), "Resume Game", COLOR_PASTEL_MINT, COLOR_PASTEL_YELLOW, 20)),
            ("restart", Button((cx, 268, 320, 54), "Restart Case", COLOR_PASTEL_BLUE, COLOR_PASTEL_YELLOW, 20)),
            ("save", Button((cx, 336, 320, 54), "Save Game", COLOR_PASTEL_YELLOW, COLOR_PASTEL_PINK, 20)),
            ("settings", Button((cx, 404, 320, 54), "Settings", COLOR_PASTEL_PURPLE, COLOR_PASTEL_YELLOW, 20)),
            ("menu", Button((cx, 472, 320, 54), "Exit to Main Menu", (255, 196, 196), COLOR_CORAL, 20)),
        ]

        # Case Intro & Complete buttons
        self.btn_start_case = Button((BASE_WIDTH // 2 - 170, 595, 340, 56), "Mulai Investigasi >>",
                                     COLOR_PASTEL_MINT, COLOR_PASTEL_YELLOW, 22)
        self.btn_complete_next = Button((BASE_WIDTH // 2 - 330, 595, 300, 54), "Pilih Kasus Berikutnya",
                                        COLOR_PASTEL_MINT, COLOR_PASTEL_YELLOW, 19)
        self.btn_complete_menu = Button((BASE_WIDTH // 2 + 30, 595, 300, 54), "Kembali ke Menu Utama",
                                        COLOR_PASTEL_PURPLE, COLOR_PASTEL_PINK, 19)
        self.btn_town_hub = Button((BASE_WIDTH // 2 - 170, 634, 340, 52), "Jelajahi Cyber Town Plaza",
                                   COLOR_PASTEL_BLUE, COLOR_PASTEL_YELLOW, 19)

    def _start_new_game(self):
        self.save_system.reset_progress(keep_settings=True)
        self.world.collected_world_pickups.clear()
        self.selected_char_idx = 0
        self._change_state("CHARACTER_SELECT")

    def _continue_game(self):
        if not self.save_system.has_saved_progress():
            self.toasts.push("Belum Ada Data Tersimpan", "Mulai 'New Game' terlebih dahulu ya!", COLOR_PASTEL_YELLOW)
            return
        cid = self.save_system.data.get("character_id", "detective_1")
        self.player.set_character(cid)
        self._change_state("CASE_SELECT")

    def _enter_case(self, case_data):
        self.active_case = case_data
        self.case_start_time = time.time()
        self.quiz = None
        self._change_state("CASE_INTRO")

    def _begin_case_exploration(self):
        spawn = self.world.load_location(self.active_case["location_id"], self.active_case["id"])
        self.player.x, self.player.y = spawn
        self.player.direction = "up"
        self.dialogue.active = False
        self.investigation.active = False
        self.notebook.visible = False
        self.quiz = None
        self._change_state("PLAYING")
        self.toasts.push(f"{self.active_case['code']}", f"Lokasi: {self.active_case['location_name']}", COLOR_PASTEL_BLUE)

    def _enter_cyber_town(self):
        spawn = self.world.load_location("cyber_town", self.active_case["id"])
        self.player.x, self.player.y = spawn
        self._change_state("PLAYING")

    def _handle_world_interact(self):
        if not self.world.nearest_target:
            return
        kind, target = self.world.nearest_target
        self.player.trigger_investigate()

        if kind == "npc":
            self.dialogue.start(target)
        elif kind == "object":
            atype = target.action_type
            if atype == "inspect":
                self.investigation.open(target.payload)
            elif atype == "open_case_map":
                self.audio.play_sfx("click")
                self._change_state("CASE_SELECT")
            elif atype == "door":
                pl = target.payload
                if not pl.get("unlocked", True):
                    self.audio.play_sfx("wrong")
                    self.toasts.push("Lokasi Terkunci!", "Selesaikan kasus sebelumnya dulu.", COLOR_PASTEL_PINK)
                    return
                self.audio.play_sfx("door")
                if pl["target"] == "cyber_town":
                    self._enter_cyber_town()
                else:
                    c_data = get_case_by_id(pl["case_id"])
                    self._enter_case(c_data)
            elif atype == "solve_case":
                c_data = get_case_by_id(target.payload["case_id"])
                if self.progression.can_solve_case(c_data):
                    self.audio.play_sfx("click")
                    self.quiz = QuizSystem(c_data, self.audio)
                else:
                    found_req, total_req = self.progression.count_required_found(c_data)
                    self.audio.play_sfx("wrong")
                    self.toasts.push(
                        "Bukti Belum Lengkap!",
                        f"Kumpulkan {total_req} bukti wajib dulu ({found_req}/{total_req}).",
                        COLOR_PASTEL_YELLOW,
                    )

    def run(self):
        running = True
        while running:
            dt = min(0.05, self.clock.tick(FPS) / 1000.0)
            self.time_acc += dt
            mouse_pos = self._to_virtual_pos(pygame.mouse.get_pos())

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    break
                res_action = self._handle_event(event, mouse_pos)
                if res_action == "QUIT":
                    running = False
                    break

            self._update(dt, mouse_pos)
            self._draw(mouse_pos)

            # Present virtual canvas to display surface
            win_size = self.display_surface.get_size()
            if win_size == (BASE_WIDTH, BASE_HEIGHT):
                self.display_surface.blit(self.canvas, (0, 0))
            else:
                scaled = pygame.transform.smoothscale(self.canvas, win_size)
                self.display_surface.blit(scaled, (0, 0))
            pygame.display.flip()

        self.save_system.save()
        pygame.quit()
        sys.exit(0)

    def _handle_event(self, event, mouse_pos):
        if self.state == "MAIN_MENU":
            for key, btn in self.menu_buttons:
                if btn.is_clicked(event, mouse_pos, self.audio):
                    if key == "new_game":
                        self._start_new_game()
                    elif key == "continue":
                        self._continue_game()
                    elif key == "how_to_play":
                        self._change_state("HOW_TO_PLAY")
                    elif key == "settings":
                        self.reset_confirm = False
                        self._change_state("SETTINGS")
                    elif key == "about":
                        self._change_state("ABOUT")
                    elif key == "exit":
                        return "QUIT"

        elif self.state == "CHARACTER_SELECT":
            if self.btn_back.is_clicked(event, mouse_pos, self.audio):
                self._change_state("MAIN_MENU")
                return
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for idx, ch in enumerate(CHARACTERS):
                    card = pygame.Rect(110 + idx * 365, 165, 330, 425)
                    if card.collidepoint(mouse_pos):
                        self.audio.play_sfx("click")
                        self.save_system.data["character_id"] = ch["id"]
                        return
            if self.btn_char_confirm.is_clicked(event, mouse_pos, self.audio):
                cid = self.save_system.data.get("character_id", "detective_1")
                self.player.set_character(cid)
                self.save_system.data["has_started"] = True
                self.save_system.save()
                self._change_state("CASE_SELECT")

        elif self.state == "CASE_SELECT":
            if self.btn_back.is_clicked(event, mouse_pos, self.audio):
                self._change_state("MAIN_MENU")
                return
            if self.btn_town_hub.is_clicked(event, mouse_pos, self.audio):
                self._enter_cyber_town()
                return
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                completed = self.progression.data.get("completed_cases", [])
                for idx, c in enumerate(CASES):
                    card = pygame.Rect(80 + (idx % 3) * 380, 145 + (idx // 3) * 240, 355, 216)
                    if card.collidepoint(mouse_pos):
                        if is_case_unlocked(c["number"], completed):
                            self.audio.play_sfx("click")
                            self._enter_case(c)
                        else:
                            self.audio.play_sfx("wrong")
                            self.toasts.push("Kasus Terkunci", f"Selesaikan Kasus {c['number'] - 1} terlebih dahulu!", COLOR_PASTEL_PINK)
                        return

        elif self.state == "CASE_INTRO":
            if self.btn_back.is_clicked(event, mouse_pos, self.audio):
                self._change_state("CASE_SELECT")
                return
            if self.btn_start_case.is_clicked(event, mouse_pos, self.audio):
                self._begin_case_exploration()

        elif self.state == "PLAYING":
            # Modal priority: Quiz -> Investigation -> Notebook -> Dialogue -> HUD -> Movement/Interact
            if self.quiz is not None:
                self.quiz.handle_event(event, mouse_pos)
                if self.quiz.finished:
                    elapsed = time.time() - self.case_start_time
                    ev_cnt = len(self.progression.get_case_evidence_ids(self.active_case["id"]))
                    reward = self.progression.calculate_case_reward(
                        self.active_case,
                        ev_cnt,
                        len(self.active_case["evidence"]),
                        self.quiz.get_accuracy(),
                        elapsed,
                        self.quiz.total_attempts,
                    )
                    new_ach, _ = self.progression.complete_case(self.active_case, reward)
                    self.last_reward_info = reward
                    self.last_new_achievements = new_ach
                    self.quiz = None
                    self.audio.play_sfx("victory")
                    self.particles.emit_confetti(55)
                    self._change_state("CASE_COMPLETE")
                return

            if self.investigation.active:
                self.investigation.handle_event(event, mouse_pos)
                return

            if self.notebook.visible:
                self.notebook.handle_event(event, mouse_pos)
                return

            if self.dialogue.active:
                self.dialogue.handle_event(event, mouse_pos)
                return

            # HUD clicks
            if self.hud.btn_notebook.is_clicked(event, mouse_pos, self.audio):
                self.notebook.toggle(self.active_case["id"])
                return
            if self.hud.btn_cases.is_clicked(event, mouse_pos, self.audio):
                self._change_state("CASE_SELECT")
                return
            if self.hud.btn_pause.is_clicked(event, mouse_pos, self.audio):
                self._change_state("PAUSED")
                return

            # Keyboard shortcuts
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.audio.play_sfx("click")
                    self._change_state("PAUSED")
                elif event.key == pygame.K_n:
                    self.notebook.toggle(self.active_case["id"])
                elif event.key == pygame.K_m:
                    self.audio.play_sfx("click")
                    self._change_state("CASE_SELECT")
                elif event.key == pygame.K_e:
                    self._handle_world_interact()

        elif self.state == "PAUSED":
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.audio.play_sfx("click")
                self._change_state("PLAYING")
                return
            for key, btn in self.pause_buttons:
                if btn.is_clicked(event, mouse_pos, self.audio):
                    if key == "resume":
                        self._change_state("PLAYING")
                    elif key == "restart":
                        self._begin_case_exploration()
                    elif key == "save":
                        self.save_system.save()
                        self.toasts.push("Progress Tersimpan!", "Data permainan disimpan ke save.json", COLOR_PASTEL_MINT)
                    elif key == "settings":
                        self.reset_confirm = False
                        self._change_state("SETTINGS")
                    elif key == "menu":
                        self.save_system.save()
                        self._change_state("MAIN_MENU")

        elif self.state == "SETTINGS":
            if self.btn_back.is_clicked(event, mouse_pos, self.audio):
                target = "PAUSED" if self.prev_state == "PAUSED" else "MAIN_MENU"
                self.save_system.save()
                self._change_state(target)
                return
            if self.slider_music.handle_event(event, mouse_pos):
                self.audio.set_music_volume(self.slider_music.value)
                self.save_system.data["settings"]["music_volume"] = round(self.slider_music.value, 2)
            if self.slider_sfx.handle_event(event, mouse_pos):
                self.audio.set_sfx_volume(self.slider_sfx.value)
                self.save_system.data["settings"]["sfx_volume"] = round(self.slider_sfx.value, 2)
            if self.btn_fullscreen.is_clicked(event, mouse_pos, self.audio):
                self.fullscreen = not self.fullscreen
                self.save_system.data["settings"]["fullscreen"] = self.fullscreen
                self._apply_display_mode()
                self.save_system.save()
            if self.btn_resolution.is_clicked(event, mouse_pos, self.audio):
                idx = (AVAILABLE_RESOLUTIONS.index(self.resolution) + 1) % len(AVAILABLE_RESOLUTIONS)
                self.resolution = AVAILABLE_RESOLUTIONS[idx]
                self.save_system.data["settings"]["resolution"] = list(self.resolution)
                self._apply_display_mode()
                self.save_system.save()
            if self.btn_reset_prog.is_clicked(event, mouse_pos, self.audio):
                if not self.reset_confirm:
                    self.reset_confirm = True
                    self.toasts.push("Konfirmasi Reset", "Klik sekali lagi untuk menghapus semua progress!", COLOR_PASTEL_PINK)
                else:
                    self.save_system.reset_progress(keep_settings=True)
                    self.world.collected_world_pickups.clear()
                    self.reset_confirm = False
                    self.toasts.push("Progress Direset", "Semua data kasus & skor kembali ke awal.", COLOR_PASTEL_YELLOW)

        elif self.state in ("HOW_TO_PLAY", "ABOUT"):
            if self.btn_back.is_clicked(event, mouse_pos, self.audio):
                self._change_state("MAIN_MENU")

        elif self.state == "CASE_COMPLETE":
            if self.btn_complete_next.is_clicked(event, mouse_pos, self.audio):
                self._change_state("CASE_SELECT")
            elif self.btn_complete_menu.is_clicked(event, mouse_pos, self.audio):
                self._change_state("MAIN_MENU")

        return None

    def _update(self, dt, mouse_pos):
        self.particles.update(dt)
        self.toasts.update(dt)
        if self.transition_alpha > 0:
            self.transition_alpha = max(0.0, self.transition_alpha - dt * 780.0)

        if self.state == "MAIN_MENU":
            for _, btn in self.menu_buttons:
                btn.update(dt, mouse_pos, self.audio)
        elif self.state == "CHARACTER_SELECT":
            self.btn_back.update(dt, mouse_pos, self.audio)
            self.btn_char_confirm.update(dt, mouse_pos, self.audio)
        elif self.state == "CASE_SELECT":
            self.btn_back.update(dt, mouse_pos, self.audio)
            self.btn_town_hub.update(dt, mouse_pos, self.audio)
        elif self.state == "CASE_INTRO":
            self.btn_back.update(dt, mouse_pos, self.audio)
            self.btn_start_case.update(dt, mouse_pos, self.audio)
        elif self.state == "PLAYING":
            self.hud.update(dt, mouse_pos, self.audio)
            if self.dialogue.active:
                self.dialogue.update(dt)
            elif not self.investigation.active and not self.notebook.visible and self.quiz is None:
                keys = pygame.key.get_pressed()
                self.player.update(dt, keys, self.world.get_colliders(), self.world.bounds)
                self.world.update(dt, self.player, self.particles, self.audio)
        elif self.state == "PAUSED":
            for _, btn in self.pause_buttons:
                btn.update(dt, mouse_pos, self.audio)
        elif self.state == "SETTINGS":
            self.btn_back.update(dt, mouse_pos, self.audio)
            self.btn_fullscreen.text = f"Fullscreen: {'ON' if self.fullscreen else 'OFF'}"
            self.btn_resolution.text = f"Resolusi: {self.resolution[0]}x{self.resolution[1]}"
            self.btn_reset_prog.text = "Klik Lagi untuk Konfirmasi Reset!" if self.reset_confirm else "Reset Progress Pemain"
            for b in (self.btn_fullscreen, self.btn_resolution, self.btn_reset_prog):
                b.update(dt, mouse_pos, self.audio)
        elif self.state in ("HOW_TO_PLAY", "ABOUT"):
            self.btn_back.update(dt, mouse_pos, self.audio)
        elif self.state == "CASE_COMPLETE":
            self.btn_complete_next.update(dt, mouse_pos, self.audio)
            self.btn_complete_menu.update(dt, mouse_pos, self.audio)

    def _draw(self, mouse_pos):
        s = self.canvas
        if self.state == "MAIN_MENU":
            self._draw_main_menu(s)
        elif self.state == "CHARACTER_SELECT":
            self._draw_character_select(s, mouse_pos)
        elif self.state == "CASE_SELECT":
            self._draw_case_select(s, mouse_pos)
        elif self.state == "CASE_INTRO":
            self._draw_case_intro(s)
        elif self.state == "PLAYING":
            self._draw_playing(s, mouse_pos)
        elif self.state == "PAUSED":
            self._draw_playing(s, mouse_pos)
            self._draw_paused(s)
        elif self.state == "SETTINGS":
            self._draw_settings(s)
        elif self.state == "HOW_TO_PLAY":
            self._draw_how_to_play(s)
        elif self.state == "ABOUT":
            self._draw_about(s)
        elif self.state == "CASE_COMPLETE":
            self._draw_case_complete(s)

        self.particles.draw(s)
        self.toasts.draw(s)

        if self.transition_alpha > 0:
            fade = pygame.Surface((BASE_WIDTH, BASE_HEIGHT), pygame.SRCALPHA)
            fade.fill((255, 246, 250, int(self.transition_alpha)))
            s.blit(fade, (0, 0))

    def _draw_main_menu(self, s):
        bg = load_image(os.path.join(IMAGES_DIR, "backgrounds", "menu_bg.png"), (BASE_WIDTH, BASE_HEIGHT))
        s.blit(bg, (0, 0))

        # Title Banner
        banner = pygame.Rect(80, 42, 760, 160)
        pygame.draw.rect(s, (124, 102, 162), banner.move(0, 6), border_radius=28)
        pygame.draw.rect(s, COLOR_CREAM, banner, border_radius=28)
        pygame.draw.rect(s, COLOR_OUTLINE, banner, width=4, border_radius=28)

        title = get_font("cartoon", 54).render("DIGITAL DETECTIVE", True, COLOR_PURPLE_DEEP)
        sub = get_font("bold", 26).render("Mystery of Cyber Town", True, COLOR_PINK_DEEP)
        s.blit(title, (banner.x + 34, banner.y + 22))
        s.blit(sub, (banner.x + 36, banner.y + 98))

        # Featured Detective Character on the right with idle animation
        ch = get_character_by_id(self.save_system.data.get("character_id", "detective_1"))
        port = load_image(ch["portrait"], (290, 342))
        bob_y = int(math.sin(self.time_acc * 2.8) * 10)
        pedestal = pygame.Rect(780, 560, 330, 56)
        pygame.draw.ellipse(s, (226, 206, 238), pedestal)
        pygame.draw.ellipse(s, COLOR_OUTLINE, pedestal, 3)
        s.blit(port, (800, 242 + bob_y))

        # Agency welcome speech bubble
        bubble = pygame.Rect(480, 270, 320, 120)
        pygame.draw.rect(s, COLOR_WHITE, bubble, border_radius=20)
        pygame.draw.rect(s, COLOR_OUTLINE, bubble, width=3, border_radius=20)
        lines = [
            "Selamat datang di Cyber Town!",
            "Ayo pecahkan 5 misteri digital",
            "dan jadilah Master Detective!",
        ]
        for i, line in enumerate(lines):
            s.blit(get_font("bold", 17).render(line, True, COLOR_TEXT_DARK), (bubble.x + 22, bubble.y + 20 + i * 28))

        # Player summary badge if saved progress exists
        if self.save_system.has_saved_progress():
            lvl, rnk = self.progression.get_rank_and_level()
            done = len(self.progression.data.get("completed_cases", []))
            stat_pill = pygame.Rect(480, 420, 310, 86)
            pygame.draw.rect(s, COLOR_PASTEL_YELLOW, stat_pill, border_radius=18)
            pygame.draw.rect(s, COLOR_OUTLINE, stat_pill, width=2, border_radius=18)
            s.blit(get_font("bold", 16).render(f"Progress Tersimpan: Lv.{lvl} {rnk}", True, COLOR_TEXT_DARK),
                   (stat_pill.x + 16, stat_pill.y + 16))
            s.blit(get_font("regular", 15).render(f"Kasus Selesai: {done}/5  |  XP: {self.progression.data.get('xp', 0)}",
                                                  True, COLOR_TEXT_DARK), (stat_pill.x + 16, stat_pill.y + 46))

        for key, btn in self.menu_buttons:
            if key == "continue" and not self.save_system.has_saved_progress():
                btn.color = (224, 218, 232)
            elif key == "continue":
                btn.color = COLOR_PASTEL_BLUE
            btn.draw(s)

    def _draw_character_select(self, s, mouse_pos):
        bg = load_image(os.path.join(IMAGES_DIR, "backgrounds", "case_intro_bg.png"), (BASE_WIDTH, BASE_HEIGHT))
        s.blit(bg, (0, 0))
        self.btn_back.draw(s)

        hdr = get_font("cartoon", 38).render("Pilih Karakter Detektifmu!", True, COLOR_PURPLE_DEEP)
        s.blit(hdr, hdr.get_rect(center=(BASE_WIDTH // 2, 66)))
        sub = get_font("regular", 19).render("Setiap detektif punya gaya keren dan siap menyelidiki Cyber Town.", True, COLOR_TEXT_MUTED)
        s.blit(sub, sub.get_rect(center=(BASE_WIDTH // 2, 110)))

        selected_id = self.save_system.data.get("character_id", "detective_1")
        for idx, ch in enumerate(CHARACTERS):
            card = pygame.Rect(110 + idx * 365, 165, 330, 425)
            is_sel = (ch["id"] == selected_id)
            hovered = card.collidepoint(mouse_pos)
            pygame.draw.rect(s, (112, 92, 146), card.move(0, 6), border_radius=24)
            pygame.draw.rect(s, COLOR_PASTEL_YELLOW if is_sel else (COLOR_PASTEL_PINK if hovered else COLOR_WHITE), card, border_radius=24)
            pygame.draw.rect(s, COLOR_OUTLINE, card, width=4 if is_sel else 2, border_radius=24)

            p_bg = pygame.Rect(card.x + 40, card.y + 22, 250, 230)
            pygame.draw.rect(s, ch["accent_color"], p_bg, border_radius=18)
            pygame.draw.rect(s, COLOR_OUTLINE, p_bg, width=2, border_radius=18)
            port = load_image(ch["portrait"], (185, 218))
            s.blit(port, port.get_rect(center=p_bg.center))

            nm = get_font("cartoon", 24).render(ch["name"], True, COLOR_TEXT_DARK)
            s.blit(nm, nm.get_rect(center=(card.centerx, card.y + 278)))
            tl = get_font("bold", 15).render(ch["title"], True, COLOR_PURPLE_DEEP)
            s.blit(tl, tl.get_rect(center=(card.centerx, card.y + 306)))

            dy = card.y + 332
            for line in wrap_text(ch["description"], get_font("regular", 15), 290):
                ls = get_font("regular", 15).render(line, True, COLOR_TEXT_DARK)
                s.blit(ls, ls.get_rect(center=(card.centerx, dy)))
                dy += 22

            if is_sel:
                badge = pygame.Rect(card.centerx - 65, card.bottom - 34, 130, 26)
                pygame.draw.rect(s, COLOR_PASTEL_MINT, badge, border_radius=12)
                pygame.draw.rect(s, COLOR_OUTLINE, badge, width=2, border_radius=12)
                bs = get_font("bold", 14).render("TERPILIH", True, COLOR_TEXT_DARK)
                s.blit(bs, bs.get_rect(center=badge.center))

        self.btn_char_confirm.draw(s)

    def _draw_case_select(self, s, mouse_pos):
        bg = load_image(os.path.join(IMAGES_DIR, "backgrounds", "case_intro_bg.png"), (BASE_WIDTH, BASE_HEIGHT))
        s.blit(bg, (0, 0))
        self.btn_back.draw(s)

        lvl, rnk = self.progression.get_rank_and_level()
        hdr = get_font("cartoon", 36).render("Papan Misi Digital Detective Agency", True, COLOR_PURPLE_DEEP)
        s.blit(hdr, hdr.get_rect(center=(BASE_WIDTH // 2, 54)))
        sub = get_font("bold", 17).render(
            f"Pangkat: Lv.{lvl} {rnk}  |  XP: {self.progression.data.get('xp', 0)}  |  Koin: {self.progression.data.get('coins', 0)}  |  Bintang: {self.progression.data.get('stars', 0)}",
            True, COLOR_TEXT_MUTED
        )
        s.blit(sub, sub.get_rect(center=(BASE_WIDTH // 2, 96)))

        completed = self.progression.data.get("completed_cases", [])
        results = self.progression.data.get("case_results", {})
        star_img = load_image(os.path.join(IMAGES_DIR, "objects", "star.png"), (24, 24))

        for idx, c in enumerate(CASES):
            card = pygame.Rect(80 + (idx % 3) * 380, 145 + (idx // 3) * 240, 355, 216)
            unlocked = is_case_unlocked(c["number"], completed)
            done = c["id"] in completed
            hovered = card.collidepoint(mouse_pos) and unlocked

            fill = COLOR_PASTEL_MINT if done else (COLOR_PASTEL_BLUE if hovered else (COLOR_WHITE if unlocked else (228, 222, 236)))
            pygame.draw.rect(s, (112, 92, 146), card.move(0, 5), border_radius=20)
            pygame.draw.rect(s, fill, card, border_radius=20)
            pygame.draw.rect(s, COLOR_OUTLINE, card, width=3, border_radius=20)

            s.blit(get_font("bold", 15).render(c["code"], True, COLOR_PURPLE_DEEP), (card.x + 20, card.y + 16))
            s.blit(get_font("cartoon", 22).render(c["title"], True, COLOR_TEXT_DARK), (card.x + 20, card.y + 40))

            ty = card.y + 78
            for line in wrap_text(c["topic"], get_font("regular", 15), 315)[:2]:
                s.blit(get_font("regular", 15).render(line, True, COLOR_TEXT_MUTED), (card.x + 20, ty))
                ty += 22

            # Stars
            earned_stars = results.get(c["id"], {}).get("stars", 0)
            for st_i in range(3):
                sx = card.x + 20 + st_i * 30
                sy = card.bottom - 44
                if st_i < earned_stars:
                    s.blit(star_img, (sx, sy))
                else:
                    pygame.draw.circle(s, (208, 200, 220), (sx + 12, sy + 12), 10)

            badge_txt = "Selesai (Main Lagi)" if done else ("Mulai Kasus >>" if unlocked else "Terkunci")
            badge_col = COLOR_PASTEL_YELLOW if unlocked else (208, 200, 218)
            badge = pygame.Rect(card.right - 165, card.bottom - 48, 146, 32)
            pygame.draw.rect(s, badge_col, badge, border_radius=12)
            pygame.draw.rect(s, COLOR_OUTLINE, badge, width=2, border_radius=12)
            bs = get_font("bold", 14).render(badge_txt, True, COLOR_TEXT_DARK)
            s.blit(bs, bs.get_rect(center=badge.center))

        self.btn_town_hub.draw(s)

    def _draw_case_intro(self, s):
        bg = load_image(os.path.join(IMAGES_DIR, "backgrounds", "case_intro_bg.png"), (BASE_WIDTH, BASE_HEIGHT))
        s.blit(bg, (0, 0))
        self.btn_back.draw(s)

        panel = pygame.Rect(140, 96, 1000, 476)
        pygame.draw.rect(s, (112, 92, 146), panel.move(0, 6), border_radius=26)
        pygame.draw.rect(s, COLOR_CREAM, panel, border_radius=26)
        pygame.draw.rect(s, COLOR_OUTLINE, panel, width=3, border_radius=26)

        c = self.active_case
        s.blit(get_font("bold", 20).render(f"{c['code']}  •  {c['location_name']}", True, COLOR_PINK_DEEP),
               (panel.x + 36, panel.y + 28))
        s.blit(get_font("cartoon", 38).render(c["title"], True, COLOR_PURPLE_DEEP), (panel.x + 36, panel.y + 56))
        s.blit(get_font("bold", 18).render(f"Topik Edukasi: {c['topic']}", True, COLOR_TEXT_MUTED),
               (panel.x + 36, panel.y + 108))

        # Victim portrait
        from npc import NPC_DATA
        v_info = NPC_DATA[c["victim_npc"]]
        v_port = load_image(v_info["portrait"], (190, 212))
        p_box = pygame.Rect(panel.right - 245, panel.y + 135, 206, 240)
        pygame.draw.rect(s, COLOR_PASTEL_PINK, p_box, border_radius=20)
        pygame.draw.rect(s, COLOR_OUTLINE, p_box, width=3, border_radius=20)
        s.blit(v_port, (p_box.x + 8, p_box.y + 8))
        vn = get_font("bold", 16).render(v_info["name"], True, COLOR_TEXT_DARK)
        s.blit(vn, vn.get_rect(center=(p_box.centerx, p_box.bottom - 18)))

        ty = panel.y + 162
        for para in c["story_intro"]:
            for line in wrap_text(para, get_font("regular", 20), 670):
                s.blit(get_font("regular", 20).render(line, True, COLOR_TEXT_DARK), (panel.x + 36, ty))
                ty += 29
            ty += 14

        self.btn_start_case.draw(s)

    def _draw_playing(self, s, mouse_pos):
        self.world.draw(s, self.player, self.time_acc)
        self.hud.draw(s, self.progression, self.active_case, self.world.map_id)
        self.dialogue.draw(s)
        self.notebook.draw(s)
        self.investigation.draw(s, mouse_pos)
        if self.quiz is not None:
            self.quiz.draw(s, mouse_pos)

    def _draw_paused(self, s):
        dim = pygame.Surface((BASE_WIDTH, BASE_HEIGHT), pygame.SRCALPHA)
        dim.fill((46, 36, 68, 175))
        s.blit(dim, (0, 0))

        panel = pygame.Rect(BASE_WIDTH // 2 - 220, 105, 440, 460)
        pygame.draw.rect(s, (108, 90, 140), panel.move(0, 6), border_radius=24)
        pygame.draw.rect(s, COLOR_CREAM, panel, border_radius=24)
        pygame.draw.rect(s, COLOR_OUTLINE, panel, width=3, border_radius=24)

        t = get_font("cartoon", 34).render("GAME PAUSED", True, COLOR_PURPLE_DEEP)
        s.blit(t, t.get_rect(center=(panel.centerx, panel.y + 50)))
        for _, btn in self.pause_buttons:
            btn.draw(s)

    def _draw_settings(self, s):
        bg = load_image(os.path.join(IMAGES_DIR, "backgrounds", "case_intro_bg.png"), (BASE_WIDTH, BASE_HEIGHT))
        s.blit(bg, (0, 0))
        self.btn_back.draw(s)

        panel = pygame.Rect(280, 96, 720, 490)
        pygame.draw.rect(s, (112, 92, 146), panel.move(0, 6), border_radius=24)
        pygame.draw.rect(s, COLOR_CREAM, panel, border_radius=24)
        pygame.draw.rect(s, COLOR_OUTLINE, panel, width=3, border_radius=24)

        hdr = get_font("cartoon", 36).render("Pengaturan Game", True, COLOR_PURPLE_DEEP)
        s.blit(hdr, hdr.get_rect(center=(panel.centerx, panel.y + 52)))

        self.slider_music.draw(s)
        self.slider_sfx.draw(s)
        self.btn_fullscreen.draw(s)
        self.btn_resolution.draw(s)
        self.btn_reset_prog.draw(s)

    def _draw_how_to_play(self, s):
        bg = load_image(os.path.join(IMAGES_DIR, "backgrounds", "case_intro_bg.png"), (BASE_WIDTH, BASE_HEIGHT))
        s.blit(bg, (0, 0))
        self.btn_back.draw(s)

        panel = pygame.Rect(140, 90, 1000, 560)
        pygame.draw.rect(s, (112, 92, 146), panel.move(0, 6), border_radius=24)
        pygame.draw.rect(s, COLOR_CREAM, panel, border_radius=24)
        pygame.draw.rect(s, COLOR_OUTLINE, panel, width=3, border_radius=24)

        hdr = get_font("cartoon", 36).render("Cara Bermain (How to Play)", True, COLOR_PURPLE_DEEP)
        s.blit(hdr, hdr.get_rect(center=(panel.centerx, panel.y + 48)))

        steps = [
            ("1. Bergerak di Cyber Town", "Gunakan tombol W, A, S, D atau Tombol Panah untuk berjalan mengelilingi ruangan dan kota."),
            ("2. Berinteraksi & Investigasi", "Dekati NPC, komputer, dokumen, email, atau papan bukti, lalu tekan tombol E untuk memeriksa."),
            ("3. Kumpulkan Bukti di Notebook", "Simpan bukti penting yang ditemukan. Tekan N kapan saja untuk membuka Detective Notebook."),
            ("4. Selesaikan Kasus & Kuis", "Setelah bukti wajib lengkap, periksa Terminal Solusi di ruangan dan jawab tantangan edukatif!"),
            ("5. Naik Pangkat Detektif", "Raih XP, Koin, Bintang, dan capai gelar Master Digital Detective dari 5 kasus Cyber Town!"),
        ]
        y = panel.y + 106
        for title, desc in steps:
            box = pygame.Rect(panel.x + 40, y, 920, 76)
            pygame.draw.rect(s, COLOR_WHITE, box, border_radius=16)
            pygame.draw.rect(s, COLOR_OUTLINE, box, width=2, border_radius=16)
            s.blit(get_font("bold", 19).render(title, True, COLOR_PINK_DEEP), (box.x + 20, box.y + 10))
            s.blit(get_font("regular", 16).render(desc, True, COLOR_TEXT_DARK), (box.x + 20, box.y + 42))
            y += 88

    def _draw_about(self, s):
        bg = load_image(os.path.join(IMAGES_DIR, "backgrounds", "case_intro_bg.png"), (BASE_WIDTH, BASE_HEIGHT))
        s.blit(bg, (0, 0))
        self.btn_back.draw(s)

        panel = pygame.Rect(170, 100, 940, 520)
        pygame.draw.rect(s, (112, 92, 146), panel.move(0, 6), border_radius=24)
        pygame.draw.rect(s, COLOR_CREAM, panel, border_radius=24)
        pygame.draw.rect(s, COLOR_OUTLINE, panel, width=3, border_radius=24)

        hdr = get_font("cartoon", 36).render("Tentang Digital Detective", True, COLOR_PURPLE_DEEP)
        s.blit(hdr, hdr.get_rect(center=(panel.centerx, panel.y + 52)))

        lines = [
            "Digital Detective: Mystery of Cyber Town adalah game edukasi petualangan 2D",
            "berbahasa Python dan Pygame yang berjalan 100% offline.",
            "",
            "Materi Literasi & Keamanan Digital yang Dipelajari:",
            "  • Case 01: Keamanan Password Kuat & Autentikasi Dua Faktor (2FA)",
            "  • Case 02: Mengenali Email Phishing, Spam & Tautan Berbahaya",
            "  • Case 03: Manajemen File, Struktur Folder & Ekstensi File",
            "  • Case 04: Memahami Malware, Trojan & Langkah Aman Antivirus",
            "  • Case 05: Representasi Data, Bit, Byte & Bilangan Biner",
            "",
            "Seluruh aset gambar, font, musik, dan progres tersimpan secara lokal.",
        ]
        y = panel.y + 115
        for line in lines:
            s.blit(get_font("bold" if line.startswith("Materi") else "regular", 19).render(line, True, COLOR_TEXT_DARK),
                   (panel.x + 48, y))
            y += 33

    def _draw_case_complete(self, s):
        bg = load_image(os.path.join(IMAGES_DIR, "backgrounds", "case_intro_bg.png"), (BASE_WIDTH, BASE_HEIGHT))
        s.blit(bg, (0, 0))

        panel = pygame.Rect(160, 74, 960, 500)
        pygame.draw.rect(s, (112, 92, 146), panel.move(0, 6), border_radius=26)
        pygame.draw.rect(s, COLOR_CREAM, panel, border_radius=26)
        pygame.draw.rect(s, COLOR_OUTLINE, panel, width=3, border_radius=26)

        c = self.active_case
        rew = self.last_reward_info or {"stars": 3, "xp_gain": 150, "coin_gain": 80, "accuracy": 1.0, "elapsed_sec": 60, "attempts": 3}

        hdr = get_font("cartoon", 38).render(f"{c['code']} SELESAI!", True, COLOR_MINT_DEEP)
        s.blit(hdr, hdr.get_rect(center=(panel.centerx, panel.y + 46)))

        # Stars row
        star_img = load_image(os.path.join(IMAGES_DIR, "objects", "star.png"), (56, 56))
        for i in range(3):
            sx = panel.centerx - 95 + i * 70
            sy = panel.y + 80
            if i < rew["stars"]:
                s.blit(star_img, (sx, sy))
            else:
                pygame.draw.circle(s, (212, 204, 224), (sx + 28, sy + 28), 22)

        # Conclusion text
        cy = panel.y + 154
        for line in wrap_text(c["conclusion"], get_font("regular", 19), 840):
            ls = get_font("regular", 19).render(line, True, COLOR_TEXT_DARK)
            s.blit(ls, ls.get_rect(center=(panel.centerx, cy)))
            cy += 28

        # Reward boxes
        lvl, rnk = self.progression.get_rank_and_level()
        stats_box = pygame.Rect(panel.x + 60, panel.y + 245, 840, 145)
        pygame.draw.rect(s, COLOR_WHITE, stats_box, border_radius=18)
        pygame.draw.rect(s, COLOR_OUTLINE, stats_box, width=2, border_radius=18)

        stat_lines = [
            f"Hadiah: +{rew['xp_gain']} XP   |   +{rew['coin_gain']} Koin   |   {rew['stars']} Bintang",
            f"Ketepatan Kuis: {round(rew['accuracy'] * 100)}%   |   Waktu: {rew['elapsed_sec']} detik   |   Percobaan: {rew['attempts']}x",
            f"Pangkat Sekarang: Lv.{lvl} {rnk}",
        ]
        sy = stats_box.y + 20
        for sl in stat_lines:
            ss = get_font("bold", 19).render(sl, True, COLOR_TEXT_DARK)
            s.blit(ss, ss.get_rect(center=(stats_box.centerx, sy + 12)))
            sy += 40

        if self.last_new_achievements:
            ach_txt = "Penghargaan Baru Terbuka: " + ", ".join(self.last_new_achievements)
            asurf = get_font("bold", 18).render(ach_txt, True, COLOR_PINK_DEEP)
            s.blit(asurf, asurf.get_rect(center=(panel.centerx, panel.y + 422)))

        if len(self.progression.data.get("completed_cases", [])) >= len(CASES):
            master = get_font("cartoon", 22).render("SELAMAT! KAMU ADALAH MASTER DIGITAL DETECTIVE!", True, COLOR_PURPLE_DEEP)
            s.blit(master, master.get_rect(center=(panel.centerx, panel.y + 458)))

        self.btn_complete_next.draw(s)
        self.btn_complete_menu.draw(s)
