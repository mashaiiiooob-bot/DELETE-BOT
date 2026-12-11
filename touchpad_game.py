from telethon import Button

class TouchpadGame:
    def __init__(self):
        self.board_size = 5
        self.player_pos = [2, 2]  # Start in the center
        self.goal = [0, 0]        # Goal at top-left
        self.walls = [[1, 1], [1, 3], [3, 2]]

    def render_board(self):
        board = ""
        for r in range(self.board_size):
            row = ""
            for c in range(self.board_size):
                if [r, c] == self.player_pos:
                    row += "🟢 "
                elif [r, c] == self.goal:
                    row += "🏁 "
                elif [r, c] in self.walls:
                    row += "🧱 "
                else:
                    row += "⬛ "
            board += row + "\n"
        return board

    def move(self, direction):
        r, c = self.player_pos
        if direction == "up" and r > 0: r -= 1
        elif direction == "down" and r < self.board_size - 1: r += 1
        elif direction == "left" and c > 0: c -= 1
        elif direction == "right" and c < self.board_size - 1: c += 1
        
        if [r, c] not in self.walls:
            self.player_pos = [r, c]
            
        if self.player_pos == self.goal:
            return "🏆 شما برنده شدید! به هدف رسیدید."
        return None

    def get_keyboard(self):
        return [
            [Button.inline("⬆️", b"tp_up")],
            [Button.inline("⬅️", b"tp_left"), Button.inline("🎯", b"tp_center"), Button.inline("➡️", b"tp_right")],
            [Button.inline("⬇️", b"tp_down")]
        ]
