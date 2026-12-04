import pygame
import random
import math
import sys

pygame.init()

WIDTH, HEIGHT = 950, 650
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Cozy Paper Airplanes & Starry Sky — Pygame")
clock = pygame.time.Clock()

# Palette Nocturne Cosy & Pastel
SKY_TOP = (12, 16, 34)
SKY_BOTTOM = (24, 28, 54)
MOON_CREAM = (255, 245, 210)
CLOUD_COLOR = (34, 40, 72)
TEXT_COLOR = (245, 246, 255)
GRAY = (138, 146, 172)

PLANE_PALETTES = [
    {"name": "Rose Pastel", "wing_top": (255, 188, 214), "wing_fold": (228, 142, 178), "trail": (255, 195, 220)},
    {"name": "Crème Lunaire", "wing_top": (252, 244, 228), "wing_fold": (218, 206, 184), "trail": (255, 246, 215)},
    {"name": "Bleu Ciel", "wing_top": (175, 224, 255), "wing_fold": (128, 182, 228), "trail": (185, 232, 255)},
    {"name": "Lavande", "wing_top": (212, 188, 255), "wing_fold": (172, 144, 226), "trail": (220, 198, 255)},
]

font_medium = pygame.font.SysFont("Arial", 20, bold=True)
font_small = pygame.font.SysFont("Arial", 14)


class WindStreak:
    def __init__(self, x=None, y=None, boost=False):
        self.x = float(x if x is not None else random.uniform(-60, WIDTH))
        self.y = float(y if y is not None else random.uniform(85, HEIGHT - 70))
        self.speed = random.uniform(4.5, 7.5) if boost else random.uniform(1.8, 3.4)
        self.length = random.randint(45, 95)
        self.alpha = random.randint(45, 95)

    def update(self):
        self.x += self.speed
        if self.x > WIDTH + 100:
            self.x = -100
            self.y = random.uniform(85, HEIGHT - 70)

    def draw(self, surface):
        surf = pygame.Surface((self.length, 4), pygame.SRCALPHA)
        pygame.draw.line(surf, (195, 218, 255, self.alpha), (0, 2), (self.length, 2), 2)
        surface.blit(surf, (int(self.x), int(self.y)))


class PaperAirplane:
    def __init__(self, x, y, vx, vy, palette):
        self.x = float(x)
        self.y = float(y)
        self.vx = float(vx)
        self.vy = float(vy)
        self.palette = palette
        self.angle = math.atan2(self.vy, self.vx)
        self.trail = []
        self.flutter_phase = random.uniform(0, math.pi * 2)

    def update(self, mouse_pos, wind_boost):
        self.flutter_phase += 0.08

        # Portance aérodynamique douce + légère gravité
        speed = math.hypot(self.vx, self.vy)
        lift = min(0.065, speed * 0.015)
        self.vy += 0.048 - lift

        # Courant d'air naturel + rafale éventuelle
        self.vx += 0.012 + (0.08 if wind_boost > 0 else 0.0)
        self.vy -= (0.05 if wind_boost > 0 else 0.0)

        # Interaction douce avec le curseur (courant ascendant)
        if mouse_pos[1] > 75:
            dx = self.x - mouse_pos[0]
            dy = self.y - mouse_pos[1]
            dist = math.hypot(dx, dy)
            if 0 < dist < 115:
                influence = (115 - dist) / 115
                self.vy -= influence * 0.14
                self.vx += (0.08 if dx >= 0 else -0.05) * influence

        # Frottement de l'air et vitesse minimale de croisière
        self.vx *= 0.992
        self.vy *= 0.985
        if abs(self.vx) < 1.8:
            self.vx = 1.8 if self.vx >= 0 else -1.8

        self.x += self.vx
        self.y += self.vy + math.sin(self.flutter_phase) * 0.25

        # Orientation fluide vers le vecteur vitesse
        target_angle = math.atan2(self.vy, self.vx)
        diff = (target_angle - self.angle + math.pi) % (2 * math.pi) - math.pi
        self.angle += diff * 0.15

        # Bouclage doux aux bords de l'écran
        if self.x > WIDTH + 45:
            self.x = -40
            self.trail.clear()
        elif self.x < -45:
            self.x = WIDTH + 40
            self.trail.clear()

        if self.y > HEIGHT - 45:
            self.y = HEIGHT - 45
            self.vy = -abs(self.vy) * 0.65 - 1.2
        elif self.y < 85:
            self.y = 85
            self.vy = abs(self.vy) * 0.5

        self.trail.append((self.x, self.y))
        if len(self.trail) > 26:
            self.trail.pop(0)

    def draw(self, surface):
        # Traînée lumineuse derrière l'avion
        if len(self.trail) > 2:
            for i in range(1, len(self.trail)):
                alpha = int((i / len(self.trail)) * 110)
                p1 = self.trail[i - 1]
                p2 = self.trail[i]
                seg = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                pygame.draw.line(seg, (*self.palette["trail"], alpha), p1, p2, 2)
                surface.blit(seg, (0, 0))

        # Géométrie pliée de l'avion en papier orientée selon self.angle
        cos_a = math.cos(self.angle)
        sin_a = math.sin(self.angle)

        def rot(lx, ly):
            return (self.x + lx * cos_a - ly * sin_a, self.y + lx * sin_a + ly * cos_a)

        nose = rot(22, 0)
        top_wing = rot(-16, -14)
        fold_mid = rot(-11, -2)
        keel_bottom = rot(-15, 7)

        # Aile principale supérieure
        pygame.draw.polygon(surface, self.palette["wing_top"], [nose, top_wing, fold_mid])
        # Pli central et quille inférieure ombrée
        pygame.draw.polygon(surface, self.palette["wing_fold"], [nose, fold_mid, keel_bottom])
        pygame.draw.line(surface, (255, 255, 255), nose, fold_mid, 1)


def draw_starry_sky(surface, stars, clouds, ticks):
    # Dégradé nocturne doux
    for row in range(0, HEIGHT, 10):
        t = row / HEIGHT
        r = int(SKY_TOP[0] * (1 - t) + SKY_BOTTOM[0] * t)
        g = int(SKY_TOP[1] * (1 - t) + SKY_BOTTOM[1] * t)
        b = int(SKY_TOP[2] * (1 - t) + SKY_BOTTOM[2] * t)
        pygame.draw.rect(surface, (r, g, b), (0, row, WIDTH, 10))

    # Lune lumineuse avec halo doux
    mx, my = WIDTH - 145, 130
    halo = pygame.Surface((130, 130), pygame.SRCALPHA)
    pygame.draw.circle(halo, (*MOON_CREAM, 26), (65, 65), 62)
    surface.blit(halo, (mx - 65, my - 65))
    pygame.draw.circle(surface, MOON_CREAM, (mx, my), 26)
    pygame.draw.circle(surface, SKY_TOP, (mx + 10, my - 7), 22)

    # Étoiles scintillantes
    for sx, sy, sphase, ssize in stars:
        b = int(130 + math.sin(ticks * 0.003 + sphase) * 95)
        pygame.draw.circle(surface, (b, b + 8, 255), (sx, sy), ssize)

    # Nuages doux en arrière-plan
    for cx, cy, cw, ch in clouds:
        pygame.draw.ellipse(surface, CLOUD_COLOR, (cx, cy, cw, ch))
        pygame.draw.ellipse(surface, CLOUD_COLOR, (cx + cw * 0.25, cy - ch * 0.28, cw * 0.65, ch * 0.9))


stars = [
    (random.randint(30, WIDTH - 30), random.randint(75, HEIGHT - 80), random.uniform(0, math.pi * 2), random.choice([1, 2]))
    for _ in range(42)
]
clouds = [
    (90, 195, 165, 44),
    (430, 145, 195, 48),
    (660, 465, 210, 52),
    (170, 510, 180, 46),
]

planes = [
    PaperAirplane(180, 240, 3.2, -0.4, PLANE_PALETTES[0]),
    PaperAirplane(460, 330, 2.8, 0.2, PLANE_PALETTES[1]),
    PaperAirplane(310, 175, 3.5, -0.2, PLANE_PALETTES[2]),
]
wind_streaks = [WindStreak() for _ in range(14)]
wind_boost = 0.0
drag_start = None

running = True
while running:
    mouse_pos = pygame.mouse.get_pos()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and mouse_pos[1] > 75:
                drag_start = mouse_pos

        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1 and drag_start is not None:
                sx, sy = drag_start
                ex, ey = mouse_pos
                vx = (ex - sx) * 0.045
                vy = (ey - sy) * 0.045
                if math.hypot(vx, vy) < 1.2:
                    vx, vy = random.uniform(2.8, 4.2), random.uniform(-1.0, -0.3)
                if len(planes) >= 12:
                    planes.pop(0)
                planes.append(PaperAirplane(sx, sy, vx, vy, random.choice(PLANE_PALETTES)))
                drag_start = None

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_w:
                wind_boost = 1.0
                for _ in range(6):
                    wind_streaks.append(WindStreak(boost=True))
            elif event.key == pygame.K_r:
                planes = [
                    PaperAirplane(180, 240, 3.2, -0.4, PLANE_PALETTES[0]),
                    PaperAirplane(460, 330, 2.8, 0.2, PLANE_PALETTES[1]),
                ]
                wind_boost = 0.0

    wind_boost = max(0.0, wind_boost - 0.015)
    if len(wind_streaks) > 22:
        wind_streaks = wind_streaks[-22:]

    for ws in wind_streaks:
        ws.update()

    for plane in planes:
        plane.update(mouse_pos, wind_boost)

    # --- RENDU GRAPHIQUE ---
    draw_starry_sky(screen, stars, clouds, pygame.time.get_ticks())

    for ws in wind_streaks:
        ws.draw(screen)

    for plane in planes:
        plane.draw(screen)

    # Ligne de visée lors d'un lancer au cliquer-glisser
    if drag_start is not None:
        pygame.draw.line(screen, (255, 225, 165), drag_start, mouse_pos, 2)
        pygame.draw.circle(screen, (255, 225, 165), drag_start, 5)

    # --- HUD ET INSTRUCTIONS ---
    title_txt = font_medium.render("COZY PAPER AIRPLANES — VOL NOCTURNE & COURANTS D'AIR", True, TEXT_COLOR)
    screen.blit(title_txt, (WIDTH // 2 - title_txt.get_width() // 2, 12))

    stats_txt = font_small.render(
        f"Avions en vol : {len(planes)} | Courant d'air : {'Fort' if wind_boost > 0.2 else 'Doux'}",
        True,
        PLANE_PALETTES[0]["wing_top"],
    )
    screen.blit(stats_txt, (40, 42))

    inst_txt = font_small.render("CLIQUER-GLISSER : Lancer avion | SOURIS : Portance | W : Rafale | R : Reset", True, GRAY)
    screen.blit(inst_txt, (WIDTH - inst_txt.get_width() - 40, 42))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()