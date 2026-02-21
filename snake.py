import random
import time


class SnakeGame:
    """Self-contained snake game state and logic."""

    def __init__(self):
        self.active = False
        self.body = []
        self.dir = (1, 0)
        self.next_dir = (1, 0)
        self.apple = (0, 0)
        self.score = 0
        self.game_over = False
        self.last_tick = 0
        self.speed = 0.15
        self.grid_w = 0
        self.grid_h = 0

    def start(self, grid_w, grid_h):
        self.grid_w = grid_w
        self.grid_h = grid_h
        mid_x = grid_w // 2
        mid_y = grid_h // 2
        self.body = [(mid_x - 2, mid_y), (mid_x - 1, mid_y), (mid_x, mid_y)]
        self.dir = (1, 0)
        self.next_dir = (1, 0)
        self.score = 0
        self.game_over = False
        self.last_tick = time.time()
        self.place_apple()

    def place_apple(self):
        occupied = set(self.body)
        free = [(x, y) for x in range(self.grid_w)
                for y in range(self.grid_h)
                if (x, y) not in occupied]
        if free:
            self.apple = random.choice(free)

    def set_dir(self, dx, dy):
        if (dx, dy) != (-self.dir[0], -self.dir[1]):
            self.next_dir = (dx, dy)

    def tick(self):
        if self.game_over:
            return
        now = time.time()
        if now - self.last_tick < self.speed:
            return
        self.last_tick = now
        self.dir = self.next_dir
        head = self.body[-1]
        new_head = (head[0] + self.dir[0], head[1] + self.dir[1])
        if not (0 <= new_head[0] < self.grid_w
                and 0 <= new_head[1] < self.grid_h):
            self.game_over = True
            return
        if new_head in self.body:
            self.game_over = True
            return
        self.body.append(new_head)
        if new_head == self.apple:
            self.score += 1
            self.place_apple()
        else:
            self.body.pop(0)
