import pygame
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, TILE_SIZE,
    COLOR_BG, COLOR_TEXT, COLOR_ACCENT, COLOR_PANEL, COLOR_PANEL_BORDER,
    COLOR_CHECKPOINT, COLOR_CHECKPOINT_TEXT, GameState
)
from model.game_model import GameModel

MARIO_RED = (230, 35, 35)
LUIGI_GREEN = (40, 185, 65)
GOLD = (255, 210, 45)
STAR_COLORS = [(255, 70, 70), (255, 215, 0), (60, 220, 90), (60, 170, 255), (210, 90, 255)]


class GameView:
    """Gère l'affichage graphique du jeu
    Cette classe affiche les différents écrans du jeu : menu principal,
    sélection du circuit, course, pause et écran de fin. Elle représente
    également les voitures, les terrains, les objets et les informations
    utiles pendant la course.
    """

    def __init__(self, screen: pygame.Surface):
        """Initialise la vue et prépare les polices utilisées.

        Args:
            screen: Surface pygame sur laquelle le jeu sera affiché.
        """
        self.screen = screen
        self.title_font = pygame.font.SysFont("Arial", 48, bold=True)
        self.font = pygame.font.SysFont("Arial", 24, bold=True)
        self.small_font = pygame.font.SysFont("Arial", 16, bold=True)
        self.big_font = pygame.font.SysFont("Arial", 72, bold=True)

    def draw(self, model: GameModel) -> None:
        """Affiche l'écran correspondant à l'état actuel du jeu.
        Args:
            model: Modèle contenant les données et l'état du jeu.
        """
        self.screen.fill(COLOR_BG)
        if model.state == GameState.MENU:
            self._draw_menu(model)
        elif model.state == GameState.SELECT_CIRCUIT:
            self._draw_select_circuit(model)
        elif model.state == GameState.RACING:
            self._draw_racing(model)
        elif model.state == GameState.PAUSED:
            self._draw_racing(model)
            self._draw_pause_overlay()
        elif model.state == GameState.FINISHED:
            self._draw_finished(model)
        pygame.display.flip()

    def _draw_checker_banner(self, y: int, height: int = 24) -> None:
        """Dessine une bande décorative à damier.
        Args:
            y: Position verticale de la bande.
            height: Hauteur de la bande en pixels.
        """
        cell = height // 2
        cols = WINDOW_WIDTH // cell + 1
        for r in range(2):
            for c in range(cols):
                color = (245, 245, 245) if (r + c) % 2 == 0 else (25, 25, 30)
                pygame.draw.rect(self.screen, color, pygame.Rect(c * cell, y + r * cell, cell, cell))

    def _format_circuit_name(self, raw_name: str) -> str:
        """Transforme l'identifiant d'un circuit en nom affichable.
        Args:
            raw_name: Identifiant du circuit, par exemple track1.
        Returns:
            Nom du circuit destiné à être affiché à l'écran.
        """
        clean = raw_name.replace("track", "Circuit ").replace("Track", "Circuit ")
        if "1" in clean:
            return f"{clean} - Circuit Mario"
        if "2" in clean:
            return f"{clean} - Château de Bowser"
        return clean

    def _draw_menu(self, model: GameModel) -> None:
        """Dessine le menu principal avec les options de jeu.
        Affiche le titre, le mode de jeu, la cylindrée, l'accès à la
        sélection des circuits et les commandes principales.
        """
        self._draw_checker_banner(0, 28)
        self._draw_checker_banner(WINDOW_HEIGHT - 28, 28)
        cx = WINDOW_WIDTH // 2

        # Titre style Mario Kart avec ombre
        shadow = self.title_font.render("MARIO KART 2D", True, (15, 15, 25))
        self.screen.blit(shadow, shadow.get_rect(center=(cx + 4, 108)))
        title = self.title_font.render("MARIO KART 2D", True, MARIO_RED)
        self.screen.blit(title, title.get_rect(center=(cx, 104)))

        sub = self.small_font.render("COUPE CHAMPIGNON  |  MARIO (J1) vs LUIGI (J2)", True, GOLD)
        self.screen.blit(sub, sub.get_rect(center=(cx, 152)))

        # Sélecteur Mode de jeu
        data = model.__dict__
        modes = data.get("game_modes", [("Grand Prix (3 tours)", 3)])
        m_idx = data.get("selected_mode_index", 0)
        mode_label = modes[m_idx][0]

        cc_modes = data.get("cc_modes", [("100cc", 1.15)])
        cc_idx = data.get("selected_cc_index", 0)
        cc_label = cc_modes[cc_idx][0]

        cards = [
            (f"MODE :  <  {mode_label}  >", "Flèches Gauche / Droite pour changer", 240, GOLD),
            (f"CYLINDRÉE :  ^  {cc_label}  v", "Flèches Haut / Bas pour changer", 335, LUIGI_GREEN),
            ("CHOISIR UN CIRCUIT (Entrée)", "Lancer la sélection de la Coupe", 445, MARIO_RED),
            ("QUITTER (Échap)", "", 530, COLOR_PANEL_BORDER),
        ]

        for label, hint, y, border in cards:
            rect = pygame.Rect(cx - 260, y - 28, 520, 56)
            pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=12)
            pygame.draw.rect(self.screen, border, rect, 3, border_radius=12)
            txt = self.font.render(label, True, COLOR_TEXT if border != GOLD else GOLD)
            self.screen.blit(txt, txt.get_rect(center=rect.center))
            if hint:
                h_surf = self.small_font.render(hint, True, (180, 190, 210))
                self.screen.blit(h_surf, h_surf.get_rect(center=(cx, y + 40)))

        controls = self.small_font.render("Objets en course : J1 (E / Espace)  |  J2 (Shift Droit / Entrée)  |  P : Pause", True, GOLD)
        self.screen.blit(controls, controls.get_rect(center=(cx, WINDOW_HEIGHT - 60)))

    def _draw_select_circuit(self, model: GameModel) -> None:
        """Affiche l'écran de sélection des circuits.
        Présente les circuits disponibles et met en évidence celui
        qui est actuellement sélectionné.
        """
        self._draw_checker_banner(0, 24)
        self._draw_checker_banner(WINDOW_HEIGHT - 24, 24)
        cx = WINDOW_WIDTH // 2

        title = self.font.render("COUPE CHAMPIGNON - SÉLECTION DU CIRCUIT", True, GOLD)
        self.screen.blit(title, title.get_rect(center=(cx, 90)))

        data = model.__dict__
        modes = data.get("game_modes", [("Grand Prix (3 tours)", 3)])
        mode_name = modes[data.get("selected_mode_index", 0)][0]
        cc_name = data.get("cc_modes", [("100cc", 1.15)])[data.get("selected_cc_index", 0)][0]
        badge = self.small_font.render(f"Configuration : {mode_name}  |  {cc_name}", True, LUIGI_GREEN)
        self.screen.blit(badge, badge.get_rect(center=(cx, 132)))

        for i, circuit_name in enumerate(model.available_circuits):
            y = 240 + i * 95
            is_selected = (i == model.selected_circuit_index)
            rect = pygame.Rect(cx - 250, y - 32, 500, 64)
            pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=12)
            border_color = GOLD if is_selected else COLOR_PANEL_BORDER
            pygame.draw.rect(self.screen, border_color, rect, 4 if is_selected else 2, border_radius=12)
            display_name = self._format_circuit_name(circuit_name)
            prefix = ">>  " if is_selected else ""
            text_color = GOLD if is_selected else COLOR_TEXT
            text_surf = self.font.render(f"{prefix}{display_name}", True, text_color)
            self.screen.blit(text_surf, text_surf.get_rect(center=rect.center))

        help_surf = self.small_font.render("Haut/Bas : choisir  |  Entrée : démarrer la course  |  Échap : retour menu", True, COLOR_TEXT)
        self.screen.blit(help_surf, help_surf.get_rect(center=(cx, WINDOW_HEIGHT - 65)))

    def _draw_racing(self, model: GameModel) -> None:
        """Dessine tous les éléments visibles pendant la course
        Affiche les terrains, les lignes de départ et d'arrivée,
        les checkpoints, les objets, les voitures et les informations
        de course.
        """
        if model.circuit is None:
            return
        data = model.__dict__

        #Tuiles du circuit
        for row_idx, row in enumerate(model.circuit.grid):
            for col_idx, tile in enumerate(row):
                self.screen.blit(tile.get_sprite(TILE_SIZE), (col_idx * TILE_SIZE, row_idx * TILE_SIZE))

        #lignes de départ en haut à gauche
        start_x = 4 * TILE_SIZE - 14
        for s_row in (1, 2):
            start_y = s_row * TILE_SIZE
            pygame.draw.rect(self.screen, (255, 255, 255), pygame.Rect(start_x, start_y, 8, TILE_SIZE))
            pygame.draw.rect(self.screen, LUIGI_GREEN, pygame.Rect(start_x + 8, start_y, 6, TILE_SIZE))

        #Affichage de la ligne d'arrivée en damier
        if model.circuit.finish_line is not None:
            f_col, f_row = model.circuit.finish_line
            cell = TILE_SIZE // 4
            for lane_row in (f_row, f_row + 1):
                for r in range(4):
                    for c in range(2):
                        color = (255, 255, 255) if (r + c) % 2 == 0 else (20, 20, 20)
                        rect = pygame.Rect(f_col * TILE_SIZE + c * cell, lane_row * TILE_SIZE + r * cell, cell, cell)
                        pygame.draw.rect(self.screen, color, rect)

        #Checkpoints
        for i, (col, row) in enumerate(model.circuit.checkpoints):
            cx = col * TILE_SIZE + TILE_SIZE // 2
            cy = row * TILE_SIZE + TILE_SIZE // 2
            pygame.draw.circle(self.screen, COLOR_CHECKPOINT, (cx, cy), 18)
            pygame.draw.circle(self.screen, (255, 255, 255), (cx, cy), 18, 2)
            text = self.small_font.render(f"C{i + 1}", True, COLOR_CHECKPOINT_TEXT)
            self.screen.blit(text, text.get_rect(center=(cx, cy)))

        #Pièces d'or Mario
        for coin in data.get("coins", []):
            if coin["active"]:
                cx, cy = int(coin["x"]), int(coin["y"])
                pygame.draw.circle(self.screen, GOLD, (cx, cy), 10)
                pygame.draw.circle(self.screen, (200, 140, 0), (cx, cy), 10, 2)
                pygame.draw.line(self.screen, (255, 250, 200), (cx, cy - 5), (cx, cy + 5), 2)

        #Boîtes à objets (?)
        for box in data.get("item_boxes", []):
            if box["active"]:
                bx, by = int(box["x"]), int(box["y"])
                rect = pygame.Rect(bx - 14, by - 14, 28, 28)
                pygame.draw.rect(self.screen, (255, 165, 0), rect, border_radius=5)
                pygame.draw.rect(self.screen, (255, 255, 255), rect, 2, border_radius=5)
                q = self.small_font.render("?", True, (255, 255, 255))
                self.screen.blit(q, q.get_rect(center=(bx, by)))

        #Peaux de bananes posées sur la piste
        for b in data.get("bananas", []):
            bx, by = int(b["x"]), int(b["y"])
            pts = [(bx, by - 10), (bx - 10, by + 8), (bx + 10, by + 8)]
            pygame.draw.polygon(self.screen, (255, 235, 30), pts)
            pygame.draw.polygon(self.screen, (140, 100, 0), pts, 2)

        #Voitures avec badges Mario (J1) / Luigi (J2) et effets (Étoile / Champignon)
        star_timers = data.get("star_timers", [0.0, 0.0])
        boost_timers = data.get("boost_timers", [0.0, 0.0])
        tick = pygame.time.get_ticks() // 90

        for i, car in enumerate(data.get("cars", [])):
            cx, cy = int(car.x), int(car.y)
            if i < len(star_timers) and star_timers[i] > 0:
                aura = STAR_COLORS[tick % len(STAR_COLORS)]
                pygame.draw.circle(self.screen, aura, (cx, cy), 26, 4)
            elif i < len(boost_timers) and boost_timers[i] > 0:
                pygame.draw.circle(self.screen, (255, 130, 0), (cx, cy), 24, 3)

            surf, rect = car.get_rotated_sprite()
            self.screen.blit(surf, rect)

            # Badge pilote (M rouge pour J1, L vert pour J2)
            badge_col = MARIO_RED if i == 0 else LUIGI_GREEN
            letter = "M" if i == 0 else "L"
            pygame.draw.circle(self.screen, badge_col, (cx, cy - 22), 9)
            pygame.draw.circle(self.screen, (255, 255, 255), (cx, cy - 22), 9, 1)
            l_surf = self.small_font.render(letter, True, (255, 255, 255))
            self.screen.blit(l_surf, l_surf.get_rect(center=(cx, cy - 22)))

        #Bandeau HUD + Notifications + Feux de départ
        self._draw_hud(model)
        self._draw_notification(model)

        if data.get("countdown", 0.0) > 0:
            self._draw_countdown(data["countdown"])
        elif data.get("go_timer", 0.0) > 0:
            self._draw_go_banner()

    def _draw_hud(self, model: GameModel) -> None:
        """Affiche les informations de course en haut de l'écran.
        Présente le circuit, la cylindrée, le temps, les tours,
        les checkpoints, les pièces et les objets de chaque joueur.
        """
        data = model.__dict__
        hud_bar = pygame.Rect(0, 0, WINDOW_WIDTH, 48)
        pygame.draw.rect(self.screen, COLOR_PANEL, hud_bar)
        pygame.draw.line(self.screen, GOLD, (0, 48), (WINDOW_WIDTH, 48), 2)

        circuit_name = model.get_selected_circuit_name().replace("track", "Circuit ").replace("Track", "Circuit ")
        cc_name = data.get("cc_modes", [("100cc", 1.15)])[data.get("selected_cc_index", 0)][0]
        race_time = data.get("race_time", 0.0)
        minutes = int(race_time // 60)
        seconds = race_time % 60
        left_text = f"{circuit_name} ({cc_name}) | {minutes:02d}:{seconds:04.1f} | P:Pause"
        self.screen.blit(self.small_font.render(left_text, True, GOLD), (10, 14))

        lap_counts = data.get("lap_counts", [])
        cp_progress = data.get("checkpoint_progress", [])
        total_laps = data.get("total_laps", 3)
        total_cp = len(model.circuit.checkpoints) if model.circuit else 0
        items = data.get("player_items", [None, None])
        coins = data.get("player_coins", [0, 0])

        for i in range(len(data.get("cars", []))):
            current_lap = min(lap_counts[i] + 1, total_laps) if i < len(lap_counts) else 1
            cp = cp_progress[i] if i < len(cp_progress) else 0
            item_str = items[i] if (i < len(items) and items[i]) else "-"
            coin_nb = coins[i] if i < len(coins) else 0
            p_tag = "Mario" if i == 0 else "Luigi"
            p_col = (255, 130, 130) if i == 0 else (130, 255, 150)
            info = f"{p_tag}: T{current_lap}/{total_laps} CP{cp}/{total_cp} | ${coin_nb} | [{item_str}]"
            self.screen.blit(self.small_font.render(info, True, p_col), (320 + i * 350, 14))

    def _draw_notification(self, model: GameModel) -> None:
        """Affiche une notification en bas de l'écran si elle existe"""
        msg = model.__dict__.get("notification", "")
        if not msg:
            return
        cx = WINDOW_WIDTH // 2
        surf = self.small_font.render(msg, True, GOLD)
        box = surf.get_rect(center=(cx, WINDOW_HEIGHT - 28)).inflate(28, 14)
        pygame.draw.rect(self.screen, COLOR_PANEL, box, border_radius=8)
        pygame.draw.rect(self.screen, GOLD, box, 2, border_radius=8)
        self.screen.blit(surf, surf.get_rect(center=box.center))

    def _draw_countdown(self, countdown: float) -> None:
        """Affiche le compte à rebours avant le départ de la course.
        Args:
            countdown: Temps restant avant le départ.
        """
        cx, cy = WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2
        num = min(3, int(countdown) + 1)
        panel = pygame.Rect(cx - 120, cy - 85, 240, 170)
        pygame.draw.rect(self.screen, COLOR_PANEL, panel, border_radius=16)
        pygame.draw.rect(self.screen, GOLD, panel, 4, border_radius=16)

        # 3 feux de départ style Lakitu
        lit = 4 - num
        for k in range(3):
            lx = cx - 60 + k * 60
            ly = cy - 40
            color = MARIO_RED if k < lit else (60, 60, 75)
            pygame.draw.circle(self.screen, color, (lx, ly), 18)
            pygame.draw.circle(self.screen, (255, 255, 255), (lx, ly), 18, 2)

        surf = self.big_font.render(str(num), True, GOLD)
        self.screen.blit(surf, surf.get_rect(center=(cx, cy + 32)))

    def _draw_go_banner(self) -> None:
        """Affiche le message GO lorsque la course commence."""
        cx, cy = WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2
        panel = pygame.Rect(cx - 110, cy - 55, 220, 110)
        pygame.draw.rect(self.screen, COLOR_PANEL, panel, border_radius=16)
        pygame.draw.rect(self.screen, LUIGI_GREEN, panel, 4, border_radius=16)
        surf = self.big_font.render("GO !", True, LUIGI_GREEN)
        self.screen.blit(surf, surf.get_rect(center=(cx, cy)))

    def _draw_pause_overlay(self) -> None:
        """Affiche le panneau de pause par-dessus la course."""
        cx, cy = WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2
        panel = pygame.Rect(cx - 250, cy - 105, 500, 210)
        pygame.draw.rect(self.screen, COLOR_PANEL, panel, border_radius=14)
        pygame.draw.rect(self.screen, GOLD, panel, 3, border_radius=14)

        title = self.font.render("PAUSE - MARIO KART 2D", True, GOLD)
        self.screen.blit(title, title.get_rect(center=(cx, cy - 58)))

        items_help = self.small_font.render("Objets : J1 (E / Espace)  |  J2 (Shift Droit / Entrée)", True, (180, 210, 255))
        self.screen.blit(items_help, items_help.get_rect(center=(cx, cy - 10)))

        help_text = self.small_font.render("P / Entrée : Reprendre  |  R : Recommencer  |  Échap : Menu", True, COLOR_TEXT)
        self.screen.blit(help_text, help_text.get_rect(center=(cx, cy + 45)))

    def _draw_finished(self, model: GameModel) -> None:
        """Affiche l'écran de fin de course et le classement des joueurs.
        Présente le vainqueur, le temps final et les résultats de chaque
        joueur en fonction de sa progression dans la course.
        """
        data = model.__dict__
        self._draw_checker_banner(0, 24)
        self._draw_checker_banner(WINDOW_HEIGHT - 24, 24)
        cx = WINDOW_WIDTH // 2
        race_time = data.get("race_time", 0.0)
        minutes = int(race_time // 60)
        seconds = race_time % 60
        time_str = f"{minutes:02d}:{seconds:04.1f}"
        # Panneau principal de fin de course.
        panel = pygame.Rect(cx - 340, 52, 680, 560)
        pygame.draw.rect(self.screen, COLOR_PANEL, panel, border_radius=16)
        pygame.draw.rect(self.screen, GOLD, panel, 4, border_radius=16)

        # Petit trophée doré Mario Kart
        pygame.draw.rect(self.screen, GOLD, pygame.Rect(cx - 20, 74, 40, 28), border_radius=6)
        pygame.draw.rect(self.screen, GOLD, pygame.Rect(cx - 6, 102, 12, 14))
        pygame.draw.rect(self.screen, GOLD, pygame.Rect(cx - 18, 114, 36, 8), border_radius=3)

        bravo = self.font.render("BRAVO ! FÉLICITATIONS !", True, GOLD)
        self.screen.blit(bravo, bravo.get_rect(center=(cx, 148)))

        subtitle = self.small_font.render("COURSE TERMINÉE  -  PODIUM COUPE CHAMPIGNON", True, COLOR_TEXT)
        self.screen.blit(subtitle, subtitle.get_rect(center=(cx, 180)))

        # Mise en évidence du vainqueur
        winner = data.get("winner", "Mario (J1)")
        win_box = pygame.Rect(cx - 270, 206, 540, 82)
        pygame.draw.rect(self.screen, (40, 55, 85), win_box, border_radius=10)
        pygame.draw.rect(self.screen, GOLD, win_box, 2, border_radius=10)

        win_surf = self.font.render(f"Vainqueur : {winner}", True, GOLD)
        self.screen.blit(win_surf, win_surf.get_rect(center=(cx, 232)))
        win_time = self.small_font.render(f"Temps final : {time_str}", True, COLOR_TEXT)
        self.screen.blit(win_time, win_time.get_rect(center=(cx, 266)))

        rank_title = self.small_font.render("CLASSEMENT DES PILOTES", True, GOLD)
        self.screen.blit(rank_title, rank_title.get_rect(center=(cx, 322)))

        lap_counts = data.get("lap_counts", [0, 0])
        cp_progress = data.get("checkpoint_progress", [0, 0])
        coins = data.get("player_coins", [0, 0])
        total_laps = data.get("total_laps", 3)
        total_cp = len(model.circuit.checkpoints) if model.circuit else 3
        nb_cars = len(data.get("cars", []))
        names = data.get("player_names", ["Mario (J1)", "Luigi (J2)"])
        
        # Classement selon les tours, les checkpoints et les pièces
        players = list(range(nb_cars))
        players.sort(
            key=lambda idx: (
                lap_counts[idx] if idx < len(lap_counts) else 0,
                cp_progress[idx] if idx < len(cp_progress) else 0,
                coins[idx] if idx < len(coins) else 0
            ),
            reverse=True
        )

        for pos, idx in enumerate(players):
            y = 374 + pos * 62
            row_rect = pygame.Rect(cx - 280, y - 22, 560, 46)
            pygame.draw.rect(self.screen, COLOR_BG, row_rect, border_radius=8)
            border_col = GOLD if pos == 0 else (180, 185, 200)
            pygame.draw.rect(self.screen, border_col, row_rect, 2, border_radius=8)

            laps = lap_counts[idx] if idx < len(lap_counts) else 0
            cp = cp_progress[idx] if idx < len(cp_progress) else 0
            c_nb = coins[idx] if idx < len(coins) else 0
            p_name = names[idx] if idx < len(names) else f"Joueur {idx + 1}"
            medal = "1er" if pos == 0 else f"{pos + 1}e"
            if laps >= total_laps:
                status = f"Terminé en {time_str}  |  {c_nb} pièces"
            else:
                status = f"Tour {min(laps + 1, total_laps)}/{total_laps} (CP {cp}/{total_cp})  |  {c_nb} pièces"

            line = f"{medal}  |  {p_name}  -  {status}"
            color = GOLD if pos == 0 else COLOR_TEXT
            line_surf = self.small_font.render(line, True, color)
            self.screen.blit(line_surf, line_surf.get_rect(center=row_rect.center))

        help_surf = self.small_font.render("R : Rejouer immédiatement  |  Entrée / Échap : Menu principal", True, LUIGI_GREEN)
        self.screen.blit(help_surf, help_surf.get_rect(center=(cx, 565)))
