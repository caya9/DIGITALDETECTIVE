"""
Playable Cartoon Detective Player with 4-directional movement, collision handling,
and sprite-sheet animation (idle, walk, investigate).
"""

import pygame
from settings import load_image, get_character_by_id


class Player:
    FRAME_W = 96
    FRAME_H = 112

    def __init__(self, x, y, character_id="detective_1"):
        self.x = float(x)
        self.y = float(y)
        self.speed = 275.0
        self.direction = "down"
        self.moving = False
        self.investigate_timer = 0.0
        self.anim_timer = 0.0
        self.frame_idx = 0

        self.character_id = character_id
        self.frames = {}
        self.set_character(character_id)

        # Foot hitbox for smooth top-down collision
        self.hitbox_w = 40
        self.hitbox_h = 26

    def set_character(self, character_id):
        self.character_id = character_id
        char_info = get_character_by_id(character_id)
        sheet = load_image(char_info["sheet"])
        row_names = ["idle", "walk_down", "walk_up", "walk_left", "walk_right", "investigate"]
        self.frames = {}
        for r, name in enumerate(row_names):
            self.frames[name] = []
            for c in range(4):
                rect = pygame.Rect(c * self.FRAME_W, r * self.FRAME_H, self.FRAME_W, self.FRAME_H)
                if rect.right <= sheet.get_width() and rect.bottom <= sheet.get_height():
                    self.frames[name].append(sheet.subsurface(rect))
                else:
                    fallback = pygame.Surface((self.FRAME_W, self.FRAME_H), pygame.SRCALPHA)
                    self.frames[name].append(fallback)

    def get_hitbox(self, nx=None, ny=None):
        px = self.x if nx is None else nx
        py = self.y if ny is None else ny
        return pygame.Rect(
            int(px - self.hitbox_w // 2),
            int(py + 20),
            self.hitbox_w,
            self.hitbox_h,
        )

    def get_center(self):
        return (self.x, self.y + 10)

    def trigger_investigate(self, duration=0.55):
        self.investigate_timer = duration

    def update(self, dt, keys, colliders, world_bounds):
        if self.investigate_timer > 0:
            self.investigate_timer = max(0.0, self.investigate_timer - dt)

        dx = 0.0
        dy = 0.0
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            dx -= 1.0
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            dx += 1.0
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            dy -= 1.0
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            dy += 1.0

        self.moving = (dx != 0.0 or dy != 0.0)
        if self.moving:
            length = (dx * dx + dy * dy) ** 0.5
            dx /= length
            dy /= length

            if abs(dx) > abs(dy):
                self.direction = "right" if dx > 0 else "left"
            else:
                self.direction = "down" if dy > 0 else "up"

            # Move X and resolve collision
            new_x = self.x + dx * self.speed * dt
            hb_x = self.get_hitbox(nx=new_x, ny=self.y)
            if world_bounds.contains(hb_x) and not any(hb_x.colliderect(c) for c in colliders):
                self.x = new_x

            # Move Y and resolve collision
            new_y = self.y + dy * self.speed * dt
            hb_y = self.get_hitbox(nx=self.x, ny=new_y)
            if world_bounds.contains(hb_y) and not any(hb_y.colliderect(c) for c in colliders):
                self.y = new_y

        # Update animation frame
        self.anim_timer += dt
        if self.investigate_timer > 0:
            if self.anim_timer >= 0.14:
                self.anim_timer = 0.0
                self.frame_idx = (self.frame_idx + 1) % 4
        elif self.moving:
            if self.anim_timer >= 0.12:
                self.anim_timer = 0.0
                self.frame_idx = (self.frame_idx + 1) % 4
        else:
            if self.anim_timer >= 0.45:
                self.anim_timer = 0.0
                self.frame_idx = (self.frame_idx + 1) % 4

    def draw(self, surface, cam_x, cam_y):
        if self.investigate_timer > 0:
            anim_key = "investigate"
        elif self.moving:
            anim_key = f"walk_{self.direction}"
        else:
            anim_key = "idle"
        frames = self.frames.get(anim_key, self.frames["idle"])
        sprite = frames[self.frame_idx % len(frames)]
        draw_x = int(self.x - self.FRAME_W // 2 - cam_x)
        draw_y = int(self.y - self.FRAME_H // 2 - cam_y)
        surface.blit(sprite, (draw_x, draw_y))
