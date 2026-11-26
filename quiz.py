"""
Interactive Multi-Type Quiz System for Digital Detective: Mystery of Cyber Town.
Supports: multiple_choice, true_false, spot_suspicious, matching, ordering, code_decode.
Provides educational feedback and explanations for both right and wrong answers.
"""

import pygame
from settings import (
    BASE_WIDTH, BASE_HEIGHT, get_font,
    COLOR_CREAM, COLOR_PASTEL_PINK, COLOR_PINK_DEEP, COLOR_PASTEL_PURPLE,
    COLOR_PURPLE_DEEP, COLOR_PASTEL_BLUE, COLOR_BLUE_DEEP, COLOR_PASTEL_MINT,
    COLOR_MINT_DEEP, COLOR_PASTEL_YELLOW, COLOR_CORAL, COLOR_TEXT_DARK,
    COLOR_TEXT_MUTED, COLOR_WHITE, COLOR_OUTLINE
)


def wrap_text(text, font, max_width):
    words = text.split(" ")
    lines = []
    cur = ""
    for w in words:
        test = f"{cur} {w}".strip()
        if font.size(test)[0] <= max_width:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


class QuizSystem:
    def __init__(self, case_data, audio):
        self.case_data = case_data
        self.questions = case_data["quiz"]
        self.audio = audio
        self.current_idx = 0
        self.total_attempts = 0
        self.first_try_correct = 0
        self.current_question_missed = False

        self.feedback_state = None  # None, "correct", "wrong"
        self.feedback_text = ""
        self.finished = False

        # State for interactive widgets
        self.selected_option = None
        self.ordering_sequence = []
        self.matching_selected_left = None
        self.matching_pairs_chosen = {}  # left_idx -> right_idx
        self.matching_right_items = []
        self._init_question_state()

    def _init_question_state(self):
        self.feedback_state = None
        self.feedback_text = ""
        self.selected_option = None
        self.current_question_missed = False
        q = self.questions[self.current_idx]
        if q["type"] == "ordering":
            self.ordering_sequence = []
        elif q["type"] == "matching":
            self.matching_selected_left = None
            self.matching_pairs_chosen = {}
            # Deterministic scrambled right column
            rights = [list(p.values())[0] for p in q["pairs"]]
            self.matching_right_items = list(reversed(rights)) if len(rights) >= 2 else rights

    def _submit_answer(self):
        q = self.questions[self.current_idx]
        qtype = q["type"]
        self.total_attempts += 1
        is_correct = False

        if qtype in ("multiple_choice", "true_false", "spot_suspicious"):
            if self.selected_option is None:
                self.total_attempts -= 1
                return
            is_correct = (self.selected_option == q["answer"])
        elif qtype == "code_decode":
            if self.selected_option is None:
                self.total_attempts -= 1
                return
            chosen = q["options"][self.selected_option]
            is_correct = (chosen == q["answer_text"])
        elif qtype == "ordering":
            if len(self.ordering_sequence) != len(q["items"]):
                self.total_attempts -= 1
                return
            is_correct = (self.ordering_sequence == q["correct_order"])
        elif qtype == "matching":
            if len(self.matching_pairs_chosen) != len(q["pairs"]):
                self.total_attempts -= 1
                return
            all_ok = True
            for l_idx, pair in enumerate(q["pairs"]):
                expected_right = list(pair.values())[0]
                r_idx = self.matching_pairs_chosen.get(l_idx)
                if r_idx is None or self.matching_right_items[r_idx] != expected_right:
                    all_ok = False
                    break
            is_correct = all_ok

        if is_correct:
            if not self.current_question_missed:
                self.first_try_correct += 1
            self.feedback_state = "correct"
            self.feedback_text = q["explanation"]
            self.audio.play_sfx("correct")
        else:
            self.current_question_missed = True
            self.feedback_state = "wrong"
            self.feedback_text = (
                "Belum tepat! Coba perhatikan lagi: " + q["explanation"]
            )
            self.audio.play_sfx("wrong")

    def _next_or_retry(self):
        if self.feedback_state == "correct":
            if self.current_idx + 1 < len(self.questions):
                self.current_idx += 1
                self._init_question_state()
            else:
                self.finished = True
        elif self.feedback_state == "wrong":
            # Reset widget selection so player can try again and learn
            self.feedback_state = None
            self.feedback_text = ""
            self.selected_option = None
            q = self.questions[self.current_idx]
            if q["type"] == "ordering":
                self.ordering_sequence = []
            elif q["type"] == "matching":
                self.matching_selected_left = None
                self.matching_pairs_chosen = {}

    def get_accuracy(self):
        if not self.questions:
            return 1.0
        return self.first_try_correct / float(len(self.questions))

    def handle_event(self, event, mouse_pos):
        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return

        # Button rects computed cleanly matching draw()
        panel = pygame.Rect(150, 56, 980, 608)
        action_btn = pygame.Rect(panel.centerx - 130, panel.bottom - 72, 260, 50)

        if self.feedback_state is not None:
            if action_btn.collidepoint(mouse_pos):
                self.audio.play_sfx("click")
                self._next_or_retry()
            return

        q = self.questions[self.current_idx]
        qtype = q["type"]

        if qtype in ("multiple_choice", "true_false", "spot_suspicious", "code_decode"):
            y0 = 248 if qtype == "code_decode" else 205
            for idx in range(len(q["options"])):
                rect = pygame.Rect(210, y0 + idx * 52, 860, 44)
                if rect.collidepoint(mouse_pos):
                    self.selected_option = idx
                    self.audio.play_sfx("click")
                    return
            if self.selected_option is not None and action_btn.collidepoint(mouse_pos):
                self._submit_answer()

        elif qtype == "ordering":
            for idx in range(len(q["items"])):
                rect = pygame.Rect(210, 235 + idx * 72, 860, 58)
                if rect.collidepoint(mouse_pos):
                    self.audio.play_sfx("click")
                    if idx in self.ordering_sequence:
                        self.ordering_sequence.remove(idx)
                    else:
                        self.ordering_sequence.append(idx)
                    return
            reset_btn = pygame.Rect(panel.x + 40, panel.bottom - 72, 160, 50)
            if reset_btn.collidepoint(mouse_pos):
                self.audio.play_sfx("click")
                self.ordering_sequence = []
                return
            if len(self.ordering_sequence) == len(q["items"]) and action_btn.collidepoint(mouse_pos):
                self._submit_answer()

        elif qtype == "matching":
            for idx in range(len(q["pairs"])):
                l_rect = pygame.Rect(205, 240 + idx * 76, 360, 58)
                r_rect = pygame.Rect(715, 240 + idx * 76, 360, 58)
                if l_rect.collidepoint(mouse_pos):
                    self.audio.play_sfx("click")
                    self.matching_selected_left = idx
                    return
                if r_rect.collidepoint(mouse_pos) and self.matching_selected_left is not None:
                    self.audio.play_sfx("click")
                    self.matching_pairs_chosen[self.matching_selected_left] = idx
                    self.matching_selected_left = None
                    return
            if len(self.matching_pairs_chosen) == len(q["pairs"]) and action_btn.collidepoint(mouse_pos):
                self._submit_answer()

    def draw(self, surface, mouse_pos):
        # Dim backdrop
        dim = pygame.Surface((BASE_WIDTH, BASE_HEIGHT), pygame.SRCALPHA)
        dim.fill((46, 34, 68, 175))
        surface.blit(dim, (0, 0))

        panel = pygame.Rect(150, 56, 980, 608)
        pygame.draw.rect(surface, (110, 90, 140), panel.move(0, 6), border_radius=24)
        pygame.draw.rect(surface, COLOR_CREAM, panel, border_radius=24)
        pygame.draw.rect(surface, COLOR_OUTLINE, panel, width=3, border_radius=24)

        # Header ribbon
        header = pygame.Rect(panel.x, panel.y, panel.w, 68)
        pygame.draw.rect(surface, COLOR_PASTEL_PURPLE, header, border_top_left_radius=24, border_top_right_radius=24)
        pygame.draw.line(surface, COLOR_OUTLINE, (panel.x, header.bottom), (panel.right, header.bottom), 3)

        f_title = get_font("cartoon", 26)
        f_sub = get_font("bold", 18)
        f_body = get_font("regular", 20)
        f_btn = get_font("bold", 20)

        q = self.questions[self.current_idx]
        type_labels = {
            "multiple_choice": "Pilihan Ganda",
            "true_false": "Benar / Salah",
            "spot_suspicious": "Temukan Objek Mencurigakan",
            "matching": "Cocokkan Istilah",
            "ordering": "Susun Urutan Tindakan",
            "code_decode": "Pecahkan Kode Biner",
        }
        title_surf = f_title.render(
            f"Tantangan Kasus ({self.current_idx + 1}/{len(self.questions)}) - {type_labels.get(q['type'], 'Kuis')}",
            True, COLOR_TEXT_DARK
        )
        surface.blit(title_surf, (panel.x + 28, panel.y + 18))

        # Question text
        q_lines = wrap_text(q["question"], f_sub, 900)
        qy = panel.y + 84
        for line in q_lines:
            surface.blit(f_sub.render(line, True, COLOR_TEXT_DARK), (panel.x + 40, qy))
            qy += 28

        qtype = q["type"]
        if qtype == "code_decode":
            code_box = pygame.Rect(210, 194, 860, 42)
            pygame.draw.rect(surface, (58, 48, 86), code_box, border_radius=12)
            pygame.draw.rect(surface, COLOR_OUTLINE, code_box, width=2, border_radius=12)
            code_surf = get_font("mono", 22).render(q["prompt_code"], True, (162, 245, 206))
            surface.blit(code_surf, code_surf.get_rect(center=code_box.center))

        if qtype in ("multiple_choice", "true_false", "spot_suspicious", "code_decode"):
            y0 = 248 if qtype == "code_decode" else 205
            for idx, opt in enumerate(q["options"]):
                rect = pygame.Rect(210, y0 + idx * 52, 860, 44)
                selected = (self.selected_option == idx)
                hovered = rect.collidepoint(mouse_pos)
                if selected:
                    bg = COLOR_PASTEL_BLUE
                elif hovered:
                    bg = COLOR_PASTEL_PINK
                else:
                    bg = COLOR_WHITE
                pygame.draw.rect(surface, bg, rect, border_radius=14)
                pygame.draw.rect(surface, COLOR_OUTLINE, rect, width=2, border_radius=14)
                prefix = ["A", "B", "C", "D"][idx] if idx < 4 else str(idx + 1)
                txt = f"{prefix}.  {opt}"
                surface.blit(f_body.render(txt, True, COLOR_TEXT_DARK), (rect.x + 22, rect.y + 10))

        elif qtype == "ordering":
            hint = get_font("regular", 16).render("Klik langkah secara berurutan (1 -> 2 -> 3):", True, COLOR_TEXT_MUTED)
            surface.blit(hint, (210, 205))
            for idx, item in enumerate(q["items"]):
                rect = pygame.Rect(210, 235 + idx * 72, 860, 58)
                in_seq = idx in self.ordering_sequence
                bg = COLOR_PASTEL_MINT if in_seq else (COLOR_PASTEL_PINK if rect.collidepoint(mouse_pos) else COLOR_WHITE)
                pygame.draw.rect(surface, bg, rect, border_radius=14)
                pygame.draw.rect(surface, COLOR_OUTLINE, rect, width=2, border_radius=14)
                badge_txt = f"#{self.ordering_sequence.index(idx) + 1}" if in_seq else "?"
                badge = pygame.Rect(rect.x + 14, rect.y + 11, 44, 36)
                pygame.draw.rect(surface, COLOR_PASTEL_YELLOW, badge, border_radius=10)
                pygame.draw.rect(surface, COLOR_OUTLINE, badge, width=2, border_radius=10)
                bs = f_btn.render(badge_txt, True, COLOR_TEXT_DARK)
                surface.blit(bs, bs.get_rect(center=badge.center))
                surface.blit(f_body.render(item, True, COLOR_TEXT_DARK), (rect.x + 74, rect.y + 15))

            reset_btn = pygame.Rect(panel.x + 40, panel.bottom - 72, 160, 50)
            pygame.draw.rect(surface, COLOR_PASTEL_YELLOW, reset_btn, border_radius=14)
            pygame.draw.rect(surface, COLOR_OUTLINE, reset_btn, width=2, border_radius=14)
            rs = f_btn.render("Reset Urutan", True, COLOR_TEXT_DARK)
            surface.blit(rs, rs.get_rect(center=reset_btn.center))

        elif qtype == "matching":
            hint = get_font("regular", 16).render("Klik istilah di kiri, lalu klik pasangannya di kanan:", True, COLOR_TEXT_MUTED)
            surface.blit(hint, (205, 208))
            pair_colors = [COLOR_PASTEL_BLUE, COLOR_PASTEL_PINK, COLOR_PASTEL_MINT]
            for idx, pair in enumerate(q["pairs"]):
                left_label = list(pair.keys())[0]
                l_rect = pygame.Rect(205, 240 + idx * 76, 360, 58)
                if self.matching_selected_left == idx:
                    l_bg = COLOR_PASTEL_YELLOW
                elif idx in self.matching_pairs_chosen:
                    l_bg = pair_colors[idx % len(pair_colors)]
                else:
                    l_bg = COLOR_WHITE
                pygame.draw.rect(surface, l_bg, l_rect, border_radius=14)
                pygame.draw.rect(surface, COLOR_OUTLINE, l_rect, width=2, border_radius=14)
                ls = f_btn.render(left_label, True, COLOR_TEXT_DARK)
                surface.blit(ls, ls.get_rect(center=l_rect.center))

            for r_idx, right_label in enumerate(self.matching_right_items):
                r_rect = pygame.Rect(715, 240 + r_idx * 76, 360, 58)
                matched_l = None
                for l_i, r_i in self.matching_pairs_chosen.items():
                    if r_i == r_idx:
                        matched_l = l_i
                        break
                r_bg = pair_colors[matched_l % len(pair_colors)] if matched_l is not None else COLOR_WHITE
                pygame.draw.rect(surface, r_bg, r_rect, border_radius=14)
                pygame.draw.rect(surface, COLOR_OUTLINE, r_rect, width=2, border_radius=14)
                rs = f_body.render(right_label, True, COLOR_TEXT_DARK)
                surface.blit(rs, rs.get_rect(center=r_rect.center))

            # Connector lines
            for l_i, r_i in self.matching_pairs_chosen.items():
                p1 = (205 + 360, 240 + l_i * 76 + 29)
                p2 = (715, 240 + r_i * 76 + 29)
                pygame.draw.line(surface, COLOR_PURPLE_DEEP, p1, p2, 4)

        # Feedback box if answered
        action_btn = pygame.Rect(panel.centerx - 130, panel.bottom - 72, 260, 50)
        if self.feedback_state is not None:
            fb_rect = pygame.Rect(190, panel.bottom - 176, 900, 92)
            fb_bg = COLOR_PASTEL_MINT if self.feedback_state == "correct" else (255, 214, 218)
            pygame.draw.rect(surface, fb_bg, fb_rect, border_radius=16)
            pygame.draw.rect(surface, COLOR_OUTLINE, fb_rect, width=2, border_radius=16)
            hdr = "BENAR! Hebat, Detektif!" if self.feedback_state == "correct" else "KURANG TEPAT - Yuk Pelajari!"
            hdr_col = COLOR_MINT_DEEP if self.feedback_state == "correct" else COLOR_PINK_DEEP
            surface.blit(f_btn.render(hdr, True, hdr_col), (fb_rect.x + 20, fb_rect.y + 10))
            fy = fb_rect.y + 40
            for line in wrap_text(self.feedback_text, get_font("regular", 17), 860)[:3]:
                surface.blit(get_font("regular", 17).render(line, True, COLOR_TEXT_DARK), (fb_rect.x + 20, fy))
                fy += 21

            btn_label = "Lanjutkan >>" if self.feedback_state == "correct" else "Coba Lagi"
            btn_col = COLOR_PASTEL_BLUE if self.feedback_state == "correct" else COLOR_PASTEL_YELLOW
            pygame.draw.rect(surface, btn_col, action_btn, border_radius=16)
            pygame.draw.rect(surface, COLOR_OUTLINE, action_btn, width=3, border_radius=16)
            bs = f_btn.render(btn_label, True, COLOR_TEXT_DARK)
            surface.blit(bs, bs.get_rect(center=action_btn.center))
        else:
            ready = False
            if qtype in ("multiple_choice", "true_false", "spot_suspicious", "code_decode"):
                ready = self.selected_option is not None
            elif qtype == "ordering":
                ready = len(self.ordering_sequence) == len(q["items"])
            elif qtype == "matching":
                ready = len(self.matching_pairs_chosen) == len(q["pairs"])

            btn_col = COLOR_PASTEL_MINT if ready else (225, 220, 232)
            pygame.draw.rect(surface, btn_col, action_btn, border_radius=16)
            pygame.draw.rect(surface, COLOR_OUTLINE, action_btn, width=3, border_radius=16)
            bs = f_btn.render("Kirim Jawaban", True, COLOR_TEXT_DARK if ready else COLOR_TEXT_MUTED)
            surface.blit(bs, bs.get_rect(center=action_btn.center))
