class GameBoard:
    """מייצגת את לוח המשחק של Ultimate Tic-Tac-Toe."""

    BOARD_SIZE = 9
    SMALL_BOARD_SIZE = 3
    DRAW = "D"

    def __init__(self):
        self.reset()

    def reset(self):
        self.board = [
            ["" for _ in range(self.BOARD_SIZE)]
            for _ in range(self.BOARD_SIZE)
        ]
        self.big_board = [
            ["" for _ in range(self.SMALL_BOARD_SIZE)]
            for _ in range(self.SMALL_BOARD_SIZE)
        ]
        self.next_big = None

    def get_small_board(self, big_row, big_col):
        size = self.SMALL_BOARD_SIZE
        return [
            [self.board[big_row * size + row][big_col * size + col]
             for col in range(size)]
            for row in range(size)
        ]

    @staticmethod
    def check_grid(grid):
        """בודקת אם יש ניצחון או תיקו בלוח 3x3."""
        lines = [
            [grid[0][0], grid[0][1], grid[0][2]],
            [grid[1][0], grid[1][1], grid[1][2]],
            [grid[2][0], grid[2][1], grid[2][2]],
            [grid[0][0], grid[1][0], grid[2][0]],
            [grid[0][1], grid[1][1], grid[2][1]],
            [grid[0][2], grid[1][2], grid[2][2]],
            [grid[0][0], grid[1][1], grid[2][2]],
            [grid[0][2], grid[1][1], grid[2][0]],
        ]

        for line in lines:
            if line[0] and line[0] == line[1] == line[2]:
                return line[0]

        if all(grid[row][col] for row in range(3) for col in range(3)):
            return GameBoard.DRAW

        return ""

    def is_small_board_full_or_closed(self, big_row, big_col):
        """בודקת אם לוח קטן מלא או כבר הוכרע."""
        if self.big_board[big_row][big_col]:
            return True

        size = self.SMALL_BOARD_SIZE
        return all(
            self.board[big_row * size + row][big_col * size + col]
            for row in range(size)
            for col in range(size)
        )

    def is_legal_move(self, row, col):
        if not (0 <= row < self.BOARD_SIZE and 0 <= col < self.BOARD_SIZE):
            return False

        if self.board[row][col]:
            return False

        big_row = row // self.SMALL_BOARD_SIZE
        big_col = col // self.SMALL_BOARD_SIZE

        if self.big_board[big_row][big_col]:
            return False

        if self.next_big and (big_row, big_col) != tuple(self.next_big):
            return False

        return True

    def place_symbol(self, row, col, player):
        """
        מבצעת מהלך בלוח.
        מחזירה האם המהלך הצליח, מנצח כללי אם יש, ואירוע אחרון להצגה במסך.
        """
        if not self.is_legal_move(row, col):
            return False, "", None

        self.board[row][col] = player

        event = None
        big_row = row // self.SMALL_BOARD_SIZE
        big_col = col // self.SMALL_BOARD_SIZE
        if not self.big_board[big_row][big_col]:
            small_board = self.get_small_board(big_row, big_col)
            small_result = self.check_grid(small_board)
            self.big_board[big_row][big_col] = small_result

            if small_result == player:
                event = {
                    "type": "small_win",
                    "player": player,
                    "big_row": big_row + 1,
                    "big_col": big_col + 1,
                }
            elif small_result == self.DRAW:
                event = {
                    "type": "small_draw",
                    "big_row": big_row + 1,
                    "big_col": big_col + 1,
                }

        winner = self.check_grid(self.big_board)

        next_row = row % self.SMALL_BOARD_SIZE
        next_col = col % self.SMALL_BOARD_SIZE
        if self.is_small_board_full_or_closed(next_row, next_col):
            self.next_big = None
        else:
            self.next_big = [next_row, next_col]

        return True, winner, event

    def get_legal_moves(self):
        moves = []
        for row in range(self.BOARD_SIZE):
            for col in range(self.BOARD_SIZE):
                if self.is_legal_move(row, col):
                    moves.append((row, col))
        return moves

    def to_dict(self):
        return {
            "board": self.board,
            "big": self.big_board,
            "next_big": self.next_big,
        }
