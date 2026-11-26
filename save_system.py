"""
Local JSON Save System for Digital Detective: Mystery of Cyber Town.
Handles automatic creation, corruption recovery, saving, continuing, and resetting progress.
"""

import copy
import json
import os
from settings import DATA_DIR, SAVE_FILE


DEFAULT_SAVE_DATA = {
    "player_name": "Agen Detektif",
    "character_id": "detective_1",
    "has_started": False,
    "xp": 0,
    "coins": 0,
    "stars": 0,
    "level": 1,
    "rank": "Rookie Detective",
    "completed_cases": [],
    "case_results": {},
    "collected_evidence": {},
    "achievements": [],
    "total_evidence_found": 0,
    "settings": {
        "music_volume": 0.55,
        "sfx_volume": 0.70,
        "fullscreen": False,
        "resolution": [1280, 720],
    },
}


class SaveSystem:
    def __init__(self, save_path=SAVE_FILE):
        self.save_path = save_path
        os.makedirs(os.path.dirname(self.save_path), exist_ok=True)
        self.data = self.load()

    def _merge_defaults(self, loaded):
        merged = copy.deepcopy(DEFAULT_SAVE_DATA)
        if not isinstance(loaded, dict):
            return merged
        for key, val in loaded.items():
            if key == "settings" and isinstance(val, dict):
                merged["settings"].update(val)
            elif key in merged:
                merged[key] = val
        return merged

    def load(self):
        if not os.path.exists(self.save_path):
            self.data = copy.deepcopy(DEFAULT_SAVE_DATA)
            self.save()
            return self.data
        try:
            with open(self.save_path, "r", encoding="utf-8") as f:
                raw = json.load(f)
            self.data = self._merge_defaults(raw)
        except (OSError, json.JSONDecodeError, ValueError):
            # Recover gracefully if save.json is corrupted
            self.data = copy.deepcopy(DEFAULT_SAVE_DATA)
            self.save()
        return self.data

    def save(self):
        os.makedirs(os.path.dirname(self.save_path), exist_ok=True)
        try:
            with open(self.save_path, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
            return True
        except OSError:
            return False

    def has_saved_progress(self):
        return bool(self.data.get("has_started", False))

    def reset_progress(self, keep_settings=True):
        saved_settings = copy.deepcopy(self.data.get("settings", DEFAULT_SAVE_DATA["settings"]))
        self.data = copy.deepcopy(DEFAULT_SAVE_DATA)
        if keep_settings:
            self.data["settings"] = saved_settings
        self.save()
        return self.data
