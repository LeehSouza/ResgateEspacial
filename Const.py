import pygame

# Dimensões da janela
WIN_WIDTH = 800
WIN_HEIGHT = 600
FPS = 60

# Paleta de cores (tema galáxia roxa + destaques)
COLOR_PURPLE_BG = (18, 8, 36)
COLOR_PURPLE_LIGHT = (140, 90, 220)
COLOR_WHITE = (255, 255, 255)
COLOR_YELLOW = (255, 223, 0)
COLOR_CYAN = (0, 255, 200)
COLOR_RED = (255, 80, 80)
COLOR_METEOR = (190, 60, 60)

# Opções do menu
MENU_OPTION = (
    "NEW GAME",
    "EXIT"
)

# Comandos exibidos diretamente na tela do menu
CONTROLS_INFO = (
    "CONTROLES: Setas Cima/Baixo (Menu) | ENTER (Confirmar)",
    "NO JOGO: Setas Esquerda/Direita (Mover Astronauta)",
    "META: Desvie de 15 meteoros para ganhar estrelinhas!"
)

# Regras da demo
WIN_STARS = 15
INITIAL_LIVES = 3
STUDENT_INFO = "Leticia Nascimento | RA: 5540002"
