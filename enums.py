from enum import Enum


class Player(Enum):
    X = "X"
    O = "O"
    DRAW = "D"


class Difficulty(Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class GameMode(Enum):
    """Enum שמייצג מצב משחק."""
    PLAYER_VS_PLAYER = "pvp"
    PLAYER_VS_COMPUTER = "pvc"
