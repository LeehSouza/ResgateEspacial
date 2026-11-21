import random
import sys
from abc import ABC, abstractmethod
import pygame
from Const import (
    WIN_WIDTH,
    WIN_HEIGHT,
    FPS,
    COLOR_PURPLE_BG,
    COLOR_PURPLE_LIGHT,
    COLOR_WHITE,
    COLOR_YELLOW,
    COLOR_CYAN,
    COLOR_RED,
    COLOR_METEOR,
    WIN_STARS,
    INITIAL_LIVES,
)


# 1. Classe Abstrata (ABC) para entidades do jogo
class EntidadeJogo(ABC):
    def __init__(self, x: int, y: int, width: int, height: int):
        self.rect = pygame.Rect(x, y, width, height)

    @abstractmethod
    def update(self):
        pass

    @abstractmethod
    def draw(self, window):
        pass


# Astronauta com estrelinhas/acessórios aparecendo no uniforme conforme desvia
class Astronauta(EntidadeJogo):
    def __init__(self, x: int, y: int):
        super().__init__(x, y, 42, 52)
        self.speed = 6
        self.stars = 0

    def update(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and self.rect.left > 0:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] and self.rect.right < WIN_WIDTH:
            self.rect.x += self.speed

    def draw(self, window):
        pygame.draw.rect(window, COLOR_PURPLE_LIGHT, self.rect, border_radius=12)
        pygame.draw.circle(window, COLOR_WHITE, (self.rect.centerx, self.rect.y + 16), 11)
        for i in range(min(self.stars, 5)):
            star_x = self.rect.x + 8 + (i * 6)
            pygame.draw.circle(window, COLOR_YELLOW, (star_x, self.rect.y + 38), 2)


# Meteoro (desafio)
class Meteoro(EntidadeJogo):
    def __init__(self, x: int, y: int, size: int, speed: int):
        super().__init__(x, y, size, size)
        self.speed = speed

    def update(self):
        self.rect.y += self.speed

    def draw(self, window):
        radius = self.rect.width // 2
        pygame.draw.circle(window, COLOR_METEOR, self.rect.center, radius)
        pygame.draw.circle(
            window,
            (120, 30, 30),
            (self.rect.centerx - 4, self.rect.centery - 4),
            max(3, radius // 3),
        )


# 2. Factory para criar meteoros do nível
class MeteorFactory:
    @staticmethod
    def create_meteor(level: int = 1) -> Meteoro:
        size = random.randint(28, 44)
        x = random.randint(0, WIN_WIDTH - size)
        y = -size
        speed = random.randint(4, 7) + level
        return Meteoro(x, y, size, speed)


# 3. Background com Parallax e movimento contínuo do Level 1
class ParallaxBackground:
    def __init__(self):
        self.far_stars = [[random.randint(0, WIN_WIDTH), random.randint(0, WIN_HEIGHT)] for _ in range(45)]
        self.near_stars = [[random.randint(0, WIN_WIDTH), random.randint(0, WIN_HEIGHT)] for _ in range(22)]

    def update(self):
        for star in self.far_stars:
            star[1] += 1
            if star[1] > WIN_HEIGHT:
                star[1] = 0
                star[0] = random.randint(0, WIN_WIDTH)

        for star in self.near_stars:
            star[1] += 3
            if star[1] > WIN_HEIGHT:
                star[1] = 0
                star[0] = random.randint(0, WIN_WIDTH)

    def draw(self, window):
        window.fill(COLOR_PURPLE_BG)
        for x, y in self.far_stars:
            pygame.draw.circle(window, (130, 110, 170), (x, y), 1)
        for x, y in self.near_stars:
            pygame.draw.circle(window, COLOR_WHITE, (x, y), 2)


# 4. Classe Game gerenciando o loop principal
class Game:
    def __init__(self, window):
        self.window = window
        self.clock = pygame.time.Clock()
        self.bg = ParallaxBackground()

    def run_level_1(self):
        player = Astronauta(WIN_WIDTH // 2 - 21, WIN_HEIGHT - 85)
        meteors = []
        spawn_timer = 0
        lives = INITIAL_LIVES
        won = False

        font_hud = pygame.font.SysFont("arial", 22, bold=True)
        font_end = pygame.font.SysFont("arial", 38, bold=True)

        while True:
            self.clock.tick(FPS)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

            self.bg.update()
            player.update()

            spawn_timer += 1
            if spawn_timer >= 30:
                meteors.append(MeteorFactory.create_meteor(level=1))
                spawn_timer = 0

            active_meteors = []
            for meteor in meteors:
                meteor.update()
                if player.rect.colliderect(meteor.rect):
                    lives -= 1
                    if lives <= 0:
                        won = False
                        return self._end_screen(won, player.stars, font_end)
                elif meteor.rect.top > WIN_HEIGHT:
                    player.stars += 1
                    if player.stars >= WIN_STARS:
                        won = True
                        return self._end_screen(won, player.stars, font_end)
                else:
                    active_meteors.append(meteor)
            meteors = active_meteors

            self.bg.draw(self.window)
            player.draw(self.window)
            for meteor in meteors:
                meteor.draw(self.window)

            hud_surf = font_hud.render(
                f"Vidas: {lives}   |   Estrelinhas: {player.stars}/{WIN_STARS}",
                True,
                COLOR_YELLOW,
            )
            self.window.blit(hud_surf, (20, 20))
            pygame.display.flip()

    def _end_screen(self, won: bool, stars: int, font_end):
        self.bg.draw(self.window)
        msg = "VOCÊ VENCEU A MISSÃO!" if won else "GAME OVER! TENTE NOVAMENTE!"
        cor = COLOR_CYAN if won else COLOR_RED

        msg_surf = font_end.render(msg, True, cor)
        sub_surf = pygame.font.SysFont("arial", 22).render(
            f"Estrelinhas coletadas: {stars}/{WIN_STARS}",
            True,
            COLOR_WHITE,
        )

        self.window.blit(msg_surf, (WIN_WIDTH // 2 - msg_surf.get_width() // 2, WIN_HEIGHT // 2 - 45))
        self.window.blit(sub_surf, (WIN_WIDTH // 2 - sub_surf.get_width() // 2, WIN_HEIGHT // 2 + 10))
        pygame.display.flip()
        pygame.time.wait(2500)