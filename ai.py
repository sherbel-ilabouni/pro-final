import math
import random
from copy import deepcopy

from enums import Player, Difficulty
from game_board import GameBoard

# משקלים לניקוד מהלך ברמה קשה
WIN_BIG = 10000
BLOCK_BIG = 9000
WIN_SMALL = 120
BLOCK_SMALL = 90
BIG_CENTER = 10
SMALL_CENTER = 6
SMALL_CORNER = 3
SENDS_TO_OPEN_CHOICE = -12


class BaseAI:
    """בסיס משותף לכל שחקני המחשב."""

    def __init__(self, symbol=Player.O.value, opponent=Player.X.value):
        self.symbol = symbol
        self.opponent = opponent

    def choose_move(self, game_board):
        raise NotImplementedError

    def would_win_small(self, game_board, move, player):
        row, col = move
        big_row, big_col = row // 3, col // 3
        small_board = game_board.get_small_board(big_row, big_col)
        small_board[row % 3][col % 3] = player
        return GameBoard.check_grid(small_board) == player

    def would_win_big(self, game_board, move, player):
        row, col = move
        big_row, big_col = row // 3, col // 3
        small_board = game_board.get_small_board(big_row, big_col)
        small_board[row % 3][col % 3] = player

        if GameBoard.check_grid(small_board) != player:
            return False

        test_big_board = deepcopy(game_board.big_board)
        test_big_board[big_row][big_col] = player
        return GameBoard.check_grid(test_big_board) == player


class EasyAI(BaseAI):
    """רמה קלה: בחירה אקראית."""

    def choose_move(self, game_board):
        legal_moves = game_board.get_legal_moves()
        return random.choice(legal_moves) if legal_moves else None


class MediumAI(BaseAI):
    """רמה בינונית: מנסה לנצח, לחסום, אחרת בוחרת אקראית."""

    def choose_move(self, game_board):
        legal_moves = game_board.get_legal_moves()
        if not legal_moves:
            return None

        winning_big_moves = [
            move for move in legal_moves
            if self.would_win_big(game_board, move, self.symbol)
        ]
        if winning_big_moves:
            return random.choice(winning_big_moves)

        winning_small_moves = [
            move for move in legal_moves
            if self.would_win_small(game_board, move, self.symbol)
        ]
        if winning_small_moves and random.random() < 0.85:
            return random.choice(winning_small_moves)

        blocking_moves = [
            move for move in legal_moves
            if self.would_win_small(game_board, move, self.opponent)
        ]
        if blocking_moves and random.random() < 0.75:
            return random.choice(blocking_moves)

        return random.choice(legal_moves)


class HardAI(BaseAI):
    """רמה קשה: בוחרת את המהלך עם הניקוד הגבוה ביותר."""

    def choose_move(self, game_board):
        legal_moves = game_board.get_legal_moves()
        if not legal_moves:
            return None

        best_score = -math.inf
        best_moves = []

        for move in legal_moves:
            move_score = self.score_move(game_board, move)
            if move_score > best_score:
                best_score = move_score
                best_moves = [move]
            elif move_score == best_score:
                best_moves.append(move)

        # ניצחון וחסימה בלוח הגדול כבר מטופלים בניקוד עצמו
        return random.choice(best_moves)

    def score_move(self, game_board, move):
        row, col = move
        big_row, big_col = row // 3, col // 3
        small_row, small_col = row % 3, col % 3
        score = 0

        if self.would_win_big(game_board, move, self.symbol):
            score += WIN_BIG
        if self.would_win_big(game_board, move, self.opponent):
            score += BLOCK_BIG
        if self.would_win_small(game_board, move, self.symbol):
            score += WIN_SMALL
        if self.would_win_small(game_board, move, self.opponent):
            score += BLOCK_SMALL

        if big_row == 1 and big_col == 1:
            score += BIG_CENTER
        if small_row == 1 and small_col == 1:
            score += SMALL_CENTER
        if small_row in (0, 2) and small_col in (0, 2):
            score += SMALL_CORNER
        # שליחת היריב ללוח סגור נותנת לו לבחור כל לוח - עונש, לא בונוס
        if game_board.is_small_board_full_or_closed(small_row, small_col):
            score += SENDS_TO_OPEN_CHOICE

        return score


AI_BY_DIFFICULTY = {
    Difficulty.EASY.value: EasyAI,
    Difficulty.MEDIUM.value: MediumAI,
    Difficulty.HARD.value: HardAI,
}


def create_ai(difficulty, symbol=Player.O.value, opponent=Player.X.value):
    """מחזירה את שחקן המחשב המתאים לרמת הקושי."""
    ai_class = AI_BY_DIFFICULTY.get(difficulty, EasyAI)
    return ai_class(symbol, opponent)
