import sys
import pygame
from Const import (
    COLOR_BLACK,
    COLOR_PURPLE_BG,
    COLOR_WHITE,
    COLOR_YELLOW,
    FPS,
    WIN_HEIGHT,
    WIN_WIDTH,
)

MENU_OPTIONS = ("NEW GAME", "EXIT")


class Menu:
    def __init__(self, window: pygame.Surface):
        self.window = window
        self.clock = pygame.time.Clock()
        self.title_font = pygame.font.SysFont("arial", 42, bold=True)
        self.option_font = pygame.font.SysFont("arial", 28, bold=True)
        self.selected = 0

    def run(self) -> str:
        while True:
            self.clock.tick(FPS)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP:
                        self.selected = (self.selected - 1) % len(MENU_OPTIONS)
                    elif event.key == pygame.K_DOWN:
                        self.selected = (self.selected + 1) % len(MENU_OPTIONS)
                    elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        chosen = MENU_OPTIONS[self.selected]
                        if chosen == "NEW GAME":
                            return "NEW GAME"
                        if chosen == "EXIT":
                            pygame.quit()
                            sys.exit()

            self.window.fill(COLOR_PURPLE_BG)
            title_surf = self.title_font.render("SALA DE ESPERA BIOMÉDICA", True, COLOR_WHITE)
            self.window.blit(title_surf, title_surf.get_rect(center=(WIN_WIDTH // 2, WIN_HEIGHT // 3)))

            for idx, option in enumerate(MENU_OPTIONS):
                cor = COLOR_YELLOW if idx == self.selected else COLOR_WHITE
                opt_surf = self.option_font.render(option, True, cor)
                rect = opt_surf.get_rect(center=(WIN_WIDTH // 2, WIN_HEIGHT // 2 + idx * 55))
                self.window.blit(opt_surf, rect)

            pygame.display.flip()
