"""
Local Audio Manager for background music and sound effects using Pygame mixer.
"""

import os
import pygame
from settings import AUDIO_DIR


class AudioManager:
    def __init__(self):
        self.enabled = False
        self.music_volume = 0.55
        self.sfx_volume = 0.70
        self.current_track = None
        self.sfx = {}
        self.music_tracks = {}

        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
            self.enabled = True
        except pygame.error:
            self.enabled = False

        if self.enabled:
            self._load_assets()

    def _load_assets(self):
        sfx_dir = os.path.join(AUDIO_DIR, "sound_effects")
        for name in ["click", "hover", "collect", "correct", "wrong", "door", "victory", "notebook"]:
            path = os.path.join(sfx_dir, f"{name}.wav")
            if os.path.exists(path):
                try:
                    snd = pygame.mixer.Sound(path)
                    snd.set_volume(self.sfx_volume)
                    self.sfx[name] = snd
                except pygame.error:
                    pass

        music_dir = os.path.join(AUDIO_DIR, "music")
        for name in ["menu_theme", "town_theme", "investigation_theme"]:
            path = os.path.join(music_dir, f"{name}.wav")
            if os.path.exists(path):
                self.music_tracks[name] = path

    def set_music_volume(self, value):
        self.music_volume = max(0.0, min(1.0, float(value)))
        if self.enabled:
            try:
                pygame.mixer.music.set_volume(self.music_volume)
            except pygame.error:
                pass

    def set_sfx_volume(self, value):
        self.sfx_volume = max(0.0, min(1.0, float(value)))
        for snd in self.sfx.values():
            snd.set_volume(self.sfx_volume)

    def play_music(self, track_name, loops=-1):
        if not self.enabled or track_name == self.current_track:
            return
        path = self.music_tracks.get(track_name)
        if not path:
            return
        try:
            pygame.mixer.music.load(path)
            pygame.mixer.music.set_volume(self.music_volume)
            pygame.mixer.music.play(loops=loops)
            self.current_track = track_name
        except pygame.error:
            pass

    def stop_music(self):
        if self.enabled:
            try:
                pygame.mixer.music.stop()
            except pygame.error:
                pass
        self.current_track = None

    def play_sfx(self, name):
        if not self.enabled:
            return
        snd = self.sfx.get(name)
        if snd:
            try:
                snd.set_volume(self.sfx_volume)
                snd.play()
            except pygame.error:
                pass
