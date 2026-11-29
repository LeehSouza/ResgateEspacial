# main.py
import pygame
from Const import WIN_HEIGHT, WIN_WIDTH
from Game import Game
from Menu import Menu


def main():
    pygame.init()
    window = pygame.display.set_mode((WIN_WIDTH, WIN_HEIGHT))
    pygame.display.set_caption("Sala de Espera Biomédica")

    menu = Menu(window)
    game = Game(window)

    while True:
        choice = menu.run()
        if choice == "NEW GAME":
            game.run_level_1()


if __name__ == "__main__":
    main()