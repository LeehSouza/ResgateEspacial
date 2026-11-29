import random
import pygame
from Const import (
    COR_BORDA_JALECO,
    COR_DESTAQUE,
    COR_FUNDO,
    COR_MEDICA,
    COR_NUVEM,
    COR_PAREDE,
    COR_PISO,
    COR_TEXTO,
    FPS,
    ITENS_DISPONIVEIS,
    NOMES_ITENS,
    VELOCIDADE_MEDICA,
    WIN_HEIGHT,
    WIN_WIDTH,
)


class Game:
    def __init__(self, window: pygame.Surface):
        self.window = window
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("arial", 18, bold=True)
        self.small_font = pygame.font.SysFont("arial", 14, bold=True)

        # Fundo da sala de espera com os pacientes
        self.fundo_sala: pygame.Surface | None = None
        try:
            img_fundo = pygame.image.load("asset/SalaDeEspera.png").convert()
            self.fundo_sala = pygame.transform.scale(img_fundo, (WIN_WIDTH, WIN_HEIGHT))
        except (pygame.error, FileNotFoundError):
            self.fundo_sala = None

        # Avatar da enfermeira
        self.medica_rect = pygame.Rect(140, 290, 450, 240)
        try:
            img = pygame.image.load("asset/Enfermeira.png").convert_alpha()
            self.medica_img: pygame.Surface | None = pygame.transform.scale(img, self.medica_rect.size)
        except (pygame.error, FileNotFoundError):
            self.medica_img = None

        # Ícones das estações e nuvens
        arquivos_itens = {
            "agua": "asset/Água.png",
            "remedio": "asset/Cápsula.png",
            "termometro": "asset/Termometro.png",
        }
        self.icones_itens: dict[str, pygame.Surface] = {}
        for chave, caminho in arquivos_itens.items():
            try:
                img = pygame.image.load(caminho).convert_alpha()
                self.icones_itens[chave] = pygame.transform.scale(img, (38, 38))
            except (pygame.error, FileNotFoundError):
                pass

        self.item_em_maos: str | None = None
        self.pontuacao = 0
        self.mensagem = "Vá até a estação e aperte E (ou Espaço) para pegar o item!"

        # 3 Estações de itens na parte inferior
        self.estacoes = [
            {"item": "agua", "rect": pygame.Rect(110, 485, 115, 58)},
            {"item": "remedio", "rect": pygame.Rect(422, 485, 115, 58)},
            {"item": "termometro", "rect": pygame.Rect(735, 485, 115, 58)},
        ]

        # - "cabeca": ponto acima da cabeça onde nasce o balãozinho
        # - "entrega_rect": zona no piso/corredor acessível onde a enfermeira entrega o item
        escala_x = WIN_WIDTH / 960
        escala_y = WIN_HEIGHT / 540
        self.pacientes = [
            {
                "nome": "Paciente 1",
                "cabeca": (int(415 * escala_x), int(255 * escala_y)),
                "entrega_rect": pygame.Rect(int(365 * escala_x), int(385 * escala_y), int(95 * escala_x), int(55 * escala_y)),
                "necessidade": None,
            },
            {
                "nome": "Paciente 2",
                "cabeca": (int(565 * escala_x), int(255 * escala_y)),
                "entrega_rect": pygame.Rect(int(515 * escala_x), int(385 * escala_y), int(95 * escala_x), int(55 * escala_y)),
                "necessidade": None,
            },
            {
                "nome": "Paciente 3",
                "cabeca": (int(745 * escala_x), int(285 * escala_y)),
                "entrega_rect": pygame.Rect(int(690 * escala_x), int(405 * escala_y), int(95 * escala_x), int(55 * escala_y)),
                "necessidade": None,
            },
        ]

        # Obstáculos das cadeiras e balcão para a enfermeira contornar
        self.obstaculos = [
            pygame.Rect(int(365 * escala_x), int(275 * escala_y), int(265 * escala_x), int(115 * escala_y)),
            pygame.Rect(int(655 * escala_x), int(295 * escala_y), int(155 * escala_x), int(115 * escala_y)),
            pygame.Rect(int(835 * escala_x), int(245 * escala_y), int(125 * escala_x), int(185 * escala_y)),
        ]

        self.paciente_ativo_idx: int | None = None
        self.tempo_proximo_paciente = 0
        self._sortear_paciente_doente()

    def _hitbox_medica(self) -> pygame.Rect:
        # Caixa de colisão ajustada aos pés/corpo da enfermeira para não bater adiantado
        hitbox = pygame.Rect(0, 0, 42, 48)
        hitbox.midbottom = (self.medica_rect.centerx, self.medica_rect.bottom - 18)
        return hitbox

    def _sortear_paciente_doente(self):
        for p in self.pacientes:
            p["necessidade"] = None

        escolhido = random.randrange(len(self.pacientes))
        self.paciente_ativo_idx = escolhido
        self.pacientes[escolhido]["necessidade"] = random.choice(ITENS_DISPONIVEIS)
        necessidade = self.pacientes[escolhido]["necessidade"]
        self.mensagem = f"{self.pacientes[escolhido]['nome']} precisa de: {NOMES_ITENS[necessidade]}"

    def _mover_medica(self, teclas):
        dx = 0
        dy = 0
        if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
            dx -= VELOCIDADE_MEDICA
        if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
            dx += VELOCIDADE_MEDICA
        if teclas[pygame.K_UP] or teclas[pygame.K_w]:
            dy -= VELOCIDADE_MEDICA
        if teclas[pygame.K_DOWN] or teclas[pygame.K_s]:
            dy += VELOCIDADE_MEDICA

        area_caminhavel = pygame.Rect(30, 230, WIN_WIDTH - 60, WIN_HEIGHT - 245)
        hitbox = self._hitbox_medica()

        # Movimento no eixo X com deslize pelos obstáculos
        hitbox.x += int(dx)
        hitbox.clamp_ip(area_caminhavel)
        for obs in self.obstaculos:
            if hitbox.colliderect(obs):
                if dx > 0:
                    hitbox.right = obs.left
                elif dx < 0:
                    hitbox.left = obs.right

        # Movimento no eixo Y com deslize pelos obstáculos
        hitbox.y += int(dy)
        hitbox.clamp_ip(area_caminhavel)
        for obs in self.obstaculos:
            if hitbox.colliderect(obs):
                if dy > 0:
                    hitbox.bottom = obs.top
                elif dy < 0:
                    hitbox.top = obs.bottom

        self.medica_rect.centerx = hitbox.centerx
        self.medica_rect.bottom = hitbox.bottom + 18

    def _verificar_interacoes(self, teclas):
        hitbox = self._hitbox_medica()
        pegou_tecla = teclas[pygame.K_e] or teclas[pygame.K_SPACE]

        # Pegar item na estação apenas ao apertar E ou Espaço (ou se estiver com a mão vazia)
        for estacao in self.estacoes:
            if hitbox.colliderect(estacao["rect"]):
                if pegou_tecla or self.item_em_maos is None:
                    self.item_em_maos = estacao["item"]
                    self.mensagem = f"Item pego: {NOMES_ITENS[self.item_em_maos]}"

        # Entregar item na zona da frente do paciente sorteado
        if self.paciente_ativo_idx is not None and self.item_em_maos is not None:
            paciente = self.pacientes[self.paciente_ativo_idx]
            necessidade = paciente["necessidade"]

            if necessidade and hitbox.colliderect(paciente["entrega_rect"]):
                if self.item_em_maos == necessidade:
                    self.pontuacao += 1
                    self.item_em_maos = None
                    paciente["necessidade"] = None
                    self.paciente_ativo_idx = None
                    self.tempo_proximo_paciente = pygame.time.get_ticks() + 1200
                    self.mensagem = "Atendimento concluído! Novo paciente em breve..."
                else:
                    self.mensagem = (
                        f"Esse paciente precisa de {NOMES_ITENS[necessidade]}, "
                        f"não de {NOMES_ITENS[self.item_em_maos]}!"
                    )

    def _desenhar_cenario(self):
        if self.fundo_sala is not None:
            self.window.blit(self.fundo_sala, (0, 0))
        else:
            self.window.fill(COR_FUNDO)
            pygame.draw.rect(self.window, COR_PISO, (20, 80, WIN_WIDTH - 40, WIN_HEIGHT - 100), border_radius=12)
            pygame.draw.rect(
                self.window, COR_PAREDE, (20, 80, WIN_WIDTH - 40, WIN_HEIGHT - 100), width=3, border_radius=12
            )

        # Barra superior limpa para placar e instruções
        barra = pygame.Surface((WIN_WIDTH, 70), pygame.SRCALPHA)
        barra.fill((245, 248, 252, 225))
        self.window.blit(barra, (0, 0))
        pygame.draw.line(self.window, COR_BORDA_JALECO, (0, 70), (WIN_WIDTH, 70), 2)

        item_texto = NOMES_ITENS[self.item_em_maos] if self.item_em_maos else "Nenhum"
        topo = self.font.render(f"Atendimentos: {self.pontuacao}   |   Com a médica: {item_texto}", True, COR_TEXTO)
        self.window.blit(topo, (28, 14))

        msg = self.small_font.render(self.mensagem, True, COR_DESTAQUE)
        self.window.blit(msg, (28, 42))

    def _desenhar_estacoes(self):
        for estacao in self.estacoes:
            rect = estacao["rect"]
            item = estacao["item"]
            pygame.draw.rect(self.window, (220, 238, 250), rect, border_radius=10)
            pygame.draw.rect(self.window, COR_BORDA_JALECO, rect, width=2, border_radius=10)

            icone = self.icones_itens.get(item)
            rotulo = self.small_font.render(NOMES_ITENS[item], True, COR_TEXTO)
            if icone is not None:
                self.window.blit(icone, icone.get_rect(center=(rect.centerx, rect.centery - 9)))
                self.window.blit(rotulo, rotulo.get_rect(center=(rect.centerx, rect.centery + 18)))
            else:
                self.window.blit(rotulo, rotulo.get_rect(center=rect.center))

    def _desenhar_pacientes_e_nuvem(self):
        for idx, paciente in enumerate(self.pacientes):
            esta_doente = idx == self.paciente_ativo_idx and paciente["necessidade"] is not None
            if not esta_doente:
                continue

            necessidade = paciente["necessidade"]
            cabeca_x, cabeca_y = paciente["cabeca"]
            entrega_rect = paciente["entrega_rect"]

            # Indicador discreto no piso onde a enfermeira deve entregar o item
            sinal_piso = pygame.Surface(entrega_rect.size, pygame.SRCALPHA)
            pygame.draw.ellipse(sinal_piso, (255, 215, 90, 95), sinal_piso.get_rect())
            pygame.draw.ellipse(sinal_piso, (210, 140, 20, 190), sinal_piso.get_rect(), width=2)
            self.window.blit(sinal_piso, entrega_rect.topleft)

            # Balãozinho de pensamento acima da cabeça do paciente sorteado
            nuvem_rect = pygame.Rect(0, 0, 152, 48)
            nuvem_rect.midbottom = (cabeca_x, cabeca_y - 12)
            nuvem_rect.clamp_ip(pygame.Rect(12, 78, WIN_WIDTH - 24, WIN_HEIGHT - 90))

            pygame.draw.ellipse(self.window, COR_NUVEM, nuvem_rect)
            pygame.draw.ellipse(self.window, COR_TEXTO, nuvem_rect, width=2)
            pygame.draw.circle(self.window, COR_NUVEM, (cabeca_x - 6, nuvem_rect.bottom + 5), 5)
            pygame.draw.circle(self.window, COR_TEXTO, (cabeca_x - 6, nuvem_rect.bottom + 5), 5, width=1)
            pygame.draw.circle(self.window, COR_NUVEM, (cabeca_x - 11, nuvem_rect.bottom + 11), 3)

            icone = self.icones_itens.get(necessidade)
            texto_nuvem = self.small_font.render(NOMES_ITENS[necessidade], True, COR_TEXTO)
            if icone is not None:
                icone_nuvem = pygame.transform.scale(icone, (26, 26))
                self.window.blit(icone_nuvem, icone_nuvem.get_rect(midleft=(nuvem_rect.left + 12, nuvem_rect.centery)))
                self.window.blit(texto_nuvem, texto_nuvem.get_rect(midleft=(nuvem_rect.left + 44, nuvem_rect.centery)))
            else:
                self.window.blit(texto_nuvem, texto_nuvem.get_rect(center=nuvem_rect.center))

    def _desenhar_medica(self):
        if self.medica_img is not None:
            self.window.blit(self.medica_img, self.medica_rect.topleft)
        else:
            pygame.draw.rect(self.window, COR_MEDICA, self.medica_rect, border_radius=8)
            pygame.draw.rect(self.window, COR_BORDA_JALECO, self.medica_rect, width=3, border_radius=8)
            etiqueta = self.small_font.render("Médica", True, COR_BORDA_JALECO)
            self.window.blit(etiqueta, etiqueta.get_rect(center=self.medica_rect.center))

    def run_level_1(self):
        rodando = True
        while rodando:
            self.clock.tick(FPS)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    raise SystemExit
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    rodando = False

            teclas = pygame.key.get_pressed()
            self._mover_medica(teclas)
            self._verificar_interacoes(teclas)

            if self.paciente_ativo_idx is None and pygame.time.get_ticks() >= self.tempo_proximo_paciente:
                self._sortear_paciente_doente()

            self._desenhar_cenario()
            self._desenhar_estacoes()
            self._desenhar_pacientes_e_nuvem()
            self._desenhar_medica()

            pygame.display.flip()