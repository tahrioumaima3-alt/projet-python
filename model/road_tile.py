"""Tuile de route : élément de base de la grille du circuit.
"""

import pygame
from constants import TILE_SIZE


class RoadTile:
    """Tuile carrée de route, avec rendu pygame mis en cache.

    Une tuile connaît sa position ``(col, row)`` dans la grille et sait se
    dessiner. Le sprite (surface pygame) est construit **paresseusement**
    (lazy) la première fois qu'on le demande, puis mis en cache tant que la
    taille demandée ne change pas.

    Attributes:
        col: Indice de colonne de la tuile dans la grille.
        row: Indice de ligne de la tuile dans la grille.
        sprite: Surface pygame en cache, ou ``None`` si pas encore construite.
    """

    
    def __init__(self, col: int, row: int, terrain_type: str = "asphalt"):
        self.col = col
        self.row = row
        self.terrain_type = terrain_type

        # Seuil de déclenchement du dérapage
        # Plus la valeur est faible, plus il est facile de déraper.
        drift_thresholds = {
            "asphalt": 0.8,
            "grass": 0.5,
            "dirt": 0.45,
            "ice": 0.2,
            "void": 0.8
        }
        self.drift_threshold = drift_thresholds.get(terrain_type, 0.8)

        # Conservation de la vitesse latérale pendant le dérapage
        # Plus la valeur est proche de 1, moins il y a de frottement.
        drift_friction = {
            "asphalt": 0.80,
            "grass": 0.90,
            "dirt": 0.92,
            "ice": 0.99,
            "void": 0.80
        }
        self.drift_friction = drift_friction.get(terrain_type, 0.80)

        # Traction : facilité d'accélération et de freinage
        tractions = {
            "asphalt": 1.0,
            "grass": 0.6,
            "dirt": 0.4,
            "ice": 0.2,
            "void": 0.0
        }
        self.traction = tractions.get(terrain_type, 1.0)

        self.sprite: pygame.Surface | None = None

    def get_sprite(self, tile_size: int = TILE_SIZE) -> pygame.Surface:
        """Retourne le sprite de la tuile, en le construisant si nécessaire.

        Le sprite est mis en cache : si on le redemande avec la même taille,
        la surface existante est réutilisée. Si ``tile_size`` change, le cache
        est invalidé et un nouveau sprite est construit.

        Args:
            tile_size: Côté du carré en pixels. Par défaut ``TILE_SIZE``.

        Returns:
            Une surface pygame de taille ``tile_size x tile_size``.
        """
        if self.sprite and self.sprite.get_width() == tile_size:
            return self.sprite

        surface = pygame.Surface((tile_size, tile_size))
        colors = {
            "asphalt": (80, 80, 90),
            "grass": (50, 150, 50),
            "dirt": (139, 90, 43),
            "ice": (120, 200, 230),
            "void": (20, 20, 20)
        }

        color = colors.get(self.terrain_type, (80, 80, 90))
        surface.fill(color)

        pygame.draw.rect(surface, (60, 60, 70), surface.get_rect(), 2)
        self.sprite = surface
        return self.sprite