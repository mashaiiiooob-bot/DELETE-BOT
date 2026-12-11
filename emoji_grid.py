from telethon import Button

class EmojiGrid:
    def __init__(self, width=8, height=8):
        self.width = width
        self.height = height
        self.player = [0, 0] # Top-left
        self.walls = self._generate_walls()
        self.goal = [width-1, height-1]

    def _generate_walls(self):
        # Simple maze layout
        return [[1, 1], [2, 1], [3, 1], [5, 3], [5, 4], [5, 5], [1, 6], [2, 6], [3, 6]]

    def render(self):
        board = ""
        for r in range(self.height):
            row = ""
            for c in range(self.width):
                if [r, c] == self.player:
                    row += "🟢"
                elif [r, c] == self.goal:
                    row += "🏁"
                elif [r, c] in self.walls:
                    row += "🧱"
                else:
                    row += "⬛"
            board += row + "\n"
        return board

    def move(self, direction):
        r, c = self.player
        if direction == "up" and r > 0: r -= 1
        elif direction == "down" and r < self.height - 1: r += 1
        elif direction == "left" and c > 0: c -= 1
        elif direction == "right" and c < self.width - 1: c += 1
        
        if [r, c] not in self.walls:
            self.player = [r, c]
            
        if self.player == self.goal:
            return "🎉 شما به هدف رسیدید!"
        return None

    def get_keyboard(self):
        return [
            [Button.inline("⬆️", b"grid_up")],
            [Button.inline("⬅️", b"grid_left"), Button.inline("🎯", b"grid_center"), Button.inline("➡️", b"grid_right")],
            [Button.inline("⬇️", b"grid_down")]
        ]
