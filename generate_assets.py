"""
Offline Asset Generator for Digital Detective: Mystery of Cyber Town.
Generates high-quality 2D cartoon PNG sprites (supersampled 3x with LANCZOS),
backgrounds, icons, UI buttons, and WAV music/sound effects locally.
"""

import math
import os
import wave
import struct
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMG_DIR = os.path.join(BASE_DIR, "assets", "images")
AUDIO_DIR = os.path.join(BASE_DIR, "assets", "audio")


def ensure_dirs():
    for sub in [
        "characters", "npc", "backgrounds", "objects", "evidence", "buttons"
    ]:
        os.makedirs(os.path.join(IMG_DIR, sub), exist_ok=True)
    for sub in ["music", "sound_effects"]:
        os.makedirs(os.path.join(AUDIO_DIR, sub), exist_ok=True)


def aa_canvas(w, h, scale=3):
    img = Image.new("RGBA", (w * scale, h * scale), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    return img, draw, scale


def finish_aa(img, w, h):
    return img.resize((w, h), Image.Resampling.LANCZOS)


def darken(color, factor=0.72):
    r, g, b = color[:3]
    a = color[3] if len(color) > 3 else 255
    return (max(0, int(r * factor)), max(0, int(g * factor)), max(0, int(b * factor)), a)


def lighten(color, factor=1.22):
    r, g, b = color[:3]
    a = color[3] if len(color) > 3 else 255
    return (min(255, int(r * factor + 22)), min(255, int(g * factor + 22)), min(255, int(b * factor + 22)), a)


def draw_rounded_rect(draw, xy, radius, fill, outline=None, width=3):
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)


def draw_magnifying_glass(draw, cx, cy, s, angle_deg=-35, glass_scale=1.0):
    rad = math.radians(angle_deg)
    r_lens = int(10 * s * glass_scale)
    handle_len = int(15 * s * glass_scale)
    hx = cx + math.cos(rad + math.pi * 0.75) * (r_lens + handle_len)
    hy = cy + math.sin(rad + math.pi * 0.75) * (r_lens + handle_len)
    sx = cx + math.cos(rad + math.pi * 0.75) * r_lens
    sy = cy + math.sin(rad + math.pi * 0.75) * r_lens

    outline = (62, 46, 74, 255)
    # Handle
    draw.line([(sx, sy), (hx, hy)], fill=outline, width=int(6 * s * glass_scale))
    draw.line([(sx, sy), (hx, hy)], fill=(176, 116, 78, 255), width=int(3.5 * s * glass_scale))
    # Rim
    draw.ellipse(
        [cx - r_lens - int(2.5 * s), cy - r_lens - int(2.5 * s),
         cx + r_lens + int(2.5 * s), cy + r_lens + int(2.5 * s)],
        fill=(242, 198, 92, 255), outline=outline, width=int(2.2 * s)
    )
    # Lens
    draw.ellipse(
        [cx - r_lens, cy - r_lens, cx + r_lens, cy + r_lens],
        fill=(182, 236, 255, 225), outline=outline, width=int(1.8 * s)
    )
    # Lens shine
    draw.arc(
        [cx - r_lens + int(3 * s), cy - r_lens + int(3 * s),
         cx + r_lens - int(3 * s), cy + r_lens - int(3 * s)],
        start=200, end=270, fill=(255, 255, 255, 240), width=int(2.5 * s)
    )


def draw_cartoon_human(
    draw, cx, cy, s,
    direction="down",
    walk_phase=0.0,
    investigate=False,
    skin=(255, 222, 196, 255),
    hair_color=(98, 64, 58, 255),
    coat_color=(244, 214, 168, 255),
    accent_color=(135, 196, 245, 255),
    pants_color=(84, 92, 128, 255),
    hat_type="deerstalker",
    hat_color=(214, 174, 122, 255),
    has_glasses=False,
    has_headphones=False,
    has_labcoat=False,
    has_hood=False,
    hold_magnifier=True,
    expression="happy",
    blink=False,
):
    outline = (58, 44, 72, 255)
    ow = max(2, int(2.2 * s))
    bob = int(math.sin(walk_phase * 2) * 2.2 * s) if walk_phase != 0 else 0
    if investigate:
        bob = int(4 * s)

    # Soft ground shadow
    draw.ellipse(
        [cx - int(20 * s), cy + int(36 * s), cx + int(20 * s), cy + int(45 * s)],
        fill=(68, 56, 92, 65)
    )

    leg_swing = math.sin(walk_phase) * 7 * s if walk_phase != 0 else 0
    arm_swing = math.sin(walk_phase) * 6 * s if walk_phase != 0 else 0

    body_y = cy + int(4 * s) + bob
    head_cy = cy - int(22 * s) + bob

    if direction in ("down", "up"):
        # Legs & Boots
        left_leg_y = body_y + int(20 * s) + int(max(0, leg_swing * 0.4))
        right_leg_y = body_y + int(20 * s) + int(max(0, -leg_swing * 0.4))
        # Left leg
        draw_rounded_rect(draw, [cx - int(11 * s), body_y + int(12 * s), cx - int(3 * s), left_leg_y + int(11 * s)],
                          int(3 * s), pants_color, outline, ow)
        draw_rounded_rect(draw, [cx - int(13 * s), left_leg_y + int(7 * s), cx - int(2 * s), left_leg_y + int(14 * s)],
                          int(3 * s), (92, 62, 54, 255), outline, ow)
        # Right leg
        draw_rounded_rect(draw, [cx + int(3 * s), body_y + int(12 * s), cx + int(11 * s), right_leg_y + int(11 * s)],
                          int(3 * s), pants_color, outline, ow)
        draw_rounded_rect(draw, [cx + int(2 * s), right_leg_y + int(7 * s), cx + int(13 * s), right_leg_y + int(14 * s)],
                          int(3 * s), (92, 62, 54, 255), outline, ow)

        # Back arm if walking up
        # Torso / Detective Coat
        coat_w = int(16 * s)
        coat_top = body_y - int(8 * s)
        coat_bot = body_y + int(18 * s)
        draw.polygon([
            (cx - int(12 * s), coat_top),
            (cx + int(12 * s), coat_top),
            (cx + coat_w, coat_bot),
            (cx - coat_w, coat_bot),
        ], fill=coat_color)
        draw.line([
            (cx - int(12 * s), coat_top),
            (cx + int(12 * s), coat_top),
            (cx + coat_w, coat_bot),
            (cx - coat_w, coat_bot),
            (cx - int(12 * s), coat_top),
        ], fill=outline, width=ow)

        if direction == "down":
            # Inner shirt / V-neck / Scarf
            draw.polygon([
                (cx - int(7 * s), coat_top),
                (cx + int(7 * s), coat_top),
                (cx, coat_top + int(11 * s)),
            ], fill=accent_color, outline=outline)
            # Coat lapels
            draw.line([(cx - int(7 * s), coat_top), (cx - int(2 * s), coat_top + int(11 * s))], fill=outline, width=ow)
            draw.line([(cx + int(7 * s), coat_top), (cx + int(2 * s), coat_top + int(11 * s))], fill=outline, width=ow)
            # Belt
            draw_rounded_rect(draw, [cx - int(14 * s), coat_top + int(14 * s), cx + int(14 * s), coat_top + int(18 * s)],
                              int(2 * s), darken(coat_color, 0.65), outline, max(1, ow - 1))
            draw_rounded_rect(draw, [cx - int(3 * s), coat_top + int(13 * s), cx + int(3 * s), coat_top + int(19 * s)],
                              int(1 * s), (245, 210, 105, 255), outline, max(1, ow - 1))
            if has_labcoat:
                draw_rounded_rect(draw, [cx + int(4 * s), coat_top + int(6 * s), cx + int(11 * s), coat_top + int(13 * s)],
                                  int(2 * s), lighten(coat_color), outline, max(1, ow - 1))
        else:
            # Back cape / collar detail
            draw_rounded_rect(draw, [cx - int(13 * s), coat_top, cx + int(13 * s), coat_top + int(9 * s)],
                              int(4 * s), darken(coat_color, 0.88), outline, ow)

        # Left & Right Arms
        l_arm_y = coat_top + int(2 * s) + int(arm_swing * 0.4)
        r_arm_y = coat_top + int(2 * s) - int(arm_swing * 0.4)
        draw_rounded_rect(draw, [cx - int(19 * s), l_arm_y, cx - int(11 * s), l_arm_y + int(16 * s)],
                          int(4 * s), coat_color, outline, ow)
        draw.ellipse([cx - int(18 * s), l_arm_y + int(13 * s), cx - int(11 * s), l_arm_y + int(20 * s)],
                     fill=skin, outline=outline, width=ow)

        if investigate:
            # Right arm raised holding magnifier near center-right
            draw_rounded_rect(draw, [cx + int(10 * s), coat_top - int(2 * s), cx + int(22 * s), coat_top + int(7 * s)],
                              int(4 * s), coat_color, outline, ow)
            draw.ellipse([cx + int(18 * s), coat_top - int(2 * s), cx + int(25 * s), coat_top + int(5 * s)],
                         fill=skin, outline=outline, width=ow)
        else:
            draw_rounded_rect(draw, [cx + int(11 * s), r_arm_y, cx + int(19 * s), r_arm_y + int(16 * s)],
                              int(4 * s), coat_color, outline, ow)
            draw.ellipse([cx + int(11 * s), r_arm_y + int(13 * s), cx + int(18 * s), r_arm_y + int(20 * s)],
                         fill=skin, outline=outline, width=ow)

        # Neck
        draw_rounded_rect(draw, [cx - int(4 * s), head_cy + int(13 * s), cx + int(4 * s), coat_top + int(3 * s)],
                          int(2 * s), darken(skin, 0.92), outline, max(1, ow - 1))

        # Head
        r_head = int(17 * s)
        if direction == "up":
            draw.ellipse([cx - r_head, head_cy - r_head, cx + r_head, head_cy + r_head],
                         fill=hair_color, outline=outline, width=ow)
            # Ears peeking
            draw.ellipse([cx - r_head - int(2 * s), head_cy - int(2 * s), cx - r_head + int(4 * s), head_cy + int(6 * s)],
                         fill=skin, outline=outline, width=ow)
            draw.ellipse([cx + r_head - int(4 * s), head_cy - int(2 * s), cx + r_head + int(2 * s), head_cy + int(6 * s)],
                         fill=skin, outline=outline, width=ow)
        else:
            # Back hair
            draw.ellipse([cx - r_head - int(2 * s), head_cy - r_head - int(1 * s),
                          cx + r_head + int(2 * s), head_cy + r_head - int(1 * s)],
                         fill=hair_color, outline=outline, width=ow)
            # Ears
            draw.ellipse([cx - r_head - int(2 * s), head_cy - int(2 * s), cx - r_head + int(4 * s), head_cy + int(6 * s)],
                         fill=skin, outline=outline, width=ow)
            draw.ellipse([cx + r_head - int(4 * s), head_cy - int(2 * s), cx + r_head + int(2 * s), head_cy + int(6 * s)],
                         fill=skin, outline=outline, width=ow)
            # Face
            draw.ellipse([cx - r_head + int(1 * s), head_cy - r_head + int(2 * s),
                          cx + r_head - int(1 * s), head_cy + r_head - int(1 * s)],
                         fill=skin, outline=outline, width=ow)
            # Bangs / front hair
            draw.pieslice([cx - r_head, head_cy - r_head - int(1 * s), cx + r_head, head_cy + int(2 * s)],
                          start=185, end=355, fill=hair_color, outline=outline, width=ow)
            # Cheek blush
            draw.ellipse([cx - int(12 * s), head_cy + int(3 * s), cx - int(6 * s), head_cy + int(7 * s)],
                         fill=(255, 165, 175, 160))
            draw.ellipse([cx + int(6 * s), head_cy + int(3 * s), cx + int(12 * s), head_cy + int(7 * s)],
                         fill=(255, 165, 175, 160))
            # Eyes
            eye_y = head_cy + int(1 * s)
            for ex in (cx - int(6 * s), cx + int(6 * s)):
                if blink:
                    draw.arc([ex - int(3 * s), eye_y - int(1 * s), ex + int(3 * s), eye_y + int(3 * s)],
                             start=0, end=180, fill=outline, width=ow)
                else:
                    draw.ellipse([ex - int(3.2 * s), eye_y - int(4 * s), ex + int(3.2 * s), eye_y + int(4 * s)],
                                 fill=(45, 36, 62, 255))
                    draw.ellipse([ex - int(1.6 * s), eye_y - int(2.6 * s), ex + int(0.8 * s), eye_y - int(0.2 * s)],
                                 fill=(255, 255, 255, 255))
            # Cute nose
            draw.arc([cx - int(1.5 * s), head_cy + int(3 * s), cx + int(1.5 * s), head_cy + int(6 * s)],
                     start=20, end=160, fill=darken(skin, 0.72), width=max(1, int(1.5 * s)))
            # Mouth / Expression
            if expression == "happy":
                draw.arc([cx - int(4 * s), head_cy + int(5 * s), cx + int(4 * s), head_cy + int(11 * s)],
                         start=15, end=165, fill=outline, width=ow)
            elif expression == "worried":
                draw.arc([cx - int(4 * s), head_cy + int(8 * s), cx + int(4 * s), head_cy + int(13 * s)],
                         start=200, end=340, fill=outline, width=ow)
            elif expression == "curious":
                draw.ellipse([cx - int(2 * s), head_cy + int(7 * s), cx + int(2 * s), head_cy + int(11 * s)],
                             fill=(210, 110, 120, 255), outline=outline, width=max(1, ow - 1))
            else:  # mysterious smirk
                draw.arc([cx - int(3 * s), head_cy + int(6 * s), cx + int(5 * s), head_cy + int(10 * s)],
                         start=10, end=140, fill=outline, width=ow)

            if has_glasses:
                for gx in (cx - int(6 * s), cx + int(6 * s)):
                    draw.ellipse([gx - int(5 * s), eye_y - int(5 * s), gx + int(5 * s), eye_y + int(5 * s)],
                                 outline=(75, 58, 110, 255), width=max(2, int(1.8 * s)))
                draw.line([(cx - int(1 * s), eye_y), (cx + int(1 * s), eye_y)], fill=(75, 58, 110, 255), width=max(2, int(1.6 * s)))

        # Hat / Hood / Headphones
        if has_headphones:
            draw.arc([cx - r_head - int(3 * s), head_cy - r_head - int(4 * s),
                      cx + r_head + int(3 * s), head_cy + r_head - int(4 * s)],
                     start=185, end=355, fill=(92, 165, 240, 255), width=int(4 * s))
            draw_rounded_rect(draw, [cx - r_head - int(5 * s), head_cy - int(4 * s), cx - r_head + int(2 * s), head_cy + int(7 * s)],
                              int(3 * s), (255, 145, 185, 255), outline, ow)
            draw_rounded_rect(draw, [cx + r_head - int(2 * s), head_cy - int(4 * s), cx + r_head + int(5 * s), head_cy + int(7 * s)],
                              int(3 * s), (255, 145, 185, 255), outline, ow)

        if hat_type == "deerstalker":
            # Classic detective hat with front visor & dome
            draw.pieslice([cx - r_head - int(1 * s), head_cy - r_head - int(7 * s),
                           cx + r_head + int(1 * s), head_cy + int(2 * s)],
                          start=180, end=360, fill=hat_color, outline=outline, width=ow)
            # Ribbon
            draw_rounded_rect(draw, [cx - r_head, head_cy - int(11 * s), cx + r_head, head_cy - int(6 * s)],
                              int(2 * s), accent_color, outline, max(1, ow - 1))
            # Visor brim
            draw.ellipse([cx - r_head - int(4 * s), head_cy - int(10 * s), cx + r_head + int(4 * s), head_cy - int(3 * s)],
                         fill=darken(hat_color, 0.85), outline=outline, width=ow)
        elif hat_type == "beret":
            draw.ellipse([cx - r_head - int(4 * s), head_cy - r_head - int(6 * s),
                          cx + r_head + int(4 * s), head_cy - int(4 * s)],
                         fill=hat_color, outline=outline, width=ow)
            draw.line([(cx, head_cy - r_head - int(6 * s)), (cx + int(2 * s), head_cy - r_head - int(9 * s))],
                      fill=outline, width=ow)
        elif hat_type == "cap":
            draw.pieslice([cx - r_head, head_cy - r_head - int(5 * s),
                           cx + r_head, head_cy + int(1 * s)],
                          start=180, end=360, fill=hat_color, outline=outline, width=ow)
            draw_rounded_rect(draw, [cx - r_head - int(3 * s), head_cy - int(9 * s), cx + r_head + int(3 * s), head_cy - int(4 * s)],
                              int(3 * s), darken(hat_color, 0.82), outline, ow)
        elif hat_type == "goggles":
            draw_rounded_rect(draw, [cx - r_head, head_cy - int(14 * s), cx + r_head, head_cy - int(7 * s)],
                              int(3 * s), (110, 95, 130, 255), outline, ow)
            for gx in (cx - int(6 * s), cx + int(6 * s)):
                draw.ellipse([gx - int(5 * s), head_cy - int(16 * s), gx + int(5 * s), head_cy - int(6 * s)],
                             fill=(170, 235, 255, 255), outline=outline, width=ow)
        elif has_hood:
            draw.arc([cx - r_head - int(4 * s), head_cy - r_head - int(5 * s),
                      cx + r_head + int(4 * s), head_cy + r_head + int(2 * s)],
                     start=160, end=380, fill=coat_color, width=int(6 * s))

        # Magnifying glass
        if hold_magnifier and direction != "up":
            if investigate:
                draw_magnifying_glass(draw, cx + int(24 * s), coat_top - int(8 * s), s, angle_deg=-55, glass_scale=1.15)
            else:
                draw_magnifying_glass(draw, cx + int(18 * s), r_arm_y + int(12 * s), s, angle_deg=-25, glass_scale=0.9)

    else:
        # Side profile: left or right
        flip = -1 if direction == "left" else 1
        # Back leg
        draw_rounded_rect(draw, [cx - int(4 * s) - int(leg_swing * 0.5), body_y + int(12 * s),
                                 cx + int(5 * s) - int(leg_swing * 0.5), body_y + int(31 * s)],
                          int(3 * s), darken(pants_color, 0.85), outline, ow)
        draw_rounded_rect(draw, [cx - int(4 * s) - int(leg_swing * 0.5) + (int(2 * s) if flip < 0 else 0), body_y + int(27 * s),
                                 cx + int(7 * s) - int(leg_swing * 0.5), body_y + int(34 * s)],
                          int(3 * s), (78, 52, 46, 255), outline, ow)
        # Front leg
        draw_rounded_rect(draw, [cx - int(5 * s) + int(leg_swing * 0.6), body_y + int(12 * s),
                                 cx + int(4 * s) + int(leg_swing * 0.6), body_y + int(31 * s)],
                          int(3 * s), pants_color, outline, ow)
        draw_rounded_rect(draw, [cx - int(5 * s) + int(leg_swing * 0.6), body_y + int(27 * s),
                                 cx + int(7 * s) + int(leg_swing * 0.6), body_y + int(34 * s)],
                          int(3 * s), (96, 66, 56, 255), outline, ow)

        coat_top = body_y - int(8 * s)
        coat_bot = body_y + int(18 * s)
        # Torso
        draw_rounded_rect(draw, [cx - int(11 * s), coat_top, cx + int(11 * s), coat_bot],
                          int(6 * s), coat_color, outline, ow)
        # Scarf accent
        draw_rounded_rect(draw, [cx - int(9 * s), coat_top, cx + int(9 * s), coat_top + int(6 * s)],
                          int(3 * s), accent_color, outline, max(1, ow - 1))
        # Belt
        draw_rounded_rect(draw, [cx - int(11 * s), coat_top + int(13 * s), cx + int(11 * s), coat_top + int(17 * s)],
                          int(2 * s), darken(coat_color, 0.68), outline, max(1, ow - 1))

        # Head side
        r_head = int(16 * s)
        draw.ellipse([cx - r_head, head_cy - r_head, cx + r_head, head_cy + r_head],
                     fill=skin, outline=outline, width=ow)
        # Hair covering back of head
        if flip == 1:
            draw.pieslice([cx - r_head - int(1 * s), head_cy - r_head - int(1 * s),
                           cx + r_head + int(1 * s), head_cy + r_head],
                          start=95, end=295, fill=hair_color, outline=outline, width=ow)
        else:
            draw.pieslice([cx - r_head - int(1 * s), head_cy - r_head - int(1 * s),
                           cx + r_head + int(1 * s), head_cy + r_head],
                          start=245, end=85, fill=hair_color, outline=outline, width=ow)

        # Eye & smile on facing side
        ex = cx + flip * int(7 * s)
        eye_y = head_cy + int(1 * s)
        if blink:
            draw.arc([ex - int(3 * s), eye_y, ex + int(3 * s), eye_y + int(3 * s)], start=0, end=180, fill=outline, width=ow)
        else:
            draw.ellipse([ex - int(2.6 * s), eye_y - int(3.8 * s), ex + int(2.6 * s), eye_y + int(3.8 * s)],
                         fill=(45, 36, 62, 255))
            draw.ellipse([ex - int(1 * s), eye_y - int(2.2 * s), ex + int(1 * s), eye_y - int(0.2 * s)],
                         fill=(255, 255, 255, 255))
        # Small nose bump
        nx = cx + flip * int(15 * s)
        draw.ellipse([nx - int(2 * s), head_cy + int(2 * s), nx + int(2 * s), head_cy + int(6 * s)],
                     fill=skin, outline=outline, width=max(1, ow - 1))
        # Smile
        draw.arc([cx + flip * int(5 * s) - int(4 * s), head_cy + int(5 * s),
                  cx + flip * int(9 * s) + int(4 * s), head_cy + int(10 * s)],
                 start=15, end=165, fill=outline, width=ow)

        # Hat
        if hat_type == "deerstalker":
            draw.pieslice([cx - r_head - int(1 * s), head_cy - r_head - int(6 * s),
                           cx + r_head + int(1 * s), head_cy + int(1 * s)],
                          start=180, end=360, fill=hat_color, outline=outline, width=ow)
            brim_x1 = cx - r_head - (int(6 * s) if flip < 0 else int(1 * s))
            brim_x2 = cx + r_head + (int(6 * s) if flip > 0 else int(1 * s))
            draw_rounded_rect(draw, [brim_x1, head_cy - int(9 * s), brim_x2, head_cy - int(4 * s)],
                              int(2 * s), darken(hat_color, 0.85), outline, ow)
        elif hat_type == "beret":
            draw.ellipse([cx - r_head - int(3 * s), head_cy - r_head - int(6 * s),
                          cx + r_head + int(3 * s), head_cy - int(4 * s)],
                         fill=hat_color, outline=outline, width=ow)
        elif hat_type == "cap":
            draw.pieslice([cx - r_head, head_cy - r_head - int(5 * s),
                           cx + r_head, head_cy + int(1 * s)],
                          start=180, end=360, fill=hat_color, outline=outline, width=ow)
            brim_x1 = cx - r_head - (int(7 * s) if flip < 0 else 0)
            brim_x2 = cx + r_head + (int(7 * s) if flip > 0 else 0)
            draw_rounded_rect(draw, [brim_x1, head_cy - int(8 * s), brim_x2, head_cy - int(4 * s)],
                              int(2 * s), darken(hat_color, 0.82), outline, ow)

        # Front Arm + Magnifier
        arm_dx = int(arm_swing * 0.5)
        draw_rounded_rect(draw, [cx - int(4 * s) + arm_dx, coat_top + int(3 * s),
                                 cx + int(5 * s) + arm_dx, coat_top + int(18 * s)],
                          int(4 * s), coat_color, outline, ow)
        draw.ellipse([cx - int(3 * s) + arm_dx, coat_top + int(15 * s),
                      cx + int(4 * s) + arm_dx, coat_top + int(22 * s)],
                     fill=skin, outline=outline, width=ow)
        if hold_magnifier:
            draw_magnifying_glass(draw, cx + flip * int(14 * s) + arm_dx, coat_top + int(12 * s),
                                  s, angle_deg=(-35 if flip > 0 else -145), glass_scale=0.85)


def generate_detectives():
    configs = [
        {
            "id": "detective_1",
            "hair_color": (104, 68, 52, 255),
            "coat_color": (244, 214, 168, 255),
            "accent_color": (132, 198, 248, 255),
            "pants_color": (86, 94, 130, 255),
            "hat_type": "deerstalker",
            "hat_color": (220, 182, 130, 255),
        },
        {
            "id": "detective_2",
            "hair_color": (92, 54, 118, 255),
            "coat_color": (222, 186, 245, 255),
            "accent_color": (255, 165, 198, 255),
            "pants_color": (74, 72, 112, 255),
            "hat_type": "beret",
            "hat_color": (245, 136, 178, 255),
        },
        {
            "id": "detective_3",
            "hair_color": (232, 178, 86, 255),
            "coat_color": (152, 218, 246, 255),
            "accent_color": (255, 232, 164, 255),
            "pants_color": (72, 92, 122, 255),
            "hat_type": "cap",
            "hat_color": (110, 165, 224, 255),
        },
    ]

    fw, fh = 96, 112
    cols, rows = 4, 6
    for cfg in configs:
        sheet = Image.new("RGBA", (fw * cols, fh * rows), (0, 0, 0, 0))
        row_dirs = ["down", "down", "up", "left", "right", "down"]
        for r in range(rows):
            for c in range(cols):
                img, draw, s = aa_canvas(fw, fh, scale=3)
                d = row_dirs[r]
                is_inv = (r == 5)
                if r == 0:  # idle
                    phase = 0.0
                    blink = (c == 3)
                    expr = "happy"
                elif r == 5:  # investigate
                    phase = c * 0.6
                    blink = False
                    expr = "curious"
                else:  # walk
                    phase = (c / 4.0) * math.pi * 2.0
                    blink = False
                    expr = "happy"
                draw_cartoon_human(
                    draw, (fw // 2) * s, (fh // 2 + 6) * s, s * 1.05,
                    direction=d,
                    walk_phase=phase,
                    investigate=is_inv,
                    hair_color=cfg["hair_color"],
                    coat_color=cfg["coat_color"],
                    accent_color=cfg["accent_color"],
                    pants_color=cfg["pants_color"],
                    hat_type=cfg["hat_type"],
                    hat_color=cfg["hat_color"],
                    expression=expr,
                    blink=blink,
                )
                frame = finish_aa(img, fw, fh)
                sheet.paste(frame, (c * fw, r * fh))
        sheet.save(os.path.join(IMG_DIR, "characters", f"{cfg['id']}_sheet.png"))

        # High-res portrait for menus & dialogue
        pw, ph = 220, 260
        p_img, p_draw, s = aa_canvas(pw, ph, scale=3)
        draw_cartoon_human(
            p_draw, (pw // 2) * s, (ph // 2 + 12) * s, s * 2.35,
            direction="down",
            hair_color=cfg["hair_color"],
            coat_color=cfg["coat_color"],
            accent_color=cfg["accent_color"],
            pants_color=cfg["pants_color"],
            hat_type=cfg["hat_type"],
            hat_color=cfg["hat_color"],
            expression="happy",
        )
        finish_aa(p_img, pw, ph).save(os.path.join(IMG_DIR, "characters", f"{cfg['id']}_portrait.png"))


def generate_npcs():
    npcs = [
        {
            "id": "chief_nova",
            "hair_color": (190, 175, 220, 255),
            "coat_color": (138, 114, 198, 255),
            "accent_color": (255, 224, 130, 255),
            "pants_color": (66, 62, 98, 255),
            "hat_type": "none",
            "has_glasses": True,
            "expression": "happy",
        },
        {
            "id": "lily",
            "hair_color": (92, 56, 48, 255),
            "coat_color": (255, 175, 206, 255),
            "accent_color": (255, 244, 214, 255),
            "pants_color": (96, 108, 152, 255),
            "hat_type": "beret",
            "hat_color": (255, 214, 132, 255),
            "expression": "worried",
        },
        {
            "id": "maya",
            "hair_color": (56, 48, 72, 255),
            "coat_color": (146, 218, 205, 255),
            "accent_color": (255, 192, 210, 255),
            "pants_color": (82, 86, 116, 255),
            "hat_type": "none",
            "has_glasses": True,
            "expression": "curious",
        },
        {
            "id": "leo_student",
            "hair_color": (156, 98, 56, 255),
            "coat_color": (156, 198, 252, 255),
            "accent_color": (255, 240, 196, 255),
            "pants_color": (74, 82, 112, 255),
            "hat_type": "none",
            "has_headphones": True,
            "expression": "worried",
        },
        {
            "id": "dr_byte",
            "hair_color": (122, 126, 146, 255),
            "coat_color": (248, 246, 252, 255),
            "accent_color": (152, 228, 204, 255),
            "pants_color": (82, 92, 118, 255),
            "hat_type": "goggles",
            "has_labcoat": True,
            "expression": "curious",
        },
        {
            "id": "agent_cipher",
            "hair_color": (64, 52, 96, 255),
            "coat_color": (118, 106, 178, 255),
            "accent_color": (158, 232, 255, 255),
            "pants_color": (58, 54, 88, 255),
            "hat_type": "cap",
            "hat_color": (92, 82, 148, 255),
            "has_hood": True,
            "expression": "mysterious",
        },
    ]

    fw, fh = 96, 112
    for cfg in npcs:
        sheet = Image.new("RGBA", (fw * 2, fh), (0, 0, 0, 0))
        for c in range(2):
            img, draw, s = aa_canvas(fw, fh, scale=3)
            draw_cartoon_human(
                draw, (fw // 2) * s, (fh // 2 + 6) * s, s * 1.05,
                direction="down",
                hair_color=cfg["hair_color"],
                coat_color=cfg["coat_color"],
                accent_color=cfg["accent_color"],
                pants_color=cfg["pants_color"],
                hat_type=cfg.get("hat_type", "none"),
                hat_color=cfg.get("hat_color", (200, 180, 150, 255)),
                has_glasses=cfg.get("has_glasses", False),
                has_headphones=cfg.get("has_headphones", False),
                has_labcoat=cfg.get("has_labcoat", False),
                has_hood=cfg.get("has_hood", False),
                hold_magnifier=False,
                expression=cfg.get("expression", "happy"),
                blink=(c == 1),
            )
            sheet.paste(finish_aa(img, fw, fh), (c * fw, 0))
        sheet.save(os.path.join(IMG_DIR, "npc", f"{cfg['id']}.png"))

        # Portrait
        pw, ph = 180, 200
        p_img, p_draw, s = aa_canvas(pw, ph, scale=3)
        draw_cartoon_human(
            p_draw, (pw // 2) * s, (ph // 2 + 12) * s, s * 1.9,
            direction="down",
            hair_color=cfg["hair_color"],
            coat_color=cfg["coat_color"],
            accent_color=cfg["accent_color"],
            pants_color=cfg["pants_color"],
            hat_type=cfg.get("hat_type", "none"),
            hat_color=cfg.get("hat_color", (200, 180, 150, 255)),
            has_glasses=cfg.get("has_glasses", False),
            has_headphones=cfg.get("has_headphones", False),
            has_labcoat=cfg.get("has_labcoat", False),
            has_hood=cfg.get("has_hood", False),
            hold_magnifier=False,
            expression=cfg.get("expression", "happy"),
        )
        finish_aa(p_img, pw, ph).save(os.path.join(IMG_DIR, "npc", f"{cfg['id']}_portrait.png"))


def generate_objects():
    outline = (62, 48, 78, 255)

    # 1. Desktop PC (112x112)
    img, d, s = aa_canvas(112, 112)
    ow = int(2.5 * s)
    # Stand
    draw_rounded_rect(d, [44 * s, 74 * s, 68 * s, 86 * s], 3 * s, (195, 198, 218, 255), outline, ow)
    draw_rounded_rect(d, [32 * s, 84 * s, 80 * s, 92 * s], 4 * s, (215, 218, 236, 255), outline, ow)
    # Monitor frame
    draw_rounded_rect(d, [16 * s, 18 * s, 96 * s, 76 * s], 8 * s, (242, 236, 248, 255), outline, ow)
    # Screen
    draw_rounded_rect(d, [22 * s, 24 * s, 90 * s, 68 * s], 5 * s, (124, 206, 248, 255), outline, ow)
    # Screen UI details
    draw_rounded_rect(d, [26 * s, 28 * s, 56 * s, 44 * s], 3 * s, (255, 248, 232, 255), outline, int(1.5 * s))
    draw_rounded_rect(d, [60 * s, 28 * s, 86 * s, 56 * s], 3 * s, (255, 192, 216, 255), outline, int(1.5 * s))
    d.line([(28 * s, 52 * s), (54 * s, 52 * s)], fill=(255, 255, 255, 220), width=int(2.5 * s))
    d.line([(28 * s, 58 * s), (48 * s, 58 * s)], fill=(255, 255, 255, 180), width=int(2.5 * s))
    # Keyboard
    draw_rounded_rect(d, [22 * s, 95 * s, 78 * s, 106 * s], 3 * s, (238, 232, 246, 255), outline, ow)
    # Mouse
    d.ellipse([83 * s, 95 * s, 94 * s, 106 * s], fill=(255, 186, 214, 255), outline=outline, width=ow)
    finish_aa(img, 112, 112).save(os.path.join(IMG_DIR, "objects", "desktop_pc.png"))

    # 2. Laptop (96x96)
    img, d, s = aa_canvas(96, 96)
    draw_rounded_rect(d, [18 * s, 18 * s, 78 * s, 60 * s], 6 * s, (186, 174, 226, 255), outline, ow)
    draw_rounded_rect(d, [23 * s, 23 * s, 73 * s, 55 * s], 4 * s, (152, 224, 248, 255), outline, ow)
    d.line([(28 * s, 32 * s), (66 * s, 32 * s)], fill=(255, 255, 255, 230), width=int(3 * s))
    d.line([(28 * s, 40 * s), (56 * s, 40 * s)], fill=(255, 242, 180, 230), width=int(3 * s))
    d.polygon([(18 * s, 60 * s), (78 * s, 60 * s), (88 * s, 78 * s), (8 * s, 78 * s)],
              fill=(232, 226, 244, 255), outline=outline)
    d.line([(18 * s, 60 * s), (78 * s, 60 * s), (88 * s, 78 * s), (8 * s, 78 * s), (18 * s, 60 * s)],
           fill=outline, width=ow)
    draw_rounded_rect(d, [38 * s, 69 * s, 58 * s, 75 * s], 2 * s, (195, 190, 215, 255), outline, int(1.5 * s))
    finish_aa(img, 96, 96).save(os.path.join(IMG_DIR, "objects", "laptop.png"))

    # 3. Investigation Desk (144x96)
    img, d, s = aa_canvas(144, 96)
    # Table legs
    draw_rounded_rect(d, [16 * s, 52 * s, 28 * s, 88 * s], 3 * s, (182, 128, 92, 255), outline, ow)
    draw_rounded_rect(d, [116 * s, 52 * s, 128 * s, 88 * s], 3 * s, (182, 128, 92, 255), outline, ow)
    # Desk body
    draw_rounded_rect(d, [8 * s, 26 * s, 136 * s, 60 * s], 7 * s, (238, 198, 154, 255), outline, ow)
    draw_rounded_rect(d, [8 * s, 26 * s, 136 * s, 46 * s], 7 * s, (252, 224, 184, 255), outline, ow)
    # Desk lamp
    draw_rounded_rect(d, [18 * s, 18 * s, 34 * s, 24 * s], 2 * s, (255, 168, 198, 255), outline, ow)
    d.line([(26 * s, 18 * s), (36 * s, 8 * s), (44 * s, 12 * s)], fill=outline, width=int(2.5 * s))
    d.pieslice([36 * s, 6 * s, 54 * s, 22 * s], start=180, end=360, fill=(255, 228, 142, 255), outline=outline, width=ow)
    # Notebook & papers on desk
    draw_rounded_rect(d, [58 * s, 28 * s, 92 * s, 42 * s], 3 * s, (255, 252, 240, 255), outline, int(1.8 * s))
    draw_rounded_rect(d, [98 * s, 26 * s, 122 * s, 40 * s], 3 * s, (168, 214, 252, 255), outline, int(1.8 * s))
    finish_aa(img, 144, 96).save(os.path.join(IMG_DIR, "objects", "desk.png"))

    # 4. Evidence Board (128x112)
    img, d, s = aa_canvas(128, 112)
    draw_rounded_rect(d, [10 * s, 14 * s, 118 * s, 96 * s], 7 * s, (194, 142, 98, 255), outline, ow)
    draw_rounded_rect(d, [16 * s, 20 * s, 112 * s, 90 * s], 4 * s, (242, 216, 178, 255), outline, ow)
    # Pinned cards
    draw_rounded_rect(d, [24 * s, 28 * s, 50 * s, 52 * s], 2 * s, (255, 252, 242, 255), outline, int(1.8 * s))
    draw_rounded_rect(d, [72 * s, 26 * s, 102 * s, 50 * s], 2 * s, (255, 212, 228, 255), outline, int(1.8 * s))
    draw_rounded_rect(d, [46 * s, 58 * s, 78 * s, 82 * s], 2 * s, (204, 236, 255, 255), outline, int(1.8 * s))
    # Red yarn
    d.line([(37 * s, 32 * s), (86 * s, 30 * s), (62 * s, 62 * s), (37 * s, 32 * s)], fill=(235, 85, 118, 255), width=int(2.2 * s))
    for px, py in [(37, 32), (86, 30), (62, 62)]:
        d.ellipse([(px - 3) * s, (py - 3) * s, (px + 3) * s, (py + 3) * s], fill=(245, 72, 108, 255), outline=outline, width=int(1.2 * s))
    finish_aa(img, 128, 112).save(os.path.join(IMG_DIR, "objects", "evidence_board.png"))

    # 5. Document (64x64)
    img, d, s = aa_canvas(64, 64)
    draw_rounded_rect(d, [14 * s, 8 * s, 50 * s, 56 * s], 4 * s, (255, 250, 236, 255), outline, ow)
    for y in (20, 28, 36, 44):
        d.line([(20 * s, y * s), (44 * s, y * s)], fill=(150, 142, 178, 255), width=int(2.5 * s))
    d.ellipse([36 * s, 40 * s, 48 * s, 52 * s], fill=(245, 128, 166, 255), outline=outline, width=int(1.6 * s))
    finish_aa(img, 64, 64).save(os.path.join(IMG_DIR, "objects", "document.png"))

    # 6. Email Envelope (64x64)
    img, d, s = aa_canvas(64, 64)
    draw_rounded_rect(d, [8 * s, 16 * s, 56 * s, 50 * s], 5 * s, (255, 246, 248, 255), outline, ow)
    d.line([(10 * s, 18 * s), (32 * s, 36 * s), (54 * s, 18 * s)], fill=outline, width=ow)
    d.ellipse([24 * s, 29 * s, 40 * s, 45 * s], fill=(255, 152, 192, 255), outline=outline, width=int(1.8 * s))
    finish_aa(img, 64, 64).save(os.path.join(IMG_DIR, "objects", "email_envelope.png"))

    # 7. Folder Cabinet (80x112)
    img, d, s = aa_canvas(80, 112)
    draw_rounded_rect(d, [14 * s, 10 * s, 66 * s, 102 * s], 6 * s, (184, 212, 246, 255), outline, ow)
    for idx, y in enumerate([18, 46, 74]):
        draw_rounded_rect(d, [20 * s, y * s, 60 * s, (y + 22) * s], 4 * s, (218, 234, 255, 255), outline, int(2 * s))
        draw_rounded_rect(d, [32 * s, (y + 8) * s, 48 * s, (y + 13) * s], 2 * s, (255, 224, 146, 255), outline, int(1.5 * s))
    finish_aa(img, 80, 112).save(os.path.join(IMG_DIR, "objects", "folder_cabinet.png"))

    # 8. Magnifying Glass (64x64)
    img, d, s = aa_canvas(64, 64)
    draw_magnifying_glass(d, 26 * s, 26 * s, s * 1.4, angle_deg=-40)
    finish_aa(img, 64, 64).save(os.path.join(IMG_DIR, "objects", "magnifying_glass.png"))

    # 9. Coin (48x48)
    img, d, s = aa_canvas(48, 48)
    d.ellipse([6 * s, 6 * s, 42 * s, 42 * s], fill=(255, 210, 78, 255), outline=outline, width=ow)
    d.ellipse([11 * s, 11 * s, 37 * s, 37 * s], fill=(255, 232, 134, 255), outline=(218, 158, 42, 255), width=int(2 * s))
    draw_rounded_rect(d, [21 * s, 16 * s, 27 * s, 32 * s], 2 * s, (238, 174, 48, 255))
    finish_aa(img, 48, 48).save(os.path.join(IMG_DIR, "objects", "coin.png"))

    # 10. Star (48x48)
    img, d, s = aa_canvas(48, 48)
    pts = []
    for i in range(10):
        ang = math.radians(-90 + i * 36)
        r = (19 if i % 2 == 0 else 8.5) * s
        pts.append((24 * s + math.cos(ang) * r, 25 * s + math.sin(ang) * r))
    d.polygon(pts, fill=(255, 224, 102, 255), outline=outline)
    d.line(pts + [pts[0]], fill=outline, width=ow)
    finish_aa(img, 48, 48).save(os.path.join(IMG_DIR, "objects", "star.png"))

    # 11. Door Portal (96x120)
    img, d, s = aa_canvas(96, 120)
    draw_rounded_rect(d, [16 * s, 14 * s, 80 * s, 112 * s], 24 * s, (172, 146, 224, 255), outline, ow)
    draw_rounded_rect(d, [24 * s, 24 * s, 72 * s, 112 * s], 18 * s, (132, 212, 248, 255), outline, ow)
    d.ellipse([60 * s, 68 * s, 68 * s, 76 * s], fill=(255, 224, 118, 255), outline=outline, width=int(1.5 * s))
    finish_aa(img, 96, 120).save(os.path.join(IMG_DIR, "objects", "door_portal.png"))

    # 12. Plant (64x80)
    img, d, s = aa_canvas(64, 80)
    d.polygon([(18 * s, 50 * s), (46 * s, 50 * s), (40 * s, 74 * s), (24 * s, 74 * s)],
              fill=(242, 166, 148, 255), outline=outline)
    d.line([(18 * s, 50 * s), (46 * s, 50 * s), (40 * s, 74 * s), (24 * s, 74 * s), (18 * s, 50 * s)], fill=outline, width=ow)
    for lx, ly, rx, ry in [(14, 24, 34, 52), (30, 20, 50, 52), (22, 12, 42, 48)]:
        d.ellipse([lx * s, ly * s, rx * s, ry * s], fill=(134, 214, 158, 255), outline=outline, width=ow)
    finish_aa(img, 64, 80).save(os.path.join(IMG_DIR, "objects", "plant.png"))

    # 13. Virus Monster (96x96) - Cute cartoon malware bug
    img, d, s = aa_canvas(96, 96)
    # Spikes
    for i in range(12):
        ang = math.radians(i * 30)
        sx = 48 * s + math.cos(ang) * 34 * s
        sy = 48 * s + math.sin(ang) * 34 * s
        d.line([(48 * s, 48 * s), (sx, sy)], fill=outline, width=int(5 * s))
        d.ellipse([sx - 4 * s, sy - 4 * s, sx + 4 * s, sy + 4 * s], fill=(255, 138, 198, 255), outline=outline, width=int(2 * s))
    d.ellipse([20 * s, 20 * s, 76 * s, 76 * s], fill=(182, 126, 236, 255), outline=outline, width=ow)
    # Googly eyes
    for ex, er in [(38, 9), (58, 7)]:
        d.ellipse([(ex - er) * s, (42 - er) * s, (ex + er) * s, (42 + er) * s], fill=(255, 255, 255, 255), outline=outline, width=int(2 * s))
        d.ellipse([(ex - 3) * s, 40 * s, (ex + 3) * s, 46 * s], fill=outline)
    # Cheeky zig-zag grin
    d.arc([34 * s, 50 * s, 62 * s, 66 * s], start=10, end=170, fill=outline, width=int(3 * s))
    finish_aa(img, 96, 96).save(os.path.join(IMG_DIR, "objects", "virus_monster.png"))

    # 14. Server Terminal (96x120)
    img, d, s = aa_canvas(96, 120)
    draw_rounded_rect(d, [16 * s, 12 * s, 80 * s, 110 * s], 8 * s, (132, 148, 206, 255), outline, ow)
    draw_rounded_rect(d, [24 * s, 22 * s, 72 * s, 54 * s], 5 * s, (124, 232, 245, 255), outline, ow)
    d.line([(30 * s, 32 * s), (64 * s, 32 * s)], fill=(255, 255, 255, 230), width=int(2.5 * s))
    d.line([(30 * s, 40 * s), (54 * s, 40 * s)], fill=(255, 236, 150, 230), width=int(2.5 * s))
    for i, col in enumerate([(140, 245, 175, 255), (255, 210, 120, 255), (255, 145, 185, 255)]):
        d.ellipse([(28 + i * 14) * s, 66 * s, (36 + i * 14) * s, 74 * s], fill=col, outline=outline, width=int(1.5 * s))
    draw_rounded_rect(d, [26 * s, 84 * s, 70 * s, 100 * s], 3 * s, (96, 108, 162, 255), outline, int(1.5 * s))
    finish_aa(img, 96, 120).save(os.path.join(IMG_DIR, "objects", "server_terminal.png"))

    # 15. Buildings for Cyber Town Hub (220x190)
    buildings = [
        ("building_agency.png", (210, 182, 248, 255), (255, 172, 204, 255), "AGENCY"),
        ("building_house.png", (255, 218, 186, 255), (156, 212, 252, 255), "DORM"),
        ("building_cafe.png", (255, 198, 218, 255), (178, 234, 210, 255), "POST"),
        ("building_lab.png", (180, 226, 252, 255), (196, 176, 248, 255), "LAB"),
    ]
    for fname, wall_c, roof_c, kind in buildings:
        img, d, s = aa_canvas(220, 190)
        # Roof
        d.polygon([(12 * s, 68 * s), (110 * s, 16 * s), (208 * s, 68 * s)], fill=roof_c, outline=outline)
        d.line([(12 * s, 68 * s), (110 * s, 16 * s), (208 * s, 68 * s), (12 * s, 68 * s)], fill=outline, width=ow)
        # Body
        draw_rounded_rect(d, [24 * s, 66 * s, 196 * s, 176 * s], 8 * s, wall_c, outline, ow)
        # Door
        draw_rounded_rect(d, [90 * s, 114 * s, 130 * s, 176 * s], 14 * s, (152, 218, 248, 255), outline, ow)
        # Windows
        for wx in (42, 146):
            draw_rounded_rect(d, [wx * s, 92 * s, (wx + 34) * s, 122 * s], 5 * s, (255, 248, 220, 255), outline, ow)
            d.line([((wx + 17) * s, 92 * s), ((wx + 17) * s, 122 * s)], fill=outline, width=int(1.8 * s))
        # Sign badge on roof
        draw_rounded_rect(d, [76 * s, 50 * s, 144 * s, 78 * s], 6 * s, (255, 250, 238, 255), outline, ow)
        if kind == "AGENCY":
            draw_magnifying_glass(d, 110 * s, 63 * s, s * 0.7, angle_deg=-35)
        elif kind == "LAB":
            d.ellipse([100 * s, 55 * s, 120 * s, 73 * s], fill=(154, 232, 210, 255), outline=outline, width=int(1.8 * s))
        elif kind == "POST":
            draw_rounded_rect(d, [94 * s, 57 * s, 126 * s, 72 * s], 3 * s, (255, 178, 206, 255), outline, int(1.5 * s))
        else:
            d.ellipse([102 * s, 56 * s, 118 * s, 72 * s], fill=(255, 222, 128, 255), outline=outline, width=int(1.5 * s))
        finish_aa(img, 220, 190).save(os.path.join(IMG_DIR, "objects", fname))


def generate_evidence_icons():
    outline = (62, 48, 78, 255)
    icons = [
        ("ev_login_log.png", (162, 214, 252, 255), "doc"),
        ("ev_weak_pass.png", (255, 186, 208, 255), "lock"),
        ("ev_unknown_ip.png", (212, 188, 250, 255), "globe"),
        ("ev_2fa_note.png", (174, 236, 202, 255), "shield"),
        ("ev_fake_sender.png", (255, 196, 176, 255), "mail"),
        ("ev_scam_text.png", (255, 224, 152, 255), "alert"),
        ("ev_phish_link.png", (245, 172, 212, 255), "link"),
        ("ev_prize_banner.png", (184, 224, 252, 255), "gift"),
        ("ev_folder_tree.png", (255, 228, 164, 255), "folder"),
        ("ev_search_clue.png", (178, 224, 252, 255), "mag"),
        ("ev_file_ext.png", (214, 194, 252, 255), "doc"),
        ("ev_recycle_bin.png", (172, 232, 206, 255), "bin"),
        ("ev_process_list.png", (182, 218, 252, 255), "term"),
        ("ev_trojan_file.png", (245, 172, 214, 255), "bug"),
        ("ev_virus_alert.png", (255, 194, 172, 255), "alert"),
        ("ev_antivirus_shield.png", (168, 238, 202, 255), "shield"),
        ("ev_binary_note.png", (196, 214, 252, 255), "binary"),
        ("ev_ascii_chart.png", (255, 232, 176, 255), "doc"),
        ("ev_secret_disk.png", (222, 188, 252, 255), "disk"),
        ("ev_cipher_key.png", (255, 196, 216, 255), "key"),
    ]
    for fname, bg, kind in icons:
        img, d, s = aa_canvas(80, 80)
        ow = int(2.2 * s)
        draw_rounded_rect(d, [6 * s, 6 * s, 74 * s, 74 * s], 16 * s, bg, outline, ow)
        if kind == "doc":
            draw_rounded_rect(d, [22 * s, 16 * s, 58 * s, 64 * s], 5 * s, (255, 252, 242, 255), outline, ow)
            for y in (28, 38, 48):
                d.line([(28 * s, y * s), (52 * s, y * s)], fill=(138, 128, 172, 255), width=int(2.5 * s))
        elif kind == "lock":
            d.arc([26 * s, 16 * s, 54 * s, 44 * s], start=180, end=360, fill=outline, width=int(4 * s))
            draw_rounded_rect(d, [22 * s, 34 * s, 58 * s, 64 * s], 6 * s, (255, 236, 152, 255), outline, ow)
            d.ellipse([36 * s, 44 * s, 44 * s, 52 * s], fill=outline)
        elif kind == "globe":
            d.ellipse([18 * s, 18 * s, 62 * s, 62 * s], fill=(154, 224, 255, 255), outline=outline, width=ow)
            d.ellipse([28 * s, 18 * s, 52 * s, 62 * s], outline=outline, width=int(1.8 * s))
            d.line([(18 * s, 40 * s), (62 * s, 40 * s)], fill=outline, width=int(1.8 * s))
        elif kind == "shield":
            pts = [(40 * s, 16 * s), (60 * s, 24 * s), (56 * s, 48 * s), (40 * s, 64 * s), (24 * s, 48 * s), (20 * s, 24 * s)]
            d.polygon(pts, fill=(255, 252, 242, 255), outline=outline)
            d.line(pts + [pts[0]], fill=outline, width=ow)
            d.line([(31 * s, 40 * s), (38 * s, 48 * s), (50 * s, 32 * s)], fill=(76, 190, 128, 255), width=int(4 * s))
        elif kind == "mail":
            draw_rounded_rect(d, [16 * s, 24 * s, 64 * s, 56 * s], 5 * s, (255, 252, 248, 255), outline, ow)
            d.line([(18 * s, 26 * s), (40 * s, 42 * s), (62 * s, 26 * s)], fill=outline, width=ow)
        elif kind == "alert":
            pts = [(40 * s, 16 * s), (64 * s, 60 * s), (16 * s, 60 * s)]
            d.polygon(pts, fill=(255, 248, 220, 255), outline=outline)
            d.line(pts + [pts[0]], fill=outline, width=ow)
            d.line([(40 * s, 30 * s), (40 * s, 45 * s)], fill=outline, width=int(3.5 * s))
            d.ellipse([37 * s, 49 * s, 43 * s, 55 * s], fill=outline)
        elif kind == "link":
            draw_rounded_rect(d, [16 * s, 32 * s, 44 * s, 48 * s], 8 * s, (255, 252, 248, 255), outline, ow)
            draw_rounded_rect(d, [36 * s, 32 * s, 64 * s, 48 * s], 8 * s, (255, 242, 180, 255), outline, ow)
        elif kind == "gift":
            draw_rounded_rect(d, [20 * s, 30 * s, 60 * s, 62 * s], 5 * s, (255, 248, 232, 255), outline, ow)
            draw_rounded_rect(d, [17 * s, 24 * s, 63 * s, 34 * s], 4 * s, (255, 164, 198, 255), outline, ow)
            d.line([(40 * s, 24 * s), (40 * s, 62 * s)], fill=(255, 128, 174, 255), width=int(4 * s))
        elif kind == "folder":
            draw_rounded_rect(d, [18 * s, 22 * s, 38 * s, 34 * s], 4 * s, (255, 214, 114, 255), outline, ow)
            draw_rounded_rect(d, [16 * s, 28 * s, 64 * s, 58 * s], 6 * s, (255, 236, 162, 255), outline, ow)
        elif kind == "mag":
            draw_magnifying_glass(d, 36 * s, 34 * s, s * 1.4, angle_deg=-40)
        elif kind == "bin":
            draw_rounded_rect(d, [24 * s, 28 * s, 56 * s, 62 * s], 4 * s, (242, 248, 255, 255), outline, ow)
            draw_rounded_rect(d, [20 * s, 22 * s, 60 * s, 28 * s], 3 * s, (182, 212, 248, 255), outline, ow)
        elif kind == "term":
            draw_rounded_rect(d, [16 * s, 20 * s, 64 * s, 58 * s], 6 * s, (72, 68, 108, 255), outline, ow)
            d.line([(24 * s, 32 * s), (34 * s, 38 * s), (24 * s, 44 * s)], fill=(142, 244, 196, 255), width=int(3 * s))
            d.line([(38 * s, 44 * s), (52 * s, 44 * s)], fill=(255, 232, 142, 255), width=int(3 * s))
        elif kind == "bug":
            d.ellipse([24 * s, 24 * s, 56 * s, 58 * s], fill=(196, 134, 244, 255), outline=outline, width=ow)
            d.ellipse([30 * s, 32 * s, 38 * s, 40 * s], fill=(255, 255, 255, 255), outline=outline, width=int(1.5 * s))
            d.ellipse([42 * s, 32 * s, 50 * s, 40 * s], fill=(255, 255, 255, 255), outline=outline, width=int(1.5 * s))
        elif kind == "binary":
            draw_rounded_rect(d, [16 * s, 20 * s, 64 * s, 60 * s], 6 * s, (255, 250, 236, 255), outline, ow)
            d.ellipse([24 * s, 30 * s, 36 * s, 48 * s], outline=outline, width=int(3 * s))
            d.line([(48 * s, 30 * s), (48 * s, 48 * s)], fill=outline, width=int(3.5 * s))
        elif kind == "disk":
            draw_rounded_rect(d, [18 * s, 18 * s, 62 * s, 62 * s], 6 * s, (164, 208, 252, 255), outline, ow)
            draw_rounded_rect(d, [26 * s, 18 * s, 52 * s, 34 * s], 3 * s, (242, 246, 255, 255), outline, int(1.5 * s))
            draw_rounded_rect(d, [24 * s, 42 * s, 56 * s, 58 * s], 3 * s, (255, 250, 236, 255), outline, int(1.5 * s))
        elif kind == "key":
            d.ellipse([18 * s, 28 * s, 38 * s, 48 * s], fill=(255, 224, 114, 255), outline=outline, width=ow)
            d.line([(38 * s, 38 * s), (62 * s, 38 * s)], fill=outline, width=int(5 * s))
            d.line([(50 * s, 38 * s), (50 * s, 48 * s)], fill=outline, width=int(4 * s))
            d.line([(58 * s, 38 * s), (58 * s, 48 * s)], fill=outline, width=int(4 * s))
        finish_aa(img, 80, 80).save(os.path.join(IMG_DIR, "evidence", fname))


def generate_backgrounds_and_buttons():
    # Menu background (1280x720) - Pastel Cyber Town skyline
    w, h = 1280, 720
    bg = Image.new("RGBA", (w, h), (255, 246, 240, 255))
    d = ImageDraw.Draw(bg)
    # Soft vertical sky gradient (pastel cream -> pastel pink -> pastel lavender-blue)
    for y in range(h):
        t = y / h
        if t < 0.5:
            k = t * 2
            r = int(194 * (1 - k) + 248 * k)
            g = int(222 * (1 - k) + 214 * k)
            b = int(252 * (1 - k) + 236 * k)
        else:
            k = (t - 0.5) * 2
            r = int(248 * (1 - k) + 255 * k)
            g = int(214 * (1 - k) + 244 * k)
            b = int(236 * (1 - k) + 228 * k)
        d.line([(0, y), (w, y)], fill=(r, g, b, 255))

    # Cute fluffy clouds (alpha composited cleanly onto sky)
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for cx, cy, cw in [(180, 110, 140), (540, 85, 170), (960, 125, 160), (1140, 210, 120)]:
        for dx, dy, rad in [(0, 0, cw * 0.32), (-cw * 0.25, 12, cw * 0.24), (cw * 0.26, 12, cw * 0.24)]:
            od.ellipse([cx + dx - rad, cy + dy - rad, cx + dx + rad, cy + dy + rad], fill=(255, 252, 250, 225))
    bg = Image.alpha_composite(bg, overlay)
    d = ImageDraw.Draw(bg)

    # Distant pastel city silhouettes
    skyline = [
        (0, 420, 110, 720, (206, 198, 238, 255)),
        (100, 360, 220, 720, (224, 196, 236, 255)),
        (210, 440, 330, 720, (192, 218, 246, 255)),
        (320, 340, 450, 720, (214, 192, 240, 255)),
        (440, 400, 560, 720, (242, 204, 228, 255)),
        (550, 370, 680, 720, (186, 214, 244, 255)),
        (670, 430, 790, 720, (222, 202, 242, 255)),
        (780, 330, 910, 720, (202, 218, 248, 255)),
        (900, 390, 1020, 720, (244, 206, 226, 255)),
        (1010, 350, 1150, 720, (206, 198, 242, 255)),
        (1140, 410, 1280, 720, (188, 218, 246, 255)),
    ]
    for x1, y1, x2, y2, col in skyline:
        d.rounded_rectangle([x1, y1, x2, y2], radius=12, fill=col)
        # Lit pastel windows
        for wy in range(y1 + 26, y2 - 80, 34):
            for wx in range(x1 + 18, x2 - 22, 28):
                d.rounded_rectangle([wx, wy, wx + 14, wy + 18], radius=3, fill=(255, 250, 228, 255))

    # Ground plaza
    d.rectangle([0, 580, w, h], fill=(248, 236, 222, 255))
    d.line([(0, 580), (w, 580)], fill=(198, 178, 212, 255), width=4)
    # Subtle circuit lines in sky
    for sx, sy in [(130, 250), (1080, 280), (720, 190)]:
        d.line([(sx, sy), (sx + 60, sy), (sx + 80, sy - 20)], fill=(255, 255, 255, 255), width=3)
        d.ellipse([sx + 76, sy - 24, sx + 84, sy - 16], fill=(255, 255, 255, 255))

    bg.save(os.path.join(IMG_DIR, "backgrounds", "menu_bg.png"))

    # Case Intro / Briefing background
    brief = Image.new("RGBA", (w, h), (252, 244, 238, 255))
    bd = ImageDraw.Draw(brief)
    for y in range(h):
        k = y / h
        r = int(232 * (1 - k) + 255 * k)
        g = int(224 * (1 - k) + 242 * k)
        b = int(252 * (1 - k) + 236 * k)
        bd.line([(0, y), (w, y)], fill=(r, g, b, 255))
    for gx in range(0, w, 48):
        bd.line([(gx, 0), (gx, h)], fill=(224, 210, 238, 80), width=1)
    for gy in range(0, h, 48):
        bd.line([(0, gy), (w, gy)], fill=(224, 210, 238, 80), width=1)
    brief.save(os.path.join(IMG_DIR, "backgrounds", "case_intro_bg.png"))

    # Buttons (260x64)
    outline = (74, 54, 96, 255)
    for name, top_c, bot_c in [
        ("btn_normal.png", (255, 246, 252, 255), (234, 212, 248, 255)),
        ("btn_hover.png", (255, 224, 238, 255), (192, 226, 252, 255)),
        ("btn_pressed.png", (212, 192, 242, 255), (168, 206, 242, 255)),
    ]:
        img, d, s = aa_canvas(260, 64)
        draw_rounded_rect(d, [4 * s, 6 * s, 256 * s, 60 * s], 16 * s, (120, 96, 154, 70))
        draw_rounded_rect(d, [4 * s, 2 * s, 256 * s, 56 * s], 16 * s, top_c, outline, int(2.6 * s))
        draw_rounded_rect(d, [8 * s, 28 * s, 252 * s, 52 * s], 12 * s, bot_c)
        finish_aa(img, 260, 64).save(os.path.join(IMG_DIR, "buttons", name))


def save_wav(path, samples, sample_rate=22050):
    samples = np.clip(samples, -1.0, 1.0)
    pcm = (samples * 32767).astype(np.int16)
    with wave.open(path, "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm.tobytes())


def synth_note(freq, dur, sr=22050, wave_type="sine", vol=0.25):
    t = np.linspace(0, dur, int(sr * dur), endpoint=False)
    if freq <= 0:
        return np.zeros_like(t)
    if wave_type == "sine":
        y = np.sin(2 * np.pi * freq * t) + 0.25 * np.sin(4 * np.pi * freq * t)
    elif wave_type == "triangle":
        y = 2 * np.abs(2 * (t * freq - np.floor(t * freq + 0.5))) - 1
    else:
        y = np.sin(2 * np.pi * freq * t) * 0.7 + np.sin(6 * np.pi * freq * t) * 0.15
    # Gentle envelope for zero clicks
    att = min(int(0.015 * sr), len(t) // 4)
    rel = min(int(0.06 * sr), len(t) // 2)
    env = np.ones_like(t)
    if att > 0:
        env[:att] = np.linspace(0, 1, att)
    if rel > 0:
        env[-rel:] = np.linspace(1, 0, rel)
    return y * env * vol


def midi_to_hz(m):
    return 440.0 * (2.0 ** ((m - 69) / 12.0))


def generate_audio():
    sr = 22050

    # Music loops
    def make_loop(filename, melody_notes, bass_notes, bpm=116):
        beat = 60.0 / bpm
        step = beat * 0.5  # eighth note
        total_steps = len(melody_notes)
        total_len = int(total_steps * step * sr)
        mix = np.zeros(total_len, dtype=np.float64)
        for i, m in enumerate(melody_notes):
            start = int(i * step * sr)
            if m > 0:
                note = synth_note(midi_to_hz(m), step * 0.92, sr, "sine", 0.18)
                end = min(total_len, start + len(note))
                mix[start:end] += note[:end - start]
        for i, b in enumerate(bass_notes):
            start = int(i * step * sr)
            if b > 0:
                note = synth_note(midi_to_hz(b), step * 1.4, sr, "triangle", 0.11)
                end = min(total_len, start + len(note))
                mix[start:end] += note[:end - start]
        save_wav(os.path.join(AUDIO_DIR, "music", filename), mix, sr)

    # Cheerful detective menu loop (32 eighth-notes)
    make_loop(
        "menu_theme.wav",
        [72, 0, 76, 79, 81, 0, 79, 76, 74, 0, 77, 79, 76, 0, 72, 0,
         76, 0, 79, 83, 84, 0, 81, 79, 77, 76, 74, 72, 74, 0, 79, 0],
        [48, 0, 55, 0, 53, 0, 55, 0, 50, 0, 55, 0, 48, 0, 55, 0,
         52, 0, 55, 0, 57, 0, 52, 0, 53, 0, 55, 0, 48, 0, 55, 0],
        bpm=112,
    )
    # Curious Cyber Town exploration loop
    make_loop(
        "town_theme.wav",
        [69, 72, 76, 0, 74, 72, 71, 0, 69, 71, 72, 76, 74, 0, 71, 0,
         72, 76, 79, 0, 77, 76, 74, 0, 72, 71, 69, 71, 72, 0, 69, 0],
        [45, 0, 52, 0, 50, 0, 47, 0, 45, 0, 52, 0, 50, 0, 47, 0,
         48, 0, 55, 0, 53, 0, 50, 0, 48, 0, 47, 0, 45, 0, 52, 0],
        bpm=108,
    )
    # Focused investigation loop
    make_loop(
        "investigation_theme.wav",
        [67, 0, 70, 0, 74, 0, 72, 70, 69, 0, 72, 0, 70, 0, 67, 0,
         67, 70, 74, 0, 75, 0, 74, 72, 70, 0, 69, 0, 67, 0, 62, 0],
        [43, 0, 50, 0, 48, 0, 50, 0, 46, 0, 50, 0, 43, 0, 50, 0,
         43, 0, 50, 0, 48, 0, 50, 0, 46, 0, 45, 0, 43, 0, 50, 0],
        bpm=98,
    )

    # SFX
    save_wav(os.path.join(AUDIO_DIR, "sound_effects", "click.wav"),
             synth_note(780, 0.06, sr, "sine", 0.35), sr)
    save_wav(os.path.join(AUDIO_DIR, "sound_effects", "hover.wav"),
             synth_note(560, 0.035, sr, "sine", 0.16), sr)

    # Collect sparkle
    c_mix = np.concatenate([
        synth_note(midi_to_hz(76), 0.08, sr, "sine", 0.3),
        synth_note(midi_to_hz(83), 0.12, sr, "sine", 0.32),
        synth_note(midi_to_hz(88), 0.18, sr, "sine", 0.28),
    ])
    save_wav(os.path.join(AUDIO_DIR, "sound_effects", "collect.wav"), c_mix, sr)

    # Correct chime
    ok_mix = np.concatenate([
        synth_note(midi_to_hz(72), 0.09, sr, "sine", 0.3),
        synth_note(midi_to_hz(76), 0.09, sr, "sine", 0.3),
        synth_note(midi_to_hz(79), 0.12, sr, "sine", 0.32),
        synth_note(midi_to_hz(84), 0.22, sr, "sine", 0.32),
    ])
    save_wav(os.path.join(AUDIO_DIR, "sound_effects", "correct.wav"), ok_mix, sr)

    # Wrong gentle boop
    bad_mix = np.concatenate([
        synth_note(midi_to_hz(55), 0.12, sr, "triangle", 0.24),
        synth_note(midi_to_hz(51), 0.18, sr, "triangle", 0.24),
    ])
    save_wav(os.path.join(AUDIO_DIR, "sound_effects", "wrong.wav"), bad_mix, sr)

    # Door chime
    door_mix = np.concatenate([
        synth_note(midi_to_hz(67), 0.08, sr, "sine", 0.24),
        synth_note(midi_to_hz(74), 0.14, sr, "sine", 0.26),
    ])
    save_wav(os.path.join(AUDIO_DIR, "sound_effects", "door.wav"), door_mix, sr)

    # Notebook page flip
    t_nb = np.linspace(0, 0.11, int(sr * 0.11), endpoint=False)
    rng = np.random.default_rng(42)
    noise = rng.normal(0, 1, len(t_nb))
    env = np.sin(np.pi * t_nb / 0.11)
    nb_mix = (noise * 0.15 * env) + synth_note(620, 0.11, sr, "sine", 0.12)
    save_wav(os.path.join(AUDIO_DIR, "sound_effects", "notebook.wav"), nb_mix, sr)

    # Victory fanfare
    vic_mix = np.concatenate([
        synth_note(midi_to_hz(72), 0.12, sr, "sine", 0.32),
        synth_note(midi_to_hz(76), 0.12, sr, "sine", 0.32),
        synth_note(midi_to_hz(79), 0.12, sr, "sine", 0.32),
        synth_note(midi_to_hz(84), 0.25, sr, "sine", 0.35),
        synth_note(midi_to_hz(83), 0.12, sr, "sine", 0.3),
        synth_note(midi_to_hz(84), 0.40, sr, "sine", 0.36),
    ])
    save_wav(os.path.join(AUDIO_DIR, "sound_effects", "victory.wav"), vic_mix, sr)


def main():
    ensure_dirs()
    generate_detectives()
    generate_npcs()
    generate_objects()
    generate_evidence_icons()
    generate_backgrounds_and_buttons()
    generate_audio()
    print("All assets generated successfully!")


if __name__ == "__main__":
    main()
