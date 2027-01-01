"""
Pygame animation for a year-themed countdown and fireworks.

new_year_animation.py  —  a REAL, runnable version of the New Year animation.

It truly does the animation (no pre-rendered video):
    1. White particles fly together and form "2026"
    2. Countdown 10 -> 1 (0.4 s each, like time.sleep(0.4))
    3. fireworks(points=1200) creates exactly 1200 firework particles
    4. Those SAME 1200 particles gather and form golden "2027"
    5. "Happy New Year!" appears

Requirements : Python 3.9+ and pygame
Install      : pip install pygame
Run          : python new_year_animation.py
Controls     : Q / ESC = quit      R = restart      F = fullscreen

"""

import math
import random
import sys
import time

import pygame

WIDTH, HEIGHT = 1280, 720
FPS = 60
NAME = "MIDMahin"
COUNT_STEP = 0.4
FIREWORK_POINTS = 1200

T_FORM_END = 2.2
T_SCATTER_END = 2.8
T_COUNT_END = T_SCATTER_END + 10 * COUNT_STEP
T_GATHER_START = T_COUNT_END + 4.0
GATHER_DUR = 2.0

GOLD = (255, 205, 80)
FIREWORK_COLORS = [
    (255, 95, 95),
    (90, 160, 255),
    (255, 215, 80),
    (180, 140, 255),
    (110, 255, 170),
    (255, 160, 70),
]

random.seed(42)


def ease_out(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def ease_inout(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def text_points(text, font_size, center, count):
    font = pygame.font.Font(None, font_size)
    surf = font.render(text, True, (255, 255, 255))
    w, h = surf.get_size()
    points = []
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            px = surf.get_at((x, y))
            ink = px[3] if len(px) > 3 else px[0]
            if ink > 80:
                points.append((center[0] - w // 2 + x, center[1] - h // 2 + y))
    if not points:
        return [(center[0], center[1])] * count
    return [random.choice(points) for _ in range(count)]


def lerp_color(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


class Particle:
    __slots__ = ("x", "y", "vx", "vy", "color", "orig", "target", "gather_from", "gold")

    def __init__(self, x, y, vx, vy, color):
        self.x, self.y = x, y
        self.vx, self.vy = vx, vy
        self.color = color
        self.orig = color
        self.target = (x, y)
        self.gather_from = (x, y)
        self.gold = color


def countdown(number):
    print(number, flush=True)


def fireworks(points=FIREWORK_POINTS):
    particles = []
    per_burst = points // 6
    centers = [(520, 250), (760, 205), (610, 300), (800, 320), (470, 340), (660, 185)]
    for i in range(6):
        cx, cy = centers[i]
        color = FIREWORK_COLORS[i]
        n = per_burst if i < 5 else points - per_burst * 5
        for _ in range(n):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(35, 205) * random.uniform(0.7, 1.3)
            jitter = tuple(max(0, min(255, c + random.randint(-14, 14))) for c in color)
            particles.append(
                Particle(
                    cx, cy, math.cos(angle) * speed, math.sin(angle) * speed, jitter
                )
            )
    return particles


def new_year():
    return "2027"


class Show:
    def __init__(self, screen):
        self.screen = screen
        self.cx, self.cy = WIDTH // 2, 330
        self.start = time.time()
        self.phase_events_done = set()

        self.stars = [
            (
                random.uniform(0, WIDTH),
                random.uniform(0, HEIGHT),
                random.uniform(0, 6.28),
                random.uniform(0.8, 2.0),
            )
            for _ in range(170)
        ]

        self.p2026 = []
        targets26 = text_points("2026", 380, (self.cx, self.cy), 1100)
        for tx, ty in targets26:
            p = Particle(
                tx + random.gauss(0, 130),
                ty - 60 + random.gauss(0, 130),
                0,
                0,
                (235, 235, 235),
            )
            p.target = (tx, ty)
            p.gather_from = (p.x, p.y)
            p.vx = random.gauss(0, 1)
            p.vy = random.gauss(0, 1) - 0.4
            self.p2026.append(p)

        self.fireworks_particles = []
        self.gather_t0 = None

        self.font_count = pygame.font.Font(None, 340)
        self.font_hny = pygame.font.Font(None, 72)
        self.font_name = pygame.font.Font(None, 26)

    def fire_event(self, name):
        if name in self.phase_events_done:
            return
        self.phase_events_done.add(name)
        if name == "countdown_start":
            print("Get ready!", flush=True)
        elif name == "fireworks":
            print("Here come the fireworks!", flush=True)
            self.fireworks_particles = fireworks(points=FIREWORK_POINTS)
        elif name == "gather":
            self.prepare_gathering()
        elif name == "happy":
            print(f"Happy New Year, {new_year()}!", flush=True)

    def prepare_gathering(self):
        self.gather_t0 = time.time()
        targets = text_points(
            "2027", 380, (self.cx, self.cy), len(self.fireworks_particles)
        )
        by_particle = sorted(
            range(len(self.fireworks_particles)),
            key=lambda i: self.fireworks_particles[i].x,
        )
        by_target = sorted(range(len(targets)), key=lambda i: targets[i][0])
        for pi, ti in zip(by_particle, by_target):
            p = self.fireworks_particles[pi]
            p.gather_from = (p.x, p.y)
            p.orig = p.color
            p.target = targets[ti]
            p.gold = tuple(max(0, min(255, c + random.randint(-22, 22))) for c in GOLD)

    def update(self, dt):
        t = time.time() - self.start

        if t >= T_SCATTER_END:
            self.fire_event("countdown_start")
        if t >= T_COUNT_END:
            self.fire_event("fireworks")
        if t >= T_GATHER_START:
            self.fire_event("gather")
        if t >= T_GATHER_START + GATHER_DUR:
            self.fire_event("happy")

        if t < T_SCATTER_END:
            p = ease_out(t / 1.6)
            for pt in self.p2026:
                pt.x = pt.gather_from[0] + (pt.target[0] - pt.gather_from[0]) * p
                pt.y = pt.gather_from[1] + (pt.target[1] - pt.gather_from[1]) * p
                if t > T_FORM_END:
                    q = (t - T_FORM_END) / (T_SCATTER_END - T_FORM_END)
                    pt.x += pt.vx * q * q * 160
                    pt.y += pt.vy * q * q * 160

        if T_SCATTER_END <= t < T_COUNT_END:
            idx = int((t - T_SCATTER_END) / COUNT_STEP)
            if f"n{idx}" not in self.phase_events_done:
                self.phase_events_done.add(f"n{idx}")
                countdown(10 - idx)

        if self.fireworks_particles and self.gather_t0 is None:
            drag = math.exp(-0.75 * dt)
            for pt in self.fireworks_particles:
                pt.vx *= drag
                pt.vy = pt.vy * drag + 38 * dt
                pt.x += pt.vx * dt
                pt.y += pt.vy * dt

        if self.gather_t0 is not None:
            p = ease_inout((time.time() - self.gather_t0) / GATHER_DUR)
            for pt in self.fireworks_particles:
                pt.x = pt.gather_from[0] + (pt.target[0] - pt.gather_from[0]) * p
                pt.y = pt.gather_from[1] + (pt.target[1] - pt.gather_from[1]) * p
                pt.color = lerp_color(pt.orig, pt.gold, p)

    def draw(self):
        t = time.time() - self.start
        for y in range(0, HEIGHT, 4):
            f = y / HEIGHT
            pygame.draw.rect(
                self.screen,
                (int(6 + 6 * f), int(10 + 10 * f), int(24 + 22 * f)),
                (0, y, WIDTH, 4),
            )
        for x, y, ph, s in self.stars:
            a = 0.45 + 0.55 * (0.5 + 0.5 * math.sin(t * 2 + ph))
            c = int(120 * a)
            pygame.draw.circle(
                self.screen, (c, c, 255), (int(x), int(y)), max(1, int(s))
            )

        if t < T_SCATTER_END:
            fade = 1.0
            if t > T_FORM_END:
                fade = max(0.0, 1 - (t - T_FORM_END) / (T_SCATTER_END - T_FORM_END))
            bright = int(235 * (0.45 + 0.55 * fade))
            for pt in self.p2026:
                if 0 <= pt.x < WIDTH and 0 <= pt.y < HEIGHT:
                    pygame.draw.circle(
                        self.screen, (bright, bright, bright), (int(pt.x), int(pt.y)), 2
                    )

        if T_SCATTER_END <= t < T_COUNT_END:
            idx = int((t - T_SCATTER_END) / COUNT_STEP)
            local = ((t - T_SCATTER_END) / COUNT_STEP) % 1.0
            alpha = 1.0 if local < 0.8 else max(0.0, 1 - (local - 0.8) / 0.2)
            grey = int(215 * alpha)
            surf = self.font_count.render(str(10 - idx), True, (grey, grey, grey))
            rect = surf.get_rect(center=(self.cx, self.cy))
            self.screen.blit(surf, rect)

        for pt in self.fireworks_particles:
            if 0 <= pt.x < WIDTH and 0 <= pt.y < HEIGHT:
                pygame.draw.circle(self.screen, pt.color, (int(pt.x), int(pt.y)), 2)

        if t >= T_GATHER_START + GATHER_DUR:
            surf = self.font_hny.render("Happy New Year!", True, (235, 220, 180))
            self.screen.blit(surf, surf.get_rect(center=(self.cx, self.cy + 150)))
            name_surf = self.font_name.render(f"— {NAME}", True, (118, 128, 142))
            self.screen.blit(
                name_surf, name_surf.get_rect(center=(self.cx, HEIGHT - 30))
            )


def main():
    pygame.init()
    pygame.display.set_caption("Happy New Year, 2027")
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()
    show = Show(screen)

    print("The New Year celebration is ready.")
    print("Press Q or Escape to close, R to restart, or F to switch screen mode.", flush=True)

    running = True
    while running:
        dt = min(clock.tick(FPS) / 1000.0, 0.05)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_q, pygame.K_ESCAPE):
                    running = False
                elif event.key == pygame.K_r:
                    show = Show(screen)
                    print("\nStarting the celebration again\n", flush=True)
                elif event.key == pygame.K_f:
                    pygame.display.toggle_fullscreen()
        show.update(dt)
        show.draw()
        pygame.display.flip()

    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()
