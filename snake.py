# -*- coding: utf-8 -*-
"""
Simple Snake Game using Pygame.
Features:
- Lightweight grid-based movement (no smoothing, no particles).
- Arrow keys / WASD control.
- Score display and restart prompt after death.
"""

import random
import sys
from typing import List, Tuple

try:
    import pygame
except ModuleNotFoundError:
    print("未检测到 pygame，请先安装：pip install pygame")
    sys.exit(1)


# ========================= 基础配置 =========================
GRID_SIZE = 24             # 格子数量（行列相同）
TILE_SIZE = 24             # 单个格子的像素尺寸
WIDTH, HEIGHT = GRID_SIZE * TILE_SIZE, GRID_SIZE * TILE_SIZE
MOVE_INTERVAL_MS = 140     # 蛇移动一次的时间间隔（毫秒）

BACKGROUND_COLOR = (18, 24, 32)
GRID_COLOR = (28, 36, 46)
SNAKE_COLOR = (70, 220, 140)
FOOD_COLOR = (240, 110, 110)
TEXT_COLOR = (235, 240, 245)


# ========================= 工具函数 =========================
def draw_grid(surface: pygame.Surface) -> None:
    """绘制淡淡的背景网格，方便观察位置。"""
    for x in range(0, WIDTH, TILE_SIZE):
        pygame.draw.line(surface, GRID_COLOR, (x, 0), (x, HEIGHT), 1)
    for y in range(0, HEIGHT, TILE_SIZE):
        pygame.draw.line(surface, GRID_COLOR, (0, y), (WIDTH, y), 1)


def cell_to_xy(cell: Tuple[int, int]) -> Tuple[int, int]:
    """把格点转换为左上角像素坐标。"""
    cx, cy = cell
    return cx * TILE_SIZE, cy * TILE_SIZE


# ========================= 蛇与食物 =========================
class Snake:
    def __init__(self) -> None:
        self.body: List[Tuple[int, int]] = []
        self.direction = (1, 0)          # 当前方向
        self.pending_direction = (1, 0)  # 下一次移动前要生效的方向
        self.grow_pending = 0
        self.alive = True
        self.reset()

    def reset(self) -> None:
        """重置为初始状态。"""
        self.body = [
            (GRID_SIZE // 2, GRID_SIZE // 2),
            (GRID_SIZE // 2 - 1, GRID_SIZE // 2),
            (GRID_SIZE // 2 - 2, GRID_SIZE // 2),
        ]
        self.direction = (1, 0)
        self.pending_direction = (1, 0)
        self.grow_pending = 0
        self.alive = True

    def head(self) -> Tuple[int, int]:
        return self.body[0]

    def set_direction(self, dx: int, dy: int) -> None:
        """尝试修改方向，禁止原地掉头。"""
        if not self.alive:
            return
        cx, cy = self.direction
        if (dx, dy) == (-cx, -cy):
            return
        self.pending_direction = (dx, dy)

    def move(self) -> None:
        """让蛇向前移动一格并检测自撞或越界。"""
        if not self.alive:
            return
        self.direction = self.pending_direction
        hx, hy = self.head()
        dx, dy = self.direction
        nx, ny = hx + dx, hy + dy

        # 判断边界
        if nx < 0 or ny < 0 or nx >= GRID_SIZE or ny >= GRID_SIZE:
            self.alive = False
            return

        # 判断自撞
        if (nx, ny) in self.body:
            self.alive = False
            return

        self.body.insert(0, (nx, ny))
        if self.grow_pending > 0:
            self.grow_pending -= 1
        else:
            self.body.pop()

    def grow(self, amount: int = 1) -> None:
        self.grow_pending += amount

    def draw(self, surface: pygame.Surface) -> None:
        for cell in self.body:
            x, y = cell_to_xy(cell)
            rect = pygame.Rect(x + 1, y + 1, TILE_SIZE - 2, TILE_SIZE - 2)
            pygame.draw.rect(surface, SNAKE_COLOR, rect, border_radius=4)


class Food:
    def __init__(self) -> None:
        self.pos = (0, 0)

    def respawn(self, snake: Snake) -> None:
        """随机刷新，不与蛇重叠。"""
        free_cells = [
            (x, y)
            for x in range(GRID_SIZE)
            for y in range(GRID_SIZE)
            if (x, y) not in snake.body
        ]
        if not free_cells:
            self.pos = (-1, -1)
            return
        self.pos = random.choice(free_cells)

    def draw(self, surface: pygame.Surface) -> None:
        if self.pos == (-1, -1):
            return
        x, y = cell_to_xy(self.pos)
        rect = pygame.Rect(x + 2, y + 2, TILE_SIZE - 4, TILE_SIZE - 4)
        pygame.draw.rect(surface, FOOD_COLOR, rect, border_radius=4)


# ========================= 游戏主循环 =========================
def main() -> None:
    pygame.init()
    pygame.display.set_caption("Simple Snake")
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None, 28)
    large_font = pygame.font.SysFont(None, 48)

    snake = Snake()
    food = Food()
    food.respawn(snake)

    score = 0
    move_timer = 0
    running = True

    while running:
        dt = clock.tick(60)
        move_timer += dt

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE,):
                    running = False
                elif event.key in (pygame.K_r,) and not snake.alive:
                    snake.reset()
                    food.respawn(snake)
                    score = 0
                    move_timer = 0
                elif event.key in (pygame.K_UP, pygame.K_w):
                    snake.set_direction(0, -1)
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    snake.set_direction(0, 1)
                elif event.key in (pygame.K_LEFT, pygame.K_a):
                    snake.set_direction(-1, 0)
                elif event.key in (pygame.K_RIGHT, pygame.K_d):
                    snake.set_direction(1, 0)

        if snake.alive and move_timer >= MOVE_INTERVAL_MS:
            move_timer %= MOVE_INTERVAL_MS
            prev_head = snake.head()
            snake.move()

            # 吃到食物
            if snake.alive and snake.head() == food.pos:
                snake.grow()
                score += 1
                food.respawn(snake)
            elif not snake.alive:
                # 确保没吃到食物的情况下不让蛇继续增长
                snake.pending_direction = snake.direction

        # ----- 绘制 -----
        screen.fill(BACKGROUND_COLOR)
        draw_grid(screen)
        food.draw(screen)
        snake.draw(screen)

        score_text = font.render(f"Score: {score}", True, TEXT_COLOR)
        screen.blit(score_text, (10, 6))

        if not snake.alive:
            text = large_font.render("Game Over", True, TEXT_COLOR)
            hint = font.render("Press R to restart, Esc to quit", True, TEXT_COLOR)
            rect = text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 20))
            rect_hint = hint.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 25))
            screen.blit(text, rect)
            screen.blit(hint, rect_hint)

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("发生错误：", exc)
        pygame.quit()
        sys.exit(1)
