"""
Progression, Rank, XP, Coins, Stars, and Achievement system.
"""

from settings import RANKS
from cases import CASES


ACHIEVEMENTS = [
    {
        "id": "first_clue",
        "title": "Mata Elang",
        "description": "Menemukan barang bukti digital pertama.",
    },
    {
        "id": "first_case",
        "title": "Detektif Pemula",
        "description": "Menyelesaikan kasus pertama di Cyber Town.",
    },
    {
        "id": "perfect_quiz",
        "title": "Otak Cemerlang",
        "description": "Menyelesaikan kuis kasus tanpa satu pun kesalahan.",
    },
    {
        "id": "collector_10",
        "title": "Kolektor Bukti",
        "description": "Mengumpulkan minimal 10 barang bukti.",
    },
    {
        "id": "master_detective",
        "title": "Master Digital Detective",
        "description": "Menyelesaikan seluruh 5 kasus di Cyber Town!",
    },
]


class ProgressionManager:
    def __init__(self, save_system):
        self.save_system = save_system

    @property
    def data(self):
        return self.save_system.data

    def get_rank_and_level(self, xp=None):
        if xp is None:
            xp = self.data.get("xp", 0)
        rank_name = RANKS[0][1]
        level = 1
        for idx, (threshold, name) in enumerate(RANKS):
            if xp >= threshold:
                rank_name = name
                level = idx + 1
        return level, rank_name

    def get_next_rank_progress(self):
        xp = self.data.get("xp", 0)
        current_thresh = 0
        next_thresh = RANKS[-1][0]
        for idx, (threshold, _) in enumerate(RANKS):
            if xp >= threshold:
                current_thresh = threshold
                next_thresh = RANKS[idx + 1][0] if idx + 1 < len(RANKS) else threshold
        if next_thresh <= current_thresh:
            return 1.0, xp, next_thresh
        ratio = (xp - current_thresh) / float(next_thresh - current_thresh)
        return max(0.0, min(1.0, ratio)), xp, next_thresh

    def record_evidence(self, case_id, evidence_id):
        collected = self.data.setdefault("collected_evidence", {})
        case_list = collected.setdefault(case_id, [])
        is_new = evidence_id not in case_list
        if is_new:
            case_list.append(evidence_id)
            self.data["total_evidence_found"] = sum(len(v) for v in collected.values())
            self.data["xp"] = self.data.get("xp", 0) + 15
            self.data["coins"] = self.data.get("coins", 0) + 10
            level, rank = self.get_rank_and_level()
            self.data["level"] = level
            self.data["rank"] = rank
            self._unlock_achievement("first_clue")
            if self.data["total_evidence_found"] >= 10:
                self._unlock_achievement("collector_10")
            self.save_system.save()
        return is_new

    def has_evidence(self, case_id, evidence_id):
        return evidence_id in self.data.get("collected_evidence", {}).get(case_id, [])

    def get_case_evidence_ids(self, case_id):
        return list(self.data.get("collected_evidence", {}).get(case_id, []))

    def count_required_found(self, case_data):
        found = set(self.get_case_evidence_ids(case_data["id"]))
        req_ids = [e["id"] for e in case_data["evidence"] if e.get("required", True)]
        return sum(1 for eid in req_ids if eid in found), len(req_ids)

    def can_solve_case(self, case_data):
        found_req, total_req = self.count_required_found(case_data)
        return found_req >= total_req

    def calculate_case_reward(self, case_data, evidence_found_count, total_evidence, accuracy, elapsed_sec, attempts):
        # Stars: 1 to 3 based on accuracy, evidence found, time, attempts
        score = 0
        if accuracy >= 0.99:
            score += 2
        elif accuracy >= 0.66:
            score += 1
        if evidence_found_count >= total_evidence:
            score += 1
        if elapsed_sec <= 180 and attempts <= len(case_data["quiz"]) + 1:
            score += 1
        stars = max(1, min(3, score))

        speed_bonus = 30 if elapsed_sec < 120 else (15 if elapsed_sec < 210 else 0)
        accuracy_bonus = int(50 * accuracy)
        evidence_bonus = evidence_found_count * 10
        xp_gain = case_data["base_xp"] + speed_bonus + accuracy_bonus + evidence_bonus
        coin_gain = case_data["base_coins"] + stars * 15
        return {
            "stars": stars,
            "xp_gain": xp_gain,
            "coin_gain": coin_gain,
            "accuracy": accuracy,
            "elapsed_sec": int(elapsed_sec),
            "attempts": attempts,
            "evidence_count": evidence_found_count,
        }

    def complete_case(self, case_data, reward_info):
        case_id = case_data["id"]
        completed = self.data.setdefault("completed_cases", [])
        results = self.data.setdefault("case_results", {})

        first_completion = case_id not in completed
        if first_completion:
            completed.append(case_id)
            self.data["xp"] = self.data.get("xp", 0) + reward_info["xp_gain"]
            self.data["coins"] = self.data.get("coins", 0) + reward_info["coin_gain"]
            self.data["stars"] = self.data.get("stars", 0) + reward_info["stars"]
        else:
            # Replay bonus & keep highest stars
            prev_stars = results.get(case_id, {}).get("stars", 0)
            if reward_info["stars"] > prev_stars:
                self.data["stars"] = self.data.get("stars", 0) + (reward_info["stars"] - prev_stars)
            self.data["xp"] = self.data.get("xp", 0) + max(25, reward_info["xp_gain"] // 4)
            self.data["coins"] = self.data.get("coins", 0) + max(15, reward_info["coin_gain"] // 4)

        prev_res = results.get(case_id, {})
        best_stars = max(prev_res.get("stars", 0), reward_info["stars"])
        results[case_id] = {
            "stars": best_stars,
            "accuracy": round(reward_info["accuracy"] * 100),
            "elapsed_sec": reward_info["elapsed_sec"],
            "attempts": reward_info["attempts"],
        }

        level, rank = self.get_rank_and_level()
        self.data["level"] = level
        self.data["rank"] = rank

        new_achievements = []
        if self._unlock_achievement("first_case"):
            new_achievements.append("Detektif Pemula")
        if reward_info["accuracy"] >= 0.99 and self._unlock_achievement("perfect_quiz"):
            new_achievements.append("Otak Cemerlang")
        if len(completed) >= len(CASES) and self._unlock_achievement("master_detective"):
            new_achievements.append("Master Digital Detective")

        self.save_system.save()
        return new_achievements, first_completion

    def _unlock_achievement(self, ach_id):
        unlocked = self.data.setdefault("achievements", [])
        if ach_id not in unlocked:
            unlocked.append(ach_id)
            return True
        return False
