"""A compact, asset-free Pac-Man style game built with Pygame."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

import pygame

from sounds import initialize_audio


TILE = 28
HUD_HEIGHT = 72
FPS = 60
PLAYER_SPEED = 125
GHOST_SPEED = 105
FRIGHTENED_SPEED = 78

BLACK = (5, 5, 12)
BLUE = (35, 55, 255)
WHITE = (245, 245, 255)
YELLOW = (255, 220, 25)
RED = (245, 50, 55)
PINK = (255, 145, 190)
CYAN = (55, 225, 235)
ORANGE = (255, 170, 45)
FRIGHT_BLUE = (45, 65, 220)

# # = wall, . = pellet, o = power pellet, P = player, G = ghost, space = floor
MAZE = [
    "###################",
    "#o.......#.......o#",
    "#.###.###.#.###.###",
    "#.................#",
    "#.###.#.#####.#.###",
    "#.....#...#...#...#",
    "#####.### # ###.###",
    "    #.#       #.#  ",
    "#####.# ## ## #.###",
    "     .  #GGG#  .   ",
    "#####.# ##### #.###",
    "    #.#       #.#  ",
    "#####.# ##### #.###",
    "#........#........#",
    "#.###.###.#.###.###",
    "#o..#.....P.....#o#",
    "###.#.#.#####.#.#.#",
    "#.....#...#...#...#",
    "#.#######.#.#######",
    "#.................#",
    "###################",
]

COLS = len(MAZE[0])
ROWS = len(MAZE)
WIDTH = COLS * TILE
HEIGHT = ROWS * TILE + HUD_HEIGHT

UP = pygame.Vector2(0, -1)
DOWN = pygame.Vector2(0, 1)
LEFT = pygame.Vector2(-1, 0)
RIGHT = pygame.Vector2(1, 0)
DIRECTIONS = (UP, LEFT, DOWN, RIGHT)


def tile_center(col: int, row: int) -> pygame.Vector2:
    return pygame.Vector2((col + 0.5) * TILE, HUD_HEIGHT + (row + 0.5) * TILE)


def tile_at(position: pygame.Vector2) -> tuple[int, int]:
    return int(position.x // TILE), int((position.y - HUD_HEIGHT) // TILE)


def nearest_tile(position: pygame.Vector2) -> tuple[int, int]:
    """Return the tile whose center is closest to an actor.

    Using floor division here caused actors to keep selecting the tile they had
    just left and snapping backward on the following frame.
    """
    return round(position.x / TILE - 0.5), round((position.y - HUD_HEIGHT) / TILE - 0.5)


def reached_center(actor: "Actor", dt: float) -> tuple[bool, int, int, pygame.Vector2]:
    """Tell whether an actor is at, or will reach, its nearest tile center."""
    col, row = nearest_tile(actor.position)
    center = tile_center(col, row)
    offset = center - actor.position
    close_enough = offset.length() <= actor.speed * dt + 0.25
    approaching = (
        offset.length_squared() < 0.01
        or actor.direction.length_squared() == 0
        or offset.dot(actor.direction) >= 0
    )
    return close_enough and approaching, col, row, center


def is_wall(col: int, row: int) -> bool:
    if row < 0 or row >= ROWS:
        return True
    # Open edges on the tunnel row wrap around horizontally.
    if col < 0 or col >= COLS:
        return row != 9
    return MAZE[row][col] == "#"


def can_move(col: int, row: int, direction: pygame.Vector2) -> bool:
    return not is_wall(col + int(direction.x), row + int(direction.y))


@dataclass
class Actor:
    position: pygame.Vector2
    direction: pygame.Vector2
    speed: float

    def move(self, dt: float) -> None:
        self.position += self.direction * self.speed * dt
        if self.position.x < -TILE / 2:
            self.position.x = WIDTH + TILE / 2
        elif self.position.x > WIDTH + TILE / 2:
            self.position.x = -TILE / 2


class Player(Actor):
    def __init__(self, spawn: tuple[int, int]) -> None:
        super().__init__(tile_center(*spawn), LEFT.copy(), PLAYER_SPEED)
        self.spawn = spawn
        self.wanted = LEFT.copy()
        self.mouth_phase = 0.0

    def reset(self) -> None:
        self.position = tile_center(*self.spawn)
        self.direction = LEFT.copy()
        self.wanted = LEFT.copy()

    def update(self, dt: float) -> None:
        at_center, col, row, center = reached_center(self, dt)

        if self.wanted == -self.direction:
            self.direction = self.wanted.copy()
        if at_center:
            self.position = center
            if can_move(col, row, self.wanted):
                self.direction = self.wanted.copy()
            if not can_move(col, row, self.direction):
                self.direction = pygame.Vector2()
        self.move(dt)
        self.mouth_phase += dt * 11

    def draw(self, surface: pygame.Surface) -> None:
        radius = TILE // 2 - 3
        angle = math.atan2(-self.direction.y, self.direction.x)
        if self.direction.length_squared() == 0:
            angle = 0
        mouth = 0.12 + abs(math.sin(self.mouth_phase)) * 0.34
        points = [(int(self.position.x), int(self.position.y))]
        for i in range(25):
            a = angle + mouth + (math.tau - 2 * mouth) * i / 24
            points.append((self.position.x + math.cos(a) * radius,
                           self.position.y - math.sin(a) * radius))
        pygame.draw.polygon(surface, YELLOW, points)


class Ghost(Actor):
    def __init__(self, spawn: tuple[int, int], color: tuple[int, int, int], index: int) -> None:
        super().__init__(tile_center(*spawn), UP.copy(), GHOST_SPEED)
        self.spawn = spawn
        self.color = color
        self.index = index
        self.frightened = 0.0

    def reset(self) -> None:
        self.position = tile_center(*self.spawn)
        self.direction = random.choice(DIRECTIONS).copy()
        self.frightened = 0.0

    def scare(self) -> None:
        self.frightened = 7.0
        self.direction *= -1

    def target(self, player: Player) -> pygame.Vector2:
        # Each ghost gets a slightly different personality.
        if self.index == 0:
            return player.position
        if self.index == 1:
            return player.position + player.direction * TILE * 4
        if self.index == 2:
            return player.position + pygame.Vector2(-player.direction.y, player.direction.x) * TILE * 3
        return tile_center(1, ROWS - 2) if self.position.distance_to(player.position) < TILE * 5 else player.position

    def update(self, dt: float, player: Player) -> None:
        self.frightened = max(0.0, self.frightened - dt)
        self.speed = FRIGHTENED_SPEED if self.frightened else GHOST_SPEED
        at_center, col, row, center = reached_center(self, dt)
        if at_center:
            self.position = center
            choices = [d for d in DIRECTIONS if can_move(col, row, d) and d != -self.direction]
            if not choices:
                choices = [d for d in DIRECTIONS if can_move(col, row, d)]
            if choices:
                if self.frightened:
                    self.direction = random.choice(choices).copy()
                else:
                    target = self.target(player)
                    self.direction = min(
                        choices,
                        key=lambda d: (tile_center(col + int(d.x), row + int(d.y)) - target).length_squared()
                        + random.random() * TILE * TILE * 0.18,
                    ).copy()
        self.move(dt)

    def draw(self, surface: pygame.Surface) -> None:
        x, y = int(self.position.x), int(self.position.y)
        radius = TILE // 2 - 3
        color = FRIGHT_BLUE if self.frightened else self.color
        pygame.draw.circle(surface, color, (x, y - 3), radius)
        pygame.draw.rect(surface, color, (x - radius, y - 3, radius * 2, radius + 5))
        feet = [(x - radius, y + radius), (x - radius, y + 5), (x - radius // 2, y + radius),
                (x, y + 5), (x + radius // 2, y + radius), (x + radius, y + 5),
                (x + radius, y + radius)]
        pygame.draw.polygon(surface, color, feet)
        if self.frightened:
            pygame.draw.circle(surface, WHITE, (x - 5, y - 2), 2)
            pygame.draw.circle(surface, WHITE, (x + 5, y - 2), 2)
        else:
            for offset in (-5, 5):
                pygame.draw.circle(surface, WHITE, (x + offset, y - 5), 5)
                pupil = self.direction * 2
                pygame.draw.circle(surface, (20, 30, 100), (int(x + offset + pupil.x), int(y - 5 + pupil.y)), 2)


class Game:
    def __init__(self) -> None:
        pygame.mixer.pre_init(frequency=44_100, size=-16, channels=1, buffer=512)
        pygame.init()
        pygame.display.set_caption("Python Pac-Man")
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 30)
        self.big_font = pygame.font.Font(None, 54)
        self.sounds = initialize_audio()
        self.player_spawn = (9, 15)
        ghost_spawns = [(9, 9), (10, 9), (11, 9), (8, 9)]
        self.player = Player(self.player_spawn)
        self.ghosts = [Ghost(pos, color, i) for i, (pos, color) in enumerate(
            zip(ghost_spawns, (RED, PINK, CYAN, ORANGE))
        )]
        self.score = 0
        self.high_score = 0
        self.lives = 3
        self.state = "ready"
        self.state_timer = 1.5
        self.pellets: set[tuple[int, int]] = set()
        self.power_pellets: set[tuple[int, int]] = set()
        self.load_pellets()
        self.sounds.play("ready")

    def load_pellets(self) -> None:
        self.pellets.clear()
        self.power_pellets.clear()
        for row, line in enumerate(MAZE):
            for col, cell in enumerate(line):
                if cell == ".":
                    self.pellets.add((col, row))
                elif cell == "o":
                    self.power_pellets.add((col, row))

    def new_game(self) -> None:
        self.score = 0
        self.lives = 3
        self.load_pellets()
        self.reset_round()
        self.sounds.play("ready")

    def reset_round(self) -> None:
        self.player.reset()
        for ghost in self.ghosts:
            ghost.reset()
        self.state = "ready"
        self.state_timer = 1.5

    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.QUIT:
            return False
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_q):
                return False
            key_dirs = {pygame.K_UP: UP, pygame.K_w: UP, pygame.K_DOWN: DOWN,
                        pygame.K_s: DOWN, pygame.K_LEFT: LEFT, pygame.K_a: LEFT,
                        pygame.K_RIGHT: RIGHT, pygame.K_d: RIGHT}
            if event.key in key_dirs:
                self.player.wanted = key_dirs[event.key].copy()
            if event.key in (pygame.K_RETURN, pygame.K_SPACE) and self.state in ("gameover", "won"):
                self.new_game()
        return True

    def update(self, dt: float) -> None:
        if self.state == "ready":
            self.state_timer -= dt
            if self.state_timer <= 0:
                self.state = "playing"
            return
        if self.state != "playing":
            return

        self.player.update(dt)
        for ghost in self.ghosts:
            ghost.update(dt, self.player)

        tile = tile_at(self.player.position)
        if tile in self.pellets:
            self.pellets.remove(tile)
            self.score += 10
            self.sounds.play_pellet()
        if tile in self.power_pellets:
            self.power_pellets.remove(tile)
            self.score += 50
            self.sounds.play("power")
            for ghost in self.ghosts:
                ghost.scare()

        for ghost in self.ghosts:
            if self.player.position.distance_to(ghost.position) < TILE * 0.7:
                if ghost.frightened:
                    self.score += 200
                    self.sounds.play("ghost")
                    ghost.reset()
                else:
                    self.lives -= 1
                    self.sounds.play("game_over" if self.lives <= 0 else "life_lost")
                    self.high_score = max(self.high_score, self.score)
                    if self.lives <= 0:
                        self.state = "gameover"
                    else:
                        self.reset_round()
                    return

        if not self.pellets and not self.power_pellets:
            self.high_score = max(self.high_score, self.score)
            self.state = "won"
            self.sounds.play("win")

    def draw_maze(self) -> None:
        for row, line in enumerate(MAZE):
            for col, cell in enumerate(line):
                rect = pygame.Rect(col * TILE, HUD_HEIGHT + row * TILE, TILE, TILE)
                if cell == "#":
                    pygame.draw.rect(self.screen, BLUE, rect, border_radius=6)
                    inner = rect.inflate(-7, -7)
                    pygame.draw.rect(self.screen, BLACK, inner, border_radius=3)
        for col, row in self.pellets:
            pygame.draw.circle(self.screen, WHITE, tile_center(col, row), 3)
        pulse = 6 + int(2 * abs(math.sin(pygame.time.get_ticks() / 230)))
        for col, row in self.power_pellets:
            pygame.draw.circle(self.screen, WHITE, tile_center(col, row), pulse)

    def centered_text(self, text: str, y: int, font: pygame.font.Font, color=YELLOW) -> None:
        image = font.render(text, True, color)
        self.screen.blit(image, image.get_rect(center=(WIDTH // 2, y)))

    def draw(self) -> None:
        self.screen.fill(BLACK)
        score = self.font.render(f"SCORE  {self.score:06d}", True, WHITE)
        high = self.font.render(f"HIGH  {max(self.high_score, self.score):06d}", True, WHITE)
        self.screen.blit(score, (16, 12))
        self.screen.blit(high, (WIDTH - high.get_width() - 16, 12))
        for i in range(self.lives):
            pygame.draw.circle(self.screen, YELLOW, (22 + i * 28, 54), 9)
            pygame.draw.polygon(self.screen, BLACK, [(22 + i * 28, 54), (32 + i * 28, 48), (32 + i * 28, 60)])

        self.draw_maze()
        self.player.draw(self.screen)
        for ghost in self.ghosts:
            ghost.draw(self.screen)

        middle = HUD_HEIGHT + ROWS * TILE // 2
        if self.state == "ready":
            self.centered_text("READY!", middle + 54, self.font)
        elif self.state == "gameover":
            self.centered_text("GAME OVER", middle, self.big_font, RED)
            self.centered_text("Press Enter to play again", middle + 38, self.font, WHITE)
        elif self.state == "won":
            self.centered_text("YOU WIN!", middle, self.big_font)
            self.centered_text("Press Enter to play again", middle + 38, self.font, WHITE)
        pygame.display.flip()

    def run(self) -> None:
        running = True
        while running:
            dt = min(self.clock.tick(FPS) / 1000, 0.05)
            for event in pygame.event.get():
                running = self.handle_event(event) and running
            self.update(dt)
            self.draw()
        pygame.quit()


if __name__ == "__main__":
    Game().run()
