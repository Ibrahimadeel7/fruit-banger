import math
import random
import sys

import pygame


# -----------------------------
# School Exhibition Pygame Game
# -----------------------------
# Theme: Catch the falling fruits.
# Controls: Left / Right arrows or A / D
# Goal: Catch fruits, avoid bombs, beat your high score.


WIDTH, HEIGHT = 1000, 650
FPS = 60


BG_TOP = (14, 24, 56)
BG_BOTTOM = (8, 10, 25)
WHITE = (245, 247, 255)
RED = (255, 90, 90)
MINT = (115, 255, 220)
CYAN = (120, 220, 255)
APPLE_RED = (230, 65, 70)
MANGO = (255, 188, 72)
GRAPE = (156, 96, 255)
LIME = (125, 224, 96)


class Catcher:
    def __init__(self):
        self.width = 190
        self.height = 30
        self.x = WIDTH // 2 - self.width // 2
        self.y = HEIGHT - 80
        self.speed = 11
        self.glow_pulse = 0.0

    @property
    def rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

    def update(self, keys):
        move_left = keys[pygame.K_LEFT] or keys[pygame.K_a]
        move_right = keys[pygame.K_RIGHT] or keys[pygame.K_d]

        if move_left:
            self.x -= self.speed
        if move_right:
            self.x += self.speed

        self.x = max(20, min(WIDTH - self.width - 20, self.x))
        self.glow_pulse += 0.12

    def draw(self, surface):
        body_rect = self.rect
        glow = 12 + int(6 * math.sin(self.glow_pulse))

        glow_surf = pygame.Surface((self.width + 2 * glow, self.height + 2 * glow), pygame.SRCALPHA)
        pygame.draw.rect(glow_surf, (60, 255, 210, 80), (0, 0, self.width + 2 * glow, self.height + 2 * glow), border_radius=18)
        surface.blit(glow_surf, (self.x - glow, self.y - glow))

        pygame.draw.rect(surface, (163, 97, 46), body_rect, border_radius=16)
        pygame.draw.rect(surface, (235, 188, 135), body_rect, width=3, border_radius=16)

        rim_rect = body_rect.inflate(-10, -body_rect.height + 12)
        pygame.draw.rect(surface, (245, 218, 170), rim_rect, border_radius=10)


class FallingItem:
    def __init__(self, level):
        self.kind = "fruit" if random.random() > 0.12 else "bomb"
        self.size = random.randint(16, 26)
        self.x = random.randint(25, WIDTH - 25)
        self.y = -random.randint(30, 260)
        self.speed = random.uniform(2.0, 3.2) + (level - 1) * 0.20
        self.wobble_t = random.uniform(0, math.pi * 2)
        self.fruit_type = random.choice(["apple", "mango", "grape", "lime"])

    def update(self):
        self.y += self.speed
        self.wobble_t += 0.05
        self.x += math.sin(self.wobble_t) * 0.8

    def off_screen(self):
        return self.y - self.size > HEIGHT + 10

    def rect(self):
        return pygame.Rect(int(self.x - self.size), int(self.y - self.size), self.size * 2, self.size * 2)

    def draw(self, surface):
        if self.kind == "fruit":
            draw_fruit(surface, (int(self.x), int(self.y)), self.size, self.fruit_type)
        else:
            pygame.draw.circle(surface, RED, (int(self.x), int(self.y)), self.size)
            pygame.draw.circle(surface, (40, 10, 10), (int(self.x), int(self.y)), self.size, 3)
            pygame.draw.line(surface, WHITE, (int(self.x), int(self.y - self.size)), (int(self.x + 8), int(self.y - self.size - 10)), 3)


class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.vx = random.uniform(-3.0, 3.0)
        self.vy = random.uniform(-4.0, -1.0)
        self.life = random.randint(20, 35)
        self.color = color
        self.radius = random.randint(2, 4)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.12
        self.life -= 1

    def draw(self, surface):
        if self.life > 0:
            alpha = max(20, min(255, self.life * 8))
            dot = pygame.Surface((self.radius * 2, self.radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(dot, (*self.color, alpha), (self.radius, self.radius), self.radius)
            surface.blit(dot, (self.x - self.radius, self.y - self.radius))


def draw_fruit(surface, center, radius, fruit_type):
    cx, cy = center
    body_color = APPLE_RED
    shine_color = (255, 170, 180)
    if fruit_type == "mango":
        body_color = MANGO
        shine_color = (255, 220, 145)
    elif fruit_type == "grape":
        body_color = GRAPE
        shine_color = (210, 170, 255)
    elif fruit_type == "lime":
        body_color = LIME
        shine_color = (195, 255, 165)

    pygame.draw.circle(surface, body_color, (cx, cy), radius)
    pygame.draw.circle(surface, (255, 255, 255), (cx - radius // 3, cy - radius // 3), max(3, radius // 4))
    pygame.draw.line(surface, (95, 55, 18), (cx, cy - radius), (cx + 2, cy - radius - 8), 3)
    leaf = [(cx + 3, cy - radius - 6), (cx + 16, cy - radius - 9), (cx + 8, cy - radius + 2)]
    pygame.draw.polygon(surface, (70, 185, 92), leaf)
    pygame.draw.circle(surface, shine_color, (cx - radius // 2, cy - radius // 2), max(2, radius // 6), 1)


def draw_gradient(surface, top_color, bottom_color):
    for y in range(HEIGHT):
        t = y / HEIGHT
        r = int(top_color[0] * (1 - t) + bottom_color[0] * t)
        g = int(top_color[1] * (1 - t) + bottom_color[1] * t)
        b = int(top_color[2] * (1 - t) + bottom_color[2] * t)
        pygame.draw.line(surface, (r, g, b), (0, y), (WIDTH, y))


def draw_background_decor(surface, time_tick):
    # Soft moving circles to make background feel alive.
    for i in range(8):
        x = int((i * 130 + (time_tick * (0.6 + i * 0.03))) % (WIDTH + 200) - 100)
        y = 80 + i * 65
        radius = 30 + (i % 3) * 10
        orb = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(orb, (95, 145, 255, 30), (radius, radius), radius)
        surface.blit(orb, (x - radius, y - radius))

    # Tiny twinkles for a premium look.
    for i in range(24):
        tx = (i * 91 + int(time_tick * 1.8 + i * 13)) % WIDTH
        ty = (i * 53 + int(time_tick * 0.8 + i * 7)) % HEIGHT
        tw = 2 + (i % 2)
        pygame.draw.circle(surface, (180, 210, 255), (tx, ty), tw)


def make_ui_fonts():
    return {
        "title": pygame.font.SysFont("Segoe UI", 66, bold=True),
        "big": pygame.font.SysFont("Segoe UI", 38, bold=True),
        "mid": pygame.font.SysFont("Segoe UI", 28, bold=True),
        "small": pygame.font.SysFont("Segoe UI", 22),
    }


def draw_center_text(surface, text, font, color, y):
    render = font.render(text, True, color)
    x = WIDTH // 2 - render.get_width() // 2
    surface.blit(render, (x, y))


def run():
    pygame.init()
    pygame.display.set_caption("Fruit Catcher - Exhibition Edition")
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()
    fonts = make_ui_fonts()

    catcher = Catcher()
    items = []
    particles = []

    score = 0
    high_score = 0
    lives = 4
    level = 1

    spawn_timer = 0
    spawn_every = 48
    tick = 0

    game_state = "menu"  # menu, playing, game_over

    while True:
        dt = clock.tick(FPS)
        tick += dt * 0.06

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if game_state == "menu" and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    game_state = "playing"
                elif game_state == "game_over" and event.key in (pygame.K_r, pygame.K_RETURN):
                    catcher = Catcher()
                    items.clear()
                    particles.clear()
                    score = 0
                    lives = 4
                    level = 1
                    spawn_every = 48
                    game_state = "playing"
                elif event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

        draw_gradient(screen, BG_TOP, BG_BOTTOM)
        draw_background_decor(screen, tick)

        if game_state == "menu":
            draw_center_text(screen, "FRUIT CATCHER", fonts["title"], WHITE, 150)
            draw_center_text(screen, "School Exhibition Edition", fonts["mid"], CYAN, 235)
            draw_center_text(screen, "Move: A / D or Arrow Keys", fonts["small"], WHITE, 320)
            draw_center_text(screen, "Catch fruits, avoid bombs", fonts["small"], WHITE, 355)
            draw_center_text(screen, "Press SPACE or ENTER to Start", fonts["big"], MINT, 430)

            demo_x = WIDTH // 2 + int(math.sin(tick * 0.12) * 260)
            draw_fruit(screen, (demo_x, 520), 20, random.choice(["apple", "mango", "grape", "lime"]))
            catcher.draw(screen)

        elif game_state == "playing":
            keys = pygame.key.get_pressed()
            catcher.update(keys)

            spawn_timer += 1
            if spawn_timer >= spawn_every:
                items.append(FallingItem(level))
                spawn_timer = 0

            for item in items[:]:
                item.update()
                hit = item.rect().colliderect(catcher.rect)

                if hit:
                    if item.kind == "fruit":
                        score += 10
                        for _ in range(12):
                            particles.append(Particle(item.x, item.y, random.choice([APPLE_RED, MANGO, GRAPE, LIME])))
                    else:
                        lives -= 1
                        for _ in range(18):
                            particles.append(Particle(item.x, item.y, RED))
                    items.remove(item)
                    continue

                if item.off_screen():
                    if item.kind == "fruit":
                        # Easier mode: missing a fruit does not cost a life.
                        pass
                    items.remove(item)

            for p in particles[:]:
                p.update()
                if p.life <= 0:
                    particles.remove(p)

            level = 1 + score // 160
            spawn_every = max(26, 48 - level * 2)

            for item in items:
                item.draw(screen)
            for p in particles:
                p.draw(screen)
            catcher.draw(screen)

            score_txt = fonts["mid"].render(f"Score: {score}", True, WHITE)
            level_txt = fonts["mid"].render(f"Level: {level}", True, CYAN)
            lives_txt = fonts["mid"].render(f"Lives: {lives}", True, MINT if lives > 1 else RED)
            high_txt = fonts["small"].render(f"Best: {high_score}", True, WHITE)

            screen.blit(score_txt, (28, 20))
            screen.blit(level_txt, (28, 54))
            screen.blit(lives_txt, (28, 88))
            screen.blit(high_txt, (28, 124))

            if lives <= 0:
                high_score = max(high_score, score)
                game_state = "game_over"

        elif game_state == "game_over":
            draw_center_text(screen, "GAME OVER", fonts["title"], RED, 170)
            draw_center_text(screen, f"Score: {score}", fonts["big"], WHITE, 290)
            draw_center_text(screen, f"Best Score: {high_score}", fonts["mid"], CYAN, 345)
            draw_center_text(screen, "Press R or ENTER to Play Again", fonts["mid"], MINT, 430)
            draw_center_text(screen, "Press ESC to Quit", fonts["small"], WHITE, 478)

            catcher.draw(screen)

        pygame.display.flip()


if __name__ == "__main__":
    run()
