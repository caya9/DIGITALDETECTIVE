"""
NPC system and interactive Dialogue Box for Digital Detective: Mystery of Cyber Town.
"""

import math
import os
import pygame
from settings import (
    IMAGES_DIR, BASE_WIDTH, BASE_HEIGHT, load_image, get_font,
    COLOR_CREAM, COLOR_PASTEL_PINK, COLOR_PASTEL_PURPLE, COLOR_PASTEL_BLUE,
    COLOR_TEXT_DARK, COLOR_TEXT_MUTED, COLOR_OUTLINE, COLOR_WHITE
)
from quiz import wrap_text


NPC_DATA = {
    "chief_nova": {
        "name": "Chief Nova",
        "role": "Kepala Digital Detective Agency",
        "sprite": os.path.join(IMAGES_DIR, "npc", "chief_nova.png"),
        "portrait": os.path.join(IMAGES_DIR, "npc", "chief_nova_portrait.png"),
    },
    "lily": {
        "name": "Lily",
        "role": "Siswi Cyber Town (Korban Kasus 1)",
        "sprite": os.path.join(IMAGES_DIR, "npc", "lily.png"),
        "portrait": os.path.join(IMAGES_DIR, "npc", "lily_portrait.png"),
    },
    "maya": {
        "name": "Maya",
        "role": "Warga Cyber Town (Korban Kasus 2)",
        "sprite": os.path.join(IMAGES_DIR, "npc", "maya.png"),
        "portrait": os.path.join(IMAGES_DIR, "npc", "maya_portrait.png"),
    },
    "leo_student": {
        "name": "Leo",
        "role": "Mahasiswa (Pemilik Komputer Kasus 3)",
        "sprite": os.path.join(IMAGES_DIR, "npc", "leo_student.png"),
        "portrait": os.path.join(IMAGES_DIR, "npc", "leo_student_portrait.png"),
    },
    "dr_byte": {
        "name": "Dr. Byte",
        "role": "Peneliti Cyber Research Lab (Kasus 4)",
        "sprite": os.path.join(IMAGES_DIR, "npc", "dr_byte.png"),
        "portrait": os.path.join(IMAGES_DIR, "npc", "dr_byte_portrait.png"),
    },
    "agent_cipher": {
        "name": "Agent Cipher",
        "role": "Karakter Misterius (Kasus 5)",
        "sprite": os.path.join(IMAGES_DIR, "npc", "agent_cipher.png"),
        "portrait": os.path.join(IMAGES_DIR, "npc", "agent_cipher_portrait.png"),
    },
}


class NPC:
    FRAME_W = 96
    FRAME_H = 112

    def __init__(self, npc_id, x, y, lines):
        self.npc_id = npc_id
        self.info = NPC_DATA[npc_id]
        self.name = self.info["name"]
        self.role = self.info["role"]
        self.x = float(x)
        self.y = float(y)
        self.lines = lines
        self.talked = False

        sheet = load_image(self.info["sprite"])
        self.frames = [
            sheet.subsurface(pygame.Rect(0, 0, self.FRAME_W, self.FRAME_H)),
            sheet.subsurface(pygame.Rect(self.FRAME_W, 0, self.FRAME_W, self.FRAME_H)),
        ]
        self.anim_timer = 0.0
        self.frame_idx = 0
        self.collider = pygame.Rect(int(self.x - 20), int(self.y + 18), 40, 26)

    def get_center(self):
        return (self.x, self.y + 10)

    def update(self, dt):
        self.anim_timer += dt
        if self.anim_timer >= 0.85:
            self.anim_timer = 0.0
            self.frame_idx = (self.frame_idx + 1) % len(self.frames)

    def draw(self, surface, cam_x, cam_y, time_acc=0.0):
        sprite = self.frames[self.frame_idx]
        dx = int(self.x - self.FRAME_W // 2 - cam_x)
        dy = int(self.y - self.FRAME_H // 2 - cam_y)
        surface.blit(sprite, (dx, dy))

        # Name tag
        f_tag = get_font("bold", 14)
        tag = f_tag.render(self.name, True, COLOR_TEXT_DARK)
        tag_rect = tag.get_rect(center=(int(self.x - cam_x), dy - 8))
        pill = tag_rect.inflate(14, 6)
        pygame.draw.rect(surface, COLOR_CREAM, pill, border_radius=10)
        pygame.draw.rect(surface, COLOR_OUTLINE, pill, width=2, border_radius=10)
        surface.blit(tag, tag_rect)

        # Floating "!" indicator if not talked yet
        if not self.talked:
            bob = math.sin(time_acc * 4.5) * 4
            bx = int(self.x - cam_x)
            by = int(dy - 30 + bob)
            pygame.draw.circle(surface, COLOR_PASTEL_PINK, (bx, by), 12)
            pygame.draw.circle(surface, COLOR_OUTLINE, (bx, by), 12, 2)
            exc = get_font("bold", 16).render("!", True, COLOR_TEXT_DARK)
            surface.blit(exc, exc.get_rect(center=(bx, by)))


class DialogueBox:
    def __init__(self, audio):
        self.audio = audio
        self.active = False
        self.npc = None
        self.lines = []
        self.index = 0
        self.char_progress = 0.0
        self.portrait = None
        self.on_finish = None

    def start(self, npc, custom_lines=None, on_finish=None):
        self.active = True
        self.npc = npc
        npc.talked = True
        self.lines = custom_lines if custom_lines else npc.lines
        self.index = 0
        self.char_progress = 0.0
        self.portrait = load_image(npc.info["portrait"], (140, 155))
        self.on_finish = on_finish
        self.audio.play_sfx("click")

    def advance(self):
        if not self.active:
            return
        full_text = self.lines[self.index]
        if self.char_progress < len(full_text):
            self.char_progress = float(len(full_text))
            return
        self.audio.play_sfx("click")
        if self.index + 1 < len(self.lines):
            self.index += 1
            self.char_progress = 0.0
        else:
            self.active = False
            if self.on_finish:
                cb = self.on_finish
                self.on_finish = None
                cb()

    def handle_event(self, event, mouse_pos):
        if not self.active:
            return
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_e):
            self.advance()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            box = pygame.Rect(110, BASE_HEIGHT - 210, BASE_WIDTH - 220, 178)
            if box.collidepoint(mouse_pos):
                self.advance()

    def update(self, dt):
        if not self.active:
            return
        full_text = self.lines[self.index]
        if self.char_progress < len(full_text):
            self.char_progress = min(float(len(full_text)), self.char_progress + dt * 55.0)

    def draw(self, surface):
        if not self.active or not self.npc:
            return
        box = pygame.Rect(110, BASE_HEIGHT - 210, BASE_WIDTH - 220, 178)
        pygame.draw.rect(surface, (96, 78, 128), box.move(0, 5), border_radius=22)
        pygame.draw.rect(surface, COLOR_CREAM, box, border_radius=22)
        pygame.draw.rect(surface, COLOR_OUTLINE, box, width=3, border_radius=22)

        # Portrait card
        p_rect = pygame.Rect(box.x + 18, box.y + 12, 150, 154)
        pygame.draw.rect(surface, COLOR_PASTEL_PURPLE, p_rect, border_radius=16)
        pygame.draw.rect(surface, COLOR_OUTLINE, p_rect, width=2, border_radius=16)
        surface.blit(self.portrait, (p_rect.x + 5, p_rect.y))

        # Name & role pill
        f_name = get_font("cartoon", 22)
        f_role = get_font("regular", 15)
        f_body = get_font("regular", 20)

        surface.blit(f_name.render(self.npc.name, True, COLOR_TEXT_DARK), (box.x + 190, box.y + 16))
        surface.blit(f_role.render(self.npc.role, True, COLOR_TEXT_MUTED), (box.x + 190, box.y + 44))

        visible_text = self.lines[self.index][:int(self.char_progress)]
        ty = box.y + 76
        for line in wrap_text(visible_text, f_body, box.w - 220)[:3]:
            surface.blit(f_body.render(line, True, COLOR_TEXT_DARK), (box.x + 190, ty))
            ty += 28

        hint_txt = f"({self.index + 1}/{len(self.lines)}) Tekan E / Spasi / Klik untuk lanjut >>"
        hs = get_font("bold", 14).render(hint_txt, True, COLOR_TEXT_MUTED)
        surface.blit(hs, (box.right - hs.get_width() - 22, box.bottom - 28))
