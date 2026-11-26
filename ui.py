"""
Modern Pastel UI Widgets: Animated Buttons, Sliders, Particle Effects, Toast Popups, and Gameplay HUD.
"""

import math
import os
import random
import pygame
from settings import (
    BASE_WIDTH, BASE_HEIGHT, IMAGES_DIR, get_font, load_image, get_character_by_id,
    COLOR_CREAM, COLOR_PASTEL_PINK, COLOR_PINK_DEEP, COLOR_PASTEL_PURPLE,
    COLOR_PURPLE_DEEP, COLOR_PASTEL_BLUE, COLOR_BLUE_DEEP, COLOR_PASTEL_MINT,
    COLOR_MINT_DEEP, COLOR_PASTEL_YELLOW, COLOR_GOLD, COLOR_TEXT_DARK,
    COLOR_TEXT_MUTED, COLOR_WHITE, COLOR_OUTLINE
)


class Button:
    def __init__(self, rect, text, color=COLOR_PASTEL_PURPLE, hover_color=COLOR_PASTEL_PINK, font_size=22, icon=None):
        self.base_rect = pygame.Rect(rect)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.font_size = font_size
        self.icon = icon
        self.hovered = False
        self.scale = 1.0

    def update(self, dt, mouse_pos, audio=None):
        now_hover = self.base_rect.collidepoint(mouse_pos)
        if now_hover and not self.hovered and audio:
            audio.play_sfx("hover")
        self.hovered = now_hover
        target = 1.04 if self.hovered else 1.0
        self.scale += (target - self.scale) * min(1.0, dt * 14.0)

    def is_clicked(self, event, mouse_pos, audio=None):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.base_rect.collidepoint(mouse_pos):
                if audio:
                    audio.play_sfx("click")
                return True
        return False

    def draw(self, surface):
        w = int(self.base_rect.w * self.scale)
        h = int(self.base_rect.h * self.scale)
        rect = pygame.Rect(0, 0, w, h)
        rect.center = self.base_rect.center

        # Soft drop shadow
        pygame.draw.rect(surface, (112, 92, 146), rect.move(0, 4), border_radius=16)
        fill = self.hover_color if self.hovered else self.color
        pygame.draw.rect(surface, fill, rect, border_radius=16)
        # Subtle top shine
        shine = pygame.Rect(rect.x + 6, rect.y + 4, rect.w - 12, max(6, rect.h // 3))
        pygame.draw.rect(surface, (255, 255, 255), shine, border_radius=12)
        pygame.draw.rect(surface, fill, shine.move(0, 4), border_radius=10)
        pygame.draw.rect(surface, COLOR_OUTLINE, rect, width=3, border_radius=16)

        font = get_font("bold", self.font_size)
        txt = font.render(self.text, True, COLOR_TEXT_DARK)
        surface.blit(txt, txt.get_rect(center=rect.center))


class Slider:
    def __init__(self, x, y, w, label, value=0.6):
        self.track = pygame.Rect(x, y, w, 14)
        self.label = label
        self.value = max(0.0, min(1.0, value))
        self.dragging = False

    def handle_event(self, event, mouse_pos):
        knob_x = int(self.track.x + self.value * self.track.w)
        knob_rect = pygame.Rect(knob_x - 14, self.track.centery - 14, 28, 28)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.track.inflate(16, 20).collidepoint(mouse_pos) or knob_rect.collidepoint(mouse_pos):
                self.dragging = True
                self._update_val(mouse_pos[0])
                return True
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging = False
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            self._update_val(mouse_pos[0])
            return True
        return False

    def _update_val(self, mx):
        self.value = max(0.0, min(1.0, (mx - self.track.x) / float(self.track.w)))

    def draw(self, surface):
        f = get_font("bold", 20)
        pct = int(round(self.value * 100))
        surface.blit(f.render(f"{self.label}: {pct}%", True, COLOR_TEXT_DARK), (self.track.x, self.track.y - 34))

        pygame.draw.rect(surface, (226, 218, 238), self.track, border_radius=7)
        fill = pygame.Rect(self.track.x, self.track.y, int(self.track.w * self.value), self.track.h)
        pygame.draw.rect(surface, COLOR_PASTEL_BLUE, fill, border_radius=7)
        pygame.draw.rect(surface, COLOR_OUTLINE, self.track, width=2, border_radius=7)

        kx = int(self.track.x + self.value * self.track.w)
        pygame.draw.circle(surface, COLOR_PASTEL_PINK, (kx, self.track.centery), 13)
        pygame.draw.circle(surface, COLOR_OUTLINE, (kx, self.track.centery), 13, 3)


class ParticleSystem:
    def __init__(self):
        self.particles = []

    def emit_burst(self, x, y, color=(255, 224, 102), count=18):
        for _ in range(count):
            ang = random.uniform(0, math.pi * 2)
            spd = random.uniform(55, 190)
            self.particles.append({
                "x": float(x),
                "y": float(y),
                "vx": math.cos(ang) * spd,
                "vy": math.sin(ang) * spd - 40,
                "life": random.uniform(0.5, 1.0),
                "max_life": 1.0,
                "size": random.randint(4, 9),
                "color": color,
            })

    def emit_confetti(self, count=45):
        colors = [COLOR_PASTEL_PINK, COLOR_PASTEL_BLUE, COLOR_PASTEL_YELLOW, COLOR_PASTEL_MINT, COLOR_PASTEL_PURPLE]
        for _ in range(count):
            self.particles.append({
                "x": random.uniform(120, BASE_WIDTH - 120),
                "y": random.uniform(-40, 140),
                "vx": random.uniform(-80, 80),
                "vy": random.uniform(90, 220),
                "life": random.uniform(1.5, 2.8),
                "max_life": 2.8,
                "size": random.randint(6, 11),
                "color": random.choice(colors),
            })

    def update(self, dt):
        alive = []
        for p in self.particles:
            p["life"] -= dt
            if p["life"] > 0:
                p["x"] += p["vx"] * dt
                p["y"] += p["vy"] * dt
                p["vy"] += 150 * dt
                alive.append(p)
        self.particles = alive

    def draw(self, surface):
        for p in self.particles:
            alpha = max(40, min(255, int(255 * (p["life"] / p["max_life"]))))
            s = p["size"]
            surf = pygame.Surface((s * 2, s * 2), pygame.SRCALPHA)
            pygame.draw.circle(surf, (*p["color"][:3], alpha), (s, s), s)
            surface.blit(surf, (int(p["x"] - s), int(p["y"] - s)))


class ToastManager:
    def __init__(self):
        self.toasts = []

    def push(self, title, subtitle="", color=COLOR_PASTEL_MINT):
        self.toasts.append({"title": title, "subtitle": subtitle, "color": color, "timer": 3.4})

    def update(self, dt):
        self.toasts = [t for t in self.toasts if (t.update({"timer": t["timer"] - dt}) or True) and t["timer"] > 0]

    def draw(self, surface):
        y = 82
        for t in self.toasts[:3]:
            box = pygame.Rect(BASE_WIDTH - 390, y, 366, 66)
            pygame.draw.rect(surface, (100, 84, 134), box.move(0, 4), border_radius=16)
            pygame.draw.rect(surface, t["color"], box, border_radius=16)
            pygame.draw.rect(surface, COLOR_OUTLINE, box, width=2, border_radius=16)
            surface.blit(get_font("bold", 17).render(t["title"], True, COLOR_TEXT_DARK), (box.x + 16, box.y + 10))
            if t["subtitle"]:
                surface.blit(get_font("regular", 14).render(t["subtitle"][:42], True, COLOR_TEXT_DARK), (box.x + 16, box.y + 36))
            y += 76


class GameplayHUD:
    def __init__(self):
        self.btn_notebook = Button((820, 12, 134, 42), "Notebook [N]", COLOR_PASTEL_YELLOW, COLOR_PASTEL_PINK, 15)
        self.btn_cases = Button((966, 12, 134, 42), "Pilih Kasus", COLOR_PASTEL_BLUE, COLOR_PASTEL_PINK, 15)
        self.btn_pause = Button((1112, 12, 148, 42), "Pause [ESC]", COLOR_PASTEL_PURPLE, COLOR_PASTEL_PINK, 15)

    def update(self, dt, mouse_pos, audio):
        self.btn_notebook.update(dt, mouse_pos, audio)
        self.btn_cases.update(dt, mouse_pos, audio)
        self.btn_pause.update(dt, mouse_pos, audio)

    def draw(self, surface, progression, active_case, location_id):
        # Top HUD Strip
        bar = pygame.Rect(0, 0, BASE_WIDTH, 66)
        pygame.draw.rect(surface, COLOR_CREAM, bar)
        pygame.draw.line(surface, COLOR_OUTLINE, (0, 66), (BASE_WIDTH, 66), 3)

        # Character mini portrait
        ch = get_character_by_id(progression.data.get("character_id", "detective_1"))
        port = load_image(ch["portrait"], (48, 54))
        p_bg = pygame.Rect(14, 7, 52, 52)
        pygame.draw.rect(surface, COLOR_PASTEL_PINK, p_bg, border_radius=12)
        pygame.draw.rect(surface, COLOR_OUTLINE, p_bg, width=2, border_radius=12)
        surface.blit(port, (16, 6))

        # Rank + XP bar
        level, rank = progression.get_rank_and_level()
        ratio, xp, next_xp = progression.get_next_rank_progress()
        surface.blit(get_font("bold", 16).render(f"Lv.{level} {rank}", True, COLOR_TEXT_DARK), (76, 10))
        xp_bg = pygame.Rect(76, 36, 180, 14)
        pygame.draw.rect(surface, (230, 222, 240), xp_bg, border_radius=7)
        pygame.draw.rect(surface, COLOR_PASTEL_MINT, pygame.Rect(xp_bg.x, xp_bg.y, int(xp_bg.w * ratio), 14), border_radius=7)
        pygame.draw.rect(surface, COLOR_OUTLINE, xp_bg, width=2, border_radius=7)
        surface.blit(get_font("bold", 12).render(f"{xp} XP", True, COLOR_TEXT_MUTED), (262, 34))

        # Coins & Stars
        coins = progression.data.get("coins", 0)
        stars = progression.data.get("stars", 0)
        coin_img = load_image(os.path.join(IMAGES_DIR, "objects", "coin.png"), (26, 26))
        star_img = load_image(os.path.join(IMAGES_DIR, "objects", "star.png"), (26, 26))
        surface.blit(coin_img, (326, 19))
        surface.blit(get_font("bold", 17).render(str(coins), True, COLOR_TEXT_DARK), (356, 21))
        surface.blit(star_img, (414, 19))
        surface.blit(get_font("bold", 17).render(str(stars), True, COLOR_TEXT_DARK), (444, 21))

        # Current Case & Evidence Counter
        found_req, total_req = progression.count_required_found(active_case)
        loc_txt = "Cyber Town Plaza" if location_id == "cyber_town" else f"{active_case['code']}: {active_case['title']}"
        surface.blit(get_font("bold", 16).render(loc_txt, True, COLOR_PURPLE_DEEP), (498, 10))
        if found_req >= total_req:
            obj_txt = f"Bukti Lengkap ({found_req}/{total_req})! Cek Terminal Solusi!"
            obj_col = COLOR_MINT_DEEP
        else:
            obj_txt = f"Bukti Wajib: {found_req}/{total_req} (Tekan E dekat objek)"
            obj_col = COLOR_TEXT_MUTED
        surface.blit(get_font("bold", 14).render(obj_txt, True, obj_col), (498, 35))

        self.btn_notebook.draw(surface)
        self.btn_cases.draw(surface)
        self.btn_pause.draw(surface)
