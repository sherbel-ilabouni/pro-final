import random

from enums import Player, Difficulty, GameMode
from game_board import GameBoard
from ai import create_ai
from stats import ScoreManager, GameStatistics


class UltimateXOGame:
    """מנהלת מצב משחק, תורות, ניקוד, השהיה, המשך ורמות קושי."""

    PLAYER_X = Player.X.value
    PLAYER_O = Player.O.value

    def __init__(self):
        self.board = GameBoard()
        self.score_manager = ScoreManager()
        self.statistics = GameStatistics()
        self.mode = GameMode.PLAYER_VS_PLAYER.value
        self.difficulty = Difficulty.EASY.value
        self.ai_player = create_ai(self.difficulty)
        self.turn = self.PLAYER_X
        self.winner = ""
        self.is_paused = False
        self.is_powered_on = True
        self.last_event = None

    def new_game(self, mode="pvp", difficulty="easy"):
        self.board.reset()
        self.mode = mode if mode in [
            m.value for m in GameMode] else GameMode.PLAYER_VS_PLAYER.value
        self.difficulty = difficulty if difficulty in [
            d.value for d in Difficulty] else Difficulty.EASY.value
        self.ai_player = create_ai(self.difficulty)
        self.turn = self.PLAYER_X
        self.winner = ""
        self.is_paused = False
        self.is_powered_on = True
        self.last_event = None
        self.statistics.new_game()
        return self.to_dict()

    def pause_game(self):
        if not self.winner:
            self.is_paused = True
        return self.to_dict()

    def toggle_power(self):
        """מדליק או מכבה את המשחק בלי למחוק את התוצאה המצטברת."""
        self.is_powered_on = not self.is_powered_on
        if self.is_powered_on:
            self.board.reset()
            self.turn = self.PLAYER_X
            self.winner = ""
            self.last_event = None
            self.is_paused = False
            self.statistics.new_game()
        else:
            self.is_paused = True
        return self.to_dict()

    def resume_game(self):
        if not self.winner:
            self.is_paused = False
        return self.to_dict()

    def toggle_pause(self):
        if self.winner or not self.is_powered_on:
            return self.to_dict()
        return self.resume_game() if self.is_paused else self.pause_game()

    def switch_turn(self):
        self.turn = self.PLAYER_O if self.turn == self.PLAYER_X else self.PLAYER_X

    def play_move(self, row, col):
        if self.winner or self.is_paused or not self.is_powered_on:
            return False, self.to_dict()

        move_success, winner, event = self.board.place_symbol(
            row, col, self.turn)
        if not move_success:
            return False, self.to_dict()

        self.statistics.add_move()
        self.last_event = event

        if winner:
            self.winner = winner
            self.score_manager.add_result(winner)
        else:
            self.switch_turn()

        return True, self.to_dict()

    def play_ai_move(self):
        if self.winner or self.is_paused or not self.is_powered_on or self.mode != GameMode.PLAYER_VS_COMPUTER.value or self.turn != self.PLAYER_O:
            return self.to_dict()

        move = self.ai_player.choose_move(self.board)
        if move:
            self.play_move(move[0], move[1])

        return self.to_dict()

    def play_timeout_move(self):
        """מבצע מהלך חוקי אקראי כאשר הזמן של השחקן נגמר."""
        if self.winner or self.is_paused or not self.is_powered_on:
            return False, self.to_dict()
        legal_moves = self.board.get_legal_moves()
        if not legal_moves:
            return False, self.to_dict()
        row, col = random.choice(legal_moves)
        return self.play_move(row, col)

    def reset_scores(self):
        self.score_manager.reset()
        return self.to_dict()

    def to_dict(self):
        board_data = self.board.to_dict()
        return {
            "board": board_data["board"],
            "big": board_data["big"],
            "next_big": board_data["next_big"],
            "turn": self.turn,
            "winner": self.winner,
            "mode": self.mode,
            "diff": self.difficulty,
            "scores": self.score_manager.to_dict(),
            "stats": self.statistics.to_dict(),
            "paused": self.is_paused,
            "powered_on": self.is_powered_on,
            "last_event": self.last_event,
        }
