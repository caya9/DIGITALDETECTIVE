"""
Detective Notebook Overlay for Digital Detective: Mystery of Cyber Town.
Displays collected and uncollected evidence per case, descriptions, icons, and achievements.
"""

import os
import pygame
from settings import (
    BASE_WIDTH, BASE_HEIGHT, IMAGES_DIR, get_font, load_image,
    COLOR_CREAM, COLOR_CREAM_DARK, COLOR_PASTEL_PINK, COLOR_PASTEL_PURPLE,
    COLOR_PURPLE_DEEP, COLOR_PASTEL_BLUE, COLOR_PASTEL_MINT, COLOR_MINT_DEEP,
    COLOR_PASTEL_YELLOW, COLOR_TEXT_DARK, COLOR_TEXT_MUTED, COLOR_WHITE, COLOR_OUTLINE
)
from cases import CASES
from progression import ACHIEVEMENTS
from quiz import wrap_text


class DetectiveNotebook:
    def __init__(self, progression, audio):
        self.progression = progression
        self.audio = audio
        self.visible = False
        self.selected_tab = 0  # 0..4 for Case 1..5, 5 for Achievements

    def toggle(self, active_case_id=None):
        self.visible = not self.visible
        if self.visible and active_case_id:
            for idx, c in enumerate(CASES):
                if c["id"] == active_case_id:
                    self.selected_tab = idx
                    break
        self.audio.play_sfx("notebook")

    def handle_event(self, event, mouse_pos):
        if not self.visible:
            return
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_n):
            self.visible = False
            self.audio.play_sfx("notebook")
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            book = pygame.Rect(100, 62, 1080, 604)
            close_btn = pygame.Rect(book.right - 48, book.y + 14, 34, 34)
            if close_btn.collidepoint(mouse_pos) or not book.collidepoint(mouse_pos):
                self.visible = False
                self.audio.play_sfx("notebook")
                return

            # Case tabs on left page
            for idx in range(len(CASES) + 1):
                tab_rect = pygame.Rect(book.x + 28, book.y + 106 + idx * 64, 290, 52)
                if tab_rect.collidepoint(mouse_pos):
                    self.selected_tab = idx
                    self.audio.play_sfx("notebook")
                    return

    def draw(self, surface):
        if not self.visible:
            return
        dim = pygame.Surface((BASE_WIDTH, BASE_HEIGHT), pygame.SRCALPHA)
        dim.fill((48, 36, 68, 165))
        surface.blit(dim, (0, 0))

        book = pygame.Rect(100, 62, 1080, 604)
        # Book leather cover
        pygame.draw.rect(surface, (118, 92, 162), book.move(0, 6), border_radius=24)
        pygame.draw.rect(surface, COLOR_PASTEL_PURPLE, book, border_radius=24)
        pygame.draw.rect(surface, COLOR_OUTLINE, book, width=3, border_radius=24)

        # Two facing cream pages
        left_page = pygame.Rect(book.x + 16, book.y + 16, 326, book.h - 32)
        right_page = pygame.Rect(left_page.right + 12, book.y + 16, book.w - 370, book.h - 32)
        pygame.draw.rect(surface, COLOR_CREAM, left_page, border_radius=16)
        pygame.draw.rect(surface, COLOR_OUTLINE, left_page, width=2, border_radius=16)
        pygame.draw.rect(surface, COLOR_CREAM, right_page, border_radius=16)
        pygame.draw.rect(surface, COLOR_OUTLINE, right_page, width=2, border_radius=16)

        # Title on left page
        surface.blit(get_font("cartoon", 24).render("Detective Notebook", True, COLOR_TEXT_DARK), (left_page.x + 20, left_page.y + 18))
        total_ev = self.progression.data.get("total_evidence_found", 0)
        surface.blit(get_font("bold", 14).render(f"Total Bukti Terkumpul: {total_ev}/20", True, COLOR_TEXT_MUTED), (left_page.x + 20, left_page.y + 52))

        # Tabs
        completed = self.progression.data.get("completed_cases", [])
        for idx, c in enumerate(CASES):
            tab_rect = pygame.Rect(left_page.x + 12, book.y + 106 + idx * 64, 290, 52)
            active = (self.selected_tab == idx)
            bg = COLOR_PASTEL_PINK if active else (COLOR_PASTEL_MINT if c["id"] in completed else COLOR_WHITE)
            pygame.draw.rect(surface, bg, tab_rect, border_radius=12)
            pygame.draw.rect(surface, COLOR_OUTLINE, tab_rect, width=2, border_radius=12)
            found = len(self.progression.get_case_evidence_ids(c["id"]))
            tot = len(c["evidence"])
            surface.blit(get_font("bold", 15).render(f"{c['code']}: {c['title']}", True, COLOR_TEXT_DARK), (tab_rect.x + 12, tab_rect.y + 7))
            surface.blit(get_font("regular", 13).render(f"Bukti: {found}/{tot}", True, COLOR_TEXT_MUTED), (tab_rect.x + 12, tab_rect.y + 29))

        ach_rect = pygame.Rect(left_page.x + 12, book.y + 106 + len(CASES) * 64, 290, 52)
        bg = COLOR_PASTEL_YELLOW if self.selected_tab == len(CASES) else COLOR_WHITE
        pygame.draw.rect(surface, bg, ach_rect, border_radius=12)
        pygame.draw.rect(surface, COLOR_OUTLINE, ach_rect, width=2, border_radius=12)
        unlocked_cnt = len(self.progression.data.get("achievements", []))
        surface.blit(get_font("bold", 15).render(f"Penghargaan ({unlocked_cnt}/{len(ACHIEVEMENTS)})", True, COLOR_TEXT_DARK),
                     (ach_rect.x + 12, ach_rect.y + 15))

        # Close button
        close_btn = pygame.Rect(book.right - 48, book.y + 14, 34, 34)
        pygame.draw.rect(surface, COLOR_PASTEL_PINK, close_btn, border_radius=10)
        pygame.draw.rect(surface, COLOR_OUTLINE, close_btn, width=2, border_radius=10)
        xs = get_font("bold", 18).render("X", True, COLOR_TEXT_DARK)
        surface.blit(xs, xs.get_rect(center=close_btn.center))

        # Right Page content
        if self.selected_tab < len(CASES):
            case_data = CASES[self.selected_tab]
            found_ids = set(self.progression.get_case_evidence_ids(case_data["id"]))
            surface.blit(get_font("cartoon", 22).render(f"{case_data['code']} - {case_data['title']}", True, COLOR_PURPLE_DEEP),
                         (right_page.x + 22, right_page.y + 16))
            surface.blit(get_font("regular", 15).render(f"Materi: {case_data['topic']}", True, COLOR_TEXT_MUTED),
                         (right_page.x + 22, right_page.y + 46))

            ey = right_page.y + 80
            for ev in case_data["evidence"]:
                is_found = ev["id"] in found_ids
                card = pygame.Rect(right_page.x + 20, ey, right_page.w - 40, 110)
                pygame.draw.rect(surface, COLOR_WHITE if is_found else COLOR_CREAM_DARK, card, border_radius=14)
                pygame.draw.rect(surface, COLOR_OUTLINE, card, width=2, border_radius=14)

                # Icon
                icon_box = pygame.Rect(card.x + 12, card.y + 15, 80, 80)
                if is_found:
                    surface.blit(load_image(ev["icon"], (80, 80)), icon_box)
                else:
                    pygame.draw.rect(surface, (224, 216, 232), icon_box, border_radius=14)
                    pygame.draw.rect(surface, COLOR_OUTLINE, icon_box, width=2, border_radius=14)
                    qmark = get_font("cartoon", 32).render("?", True, COLOR_TEXT_MUTED)
                    surface.blit(qmark, qmark.get_rect(center=icon_box.center))

                # Status pill
                badge_w = 135
                badge = pygame.Rect(card.right - badge_w - 14, card.y + 12, badge_w, 26)
                pygame.draw.rect(surface, COLOR_PASTEL_MINT if is_found else (238, 226, 232), badge, border_radius=10)
                pygame.draw.rect(surface, COLOR_OUTLINE, badge, width=1, border_radius=10)
                st_txt = "Ditemukan" if is_found else "Belum Ditemukan"
                st_s = get_font("bold", 12).render(st_txt, True, COLOR_MINT_DEEP if is_found else COLOR_TEXT_MUTED)
                surface.blit(st_s, st_s.get_rect(center=badge.center))

                # Name & Description
                title_txt = ev["name"] if is_found else "Bukti Belum Diperiksa"
                surface.blit(get_font("bold", 17).render(title_txt, True, COLOR_TEXT_DARK), (card.x + 106, card.y + 12))
                desc_txt = ev["description"] if is_found else f"Jelajahi {case_data['location_name']} dan tekan E pada objek mencurigakan."
                dy = card.y + 42
                for line in wrap_text(desc_txt, get_font("regular", 14), card.w - 130)[:3]:
                    surface.blit(get_font("regular", 14).render(line, True, COLOR_TEXT_MUTED if not is_found else COLOR_TEXT_DARK),
                                 (card.x + 106, dy))
                    dy += 19

                ey += 120
        else:
            surface.blit(get_font("cartoon", 24).render("Penghargaan Detektif", True, COLOR_PURPLE_DEEP),
                         (right_page.x + 22, right_page.y + 18))
            unlocked = set(self.progression.data.get("achievements", []))
            ay = right_page.y + 70
            for ach in ACHIEVEMENTS:
                got = ach["id"] in unlocked
                card = pygame.Rect(right_page.x + 20, ay, right_page.w - 40, 86)
                pygame.draw.rect(surface, COLOR_PASTEL_YELLOW if got else COLOR_CREAM_DARK, card, border_radius=14)
                pygame.draw.rect(surface, COLOR_OUTLINE, card, width=2, border_radius=14)
                star = load_image(os.path.join(IMAGES_DIR, "objects", "star.png"), (44, 44))
                if got:
                    surface.blit(star, (card.x + 16, card.y + 21))
                else:
                    pygame.draw.circle(surface, (214, 206, 224), (card.x + 38, card.y + 43), 20)
                surface.blit(get_font("bold", 18).render(ach["title"], True, COLOR_TEXT_DARK), (card.x + 76, card.y + 16))
                surface.blit(get_font("regular", 15).render(ach["description"], True, COLOR_TEXT_MUTED), (card.x + 76, card.y + 46))
                ay += 98
