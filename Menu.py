import os
import sys
import pygame
from Const import (
    WIN_WIDTH,
    WIN_HEIGHT,
    FPS,
    COLOR_PURPLE_BG,
    COLOR_WHITE,
    COLOR_YELLOW,
    COLOR_CYAN,
    MENU_OPTION,
    CONTROLS_INFO,
    STUDENT_INFO,
)


class Menu:
    def __init__(self, window):
        self.window = window
        bg_path = "./asset/MenuBg.png"
        if os.path.exists(bg_path):
            self.surf = pygame.image.load(bg_path).convert_alpha()
            self.surf = pygame.transform.scale(self.surf, (WIN_WIDTH, WIN_HEIGHT))
        else:
            self.surf = pygame.Surface((WIN_WIDTH, WIN_HEIGHT))
            self.surf.fill(COLOR_PURPLE_BG)
        self.rect = self.surf.get_rect(left=0, top=0)
        self.selected = 0

    def menu_text(self, text_size: int, text: str, text_color: tuple, text_center_pos: tuple):
        font = pygame.font.SysFont("arial", text_size, bold=(text_size >= 40))
        text_surf = font.render(text, True, text_color)
        text_rect = text_surf.get_rect(center=text_center_pos)
        self.window.blit(source=text_surf, dest=text_rect)

    def run(self):
        clock = pygame.time.Clock()
        music_path = "./asset/Menu.mp3"
        if os.path.exists(music_path):
            pygame.mixer_music.load(music_path)
            pygame.mixer_music.play(-1)

        while True:
            clock.tick(FPS)
            self.window.blit(source=self.surf, dest=self.rect)

            # Título e identificação da demo
            self.menu_text(48, "Resgate", COLOR_YELLOW, ((WIN_WIDTH / 2), 65))
            self.menu_text(48, "Espacial", COLOR_YELLOW, ((WIN_WIDTH / 2), 115))
            self.menu_text(18, STUDENT_INFO, COLOR_WHITE, ((WIN_WIDTH / 2), 155))

            # Opções interativas do menu
            for i in range(len(MENU_OPTION)):
                cor = COLOR_CYAN if i == self.selected else COLOR_WHITE
                prefixo = "> " if i == self.selected else ""
                self.menu_text(
                    24,
                    f"{prefixo}{MENU_OPTION[i]}",
                    cor,
                    ((WIN_WIDTH / 2), 220 + 35 * i),
                )

            # Comandos visíveis já na tela do menu
            self.menu_text(20, "COMANDOS DO JOGO", COLOR_YELLOW, ((WIN_WIDTH / 2), 340))
            for idx, linha in enumerate(CONTROLS_INFO):
                self.menu_text(
                    18,
                    linha,
                    COLOR_WHITE if idx < 2 else COLOR_CYAN,
                    ((WIN_WIDTH / 2), 375 + 28 * idx),
                )

            pygame.display.flip()

            # Verificação de eventos
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP:
                        self.selected = (self.selected - 1) % len(MENU_OPTION)
                    elif event.key == pygame.K_DOWN:
                        self.selected = (self.selected + 1) % len(MENU_OPTION)
                    elif event.key == pygame.K_RETURN:
                        if MENU_OPTION[self.selected] == "NEW GAME":
                            return "NEW GAME"
                        elif MENU_OPTION[self.selected] == "EXIT":
                            pygame.quit()
                            sys.exit() 