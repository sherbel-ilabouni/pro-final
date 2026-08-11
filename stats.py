import json
import time
from pathlib import Path

from enums import Player


class ScoreManager:
    """שומרת וטוענת את הניקוד המצטבר מקובץ."""

    def __init__(self, file_path=None):
        self.file_path = Path(file_path) if file_path else Path(__file__).with_name("xo9x9_scores.json")
        self.scores = {
            Player.X.value: 0,
            Player.O.value: 0,
            Player.DRAW.value: 0,
        }
        self.load()

    def load(self):
        try:
            saved_scores = json.loads(self.file_path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return
        except (OSError, ValueError) as error:
            # קובץ פגום או לא קריא - לא מאפסים בשקט, מודיעים ומתחילים מאפס
            print(f"אזהרה: לא ניתן לקרוא {self.file_path.name} ({error}). מתחילים מניקוד אפס.")
            return

        for key in self.scores:
            self.scores[key] = saved_scores.get(key, 0)

    def save(self):
        try:
            self.file_path.write_text(
                json.dumps(self.scores, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        except OSError:
            pass

    def add_result(self, result):
        if result not in self.scores:
            raise ValueError(f"תוצאה לא מוכרת: {result!r}")
        self.scores[result] += 1
        self.save()

    def reset(self):
        for key in self.scores:
            self.scores[key] = 0
        self.save()

    def to_dict(self):
        return dict(self.scores)


class GameStatistics:
    """סופרת משחקים, מהלכים וזמן."""

    def __init__(self):
        self.total_games = 0
        self.moves_in_current_game = 0
        self.started_at = time.time()

    def new_game(self):
        self.total_games += 1
        self.moves_in_current_game = 0
        self.started_at = time.time()

    def add_move(self):
        self.moves_in_current_game += 1

    def to_dict(self):
        return {
            "total_games": self.total_games,
            "moves": self.moves_in_current_game,
            "game_seconds": int(time.time() - self.started_at),
        }
