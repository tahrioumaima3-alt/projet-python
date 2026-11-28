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

    def __init__(self, col: int, row: int):
        """Crée une tuile de route à la position ``(col, row)``.

        Args:
            col: Indice de colonne (0 = gauche).
            row: Indice de ligne (0 = haut).
        """
        self.col = col
        self.row = row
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
        surface.fill((80, 80, 90))
        pygame.draw.rect(surface, (60, 60, 70), surface.get_rect(), 2)

        self.sprite = surface
        return self.sprite