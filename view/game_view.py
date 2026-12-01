from pyexpat import model

import pygame
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, TILE_SIZE,
    COLOR_BG, COLOR_TEXT, COLOR_ACCENT, COLOR_PANEL, COLOR_PANEL_BORDER,
    GameState
)
from model.game_model import GameModel


class GameView:
    """Gère l'affichage graphique du jeu avec pygame."""
    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.font = pygame.font.SysFont("Arial", 24)
        self.small_font = pygame.font.SysFont("Arial", 18)

    def draw(self, model: GameModel) -> None:
        """Dessine l'écran correspondant à l'état courant du modèle."""
        self.screen.fill(COLOR_BG)
        if model.state == GameState.MENU:
            self._draw_menu()
        elif model.state == GameState.SELECT_CIRCUIT:
            self._draw_select_circuit(model)
        elif model.state == GameState.RACING:
            self._draw_racing(model)
        elif model.state == GameState.FINISHED:
            self._draw_finished(model)
        pygame.display.flip()

    def _draw_menu(self) -> None:
        """Dessine le menu principal."""
        cx = WINDOW_WIDTH // 2
        title_surf = self.font.render("Jeu de course 2D", True, COLOR_ACCENT)
        self.screen.blit(title_surf, title_surf.get_rect(center=(cx, 160)))
        options = ["CHOISIR UN CIRCUIT (Entrée)", "QUITTER (Échap)"]
        for i in range(len(options)):
            y = 320 + i * 80
            rect = pygame.Rect(cx - 180, y - 25, 360, 50)
            pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=8)
            pygame.draw.rect(self.screen, COLOR_PANEL_BORDER, rect, 2, border_radius=8)
            color = COLOR_ACCENT if i == 0 else COLOR_TEXT
            text_surf = self.font.render(options[i], True, color)
            self.screen.blit(text_surf, text_surf.get_rect(center=rect.center))

    def _draw_select_circuit(self, model: GameModel) -> None:
        """Dessine la liste des circuits disponibles."""
        cx = WINDOW_WIDTH // 2
        title_surf = self.font.render("SÉLECTION DU CIRCUIT", True, COLOR_ACCENT)
        self.screen.blit(title_surf, title_surf.get_rect(center=(cx, 130)))
        for i, circuit_name in enumerate(model.available_circuits):
            y = 260 + i * 75
            is_selected = (i == model.selected_circuit_index)
            rect = pygame.Rect(cx - 160, y - 25, 320, 50)
            pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=8)
            border_color = COLOR_ACCENT if is_selected else COLOR_PANEL_BORDER
            pygame.draw.rect(self.screen, border_color, rect, 3 if is_selected else 2, border_radius=8)
            text_color = COLOR_ACCENT if is_selected else COLOR_TEXT
            text_surf = self.font.render(circuit_name, True, text_color)
            self.screen.blit(text_surf, text_surf.get_rect(center=rect.center))
        help_surf = self.small_font.render("Haut/Bas : choisir | Entrée : lancer | Échap : retour", True, COLOR_TEXT)
        self.screen.blit(help_surf, help_surf.get_rect(center=(cx, 600)))

    def _draw_racing(self, model: GameModel) -> None:
        """Dessine le circuit, les voitures et les informations de course."""
        if model.circuit is None:
            return
        for row_idx, row in enumerate(model.circuit.grid):
            for col_idx, tile in enumerate(row):
                sprite = tile.get_sprite(TILE_SIZE)
                self.screen.blit(sprite, (col_idx * TILE_SIZE, row_idx * TILE_SIZE))
        #
       ###### # Affichage des checkpoints
        for i, (col, row) in enumerate(model.circuit.checkpoints):
            center_x = col * TILE_SIZE + TILE_SIZE // 2
            center_y = row * TILE_SIZE + TILE_SIZE // 2

            pygame.draw.circle(
                self.screen,
                (255, 215, 0),
                (center_x, center_y),18)
            text = self.small_font.render(f"C{i + 1}", True, (0, 0, 0))
            text_rect = text.get_rect(center=(center_x, center_y))
            self.screen.blit(text, text_rect)
        #
        if hasattr(model, "cars") and len(model.cars) > 0:
            for car in model.cars:
                surf, rect = car.get_rotated_sprite()
                self.screen.blit(surf, rect)
        elif model.car is not None:
            surf, rect = model.car.get_rotated_sprite()
            self.screen.blit(surf, rect)
        self._draw_hud(model)

    def _draw_hud(self, model: GameModel) -> None:
        """Affiche les informations de course en haut de l'écran."""
        circuit_name = model.get_selected_circuit_name()
        info_surf = self.small_font.render(f"Circuit : {circuit_name} | Échap : Menu", True, COLOR_TEXT)
        self.screen.blit(info_surf, (15, 10))
        
    def _draw_finished(self, model: GameModel) -> None:
        """Affiche l'écran de fin de course et le vainqueur."""
        cx = WINDOW_WIDTH // 2
        title_surf = self.font.render("COURSE TERMINÉE !", True, COLOR_ACCENT)
        self.screen.blit(title_surf, title_surf.get_rect(center=(cx, 180)))
        winner = getattr(model, "winner", "Joueur 1")
        winner_surf = self.font.render(f"Gagnant : {winner}", True, COLOR_TEXT)
        self.screen.blit(winner_surf, winner_surf.get_rect(center=(cx, 280)))
        help_surf = self.small_font.render("Appuyez sur Entrée pour revenir au menu", True, COLOR_TEXT)
        self.screen.blit(help_surf, help_surf.get_rect(center=(cx, 420)))

