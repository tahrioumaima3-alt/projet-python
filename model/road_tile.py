"""Tuile de route : élément de base de la grille du circuit.
"""

import pygame
from constants import TILE_SIZE


class RoadTile:
    """Tuile carrée de route, avec rendu pygame mis en cache.

    Chaque tuile possède une position dans la grille et un type de terrain.
    Ses propriétés (traction, seuil de dérapage et frottement) dépendent
    du terrain. Son sprite est construit à la première demande puis conservé
    en mémoire pour éviter de le recréer inutilement

    Attributes:
        col: Indice de colonne de la tuile dans la grille.
        row: Indice de ligne de la tuile dans la grille.
        drift_threshold: Seuil de vitesse à partir duquel le dérapage apparaît.
        drift_friction: Facteur qui contrôle la conservation de la vitesse latérale.
        traction: Adhérence du terrain.
        sprite: Surface pygame en cache, ou ``None`` si pas encore construite.
    """

    
    def __init__(self, col: int, row: int, terrain_type: str = "asphalt"):
        """Initialise une tuile avec sa position et son type de terrain
        Définit les propriétés de conduite en fonction du terrain choisi"""
        self.col = col
        self.row = row
        self.terrain_type = terrain_type

        # Seuil de déclenchement du dérapage,plus la valeur est faible, plus il est facile de déraper.
        drift_thresholds = {
            "asphalt": 0.8,
            "grass": 0.5,
            "dirt": 0.45,
            "ice": 0.2,
            "void": 0.8
        }
        self.drift_threshold = drift_thresholds.get(terrain_type, 0.8)

        # Plus la valeur est proche de 1, moins il y a de frottement.
        drift_friction = {
            "asphalt": 0.80,
            "grass": 0.90,
            "dirt": 0.92,
            "ice": 0.99,
            "void": 0.80
        }
        self.drift_friction = drift_friction.get(terrain_type, 0.80)

        # L'adhérence varie selon le type de terrain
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

        Si une image de la même taille existe déjà, elle est réutilisée.
        Si la taille change, une nouvelle image est créée et mise en cache.

        Args:
            tile_size: Taille du côté de la tuile en pixels.

        Returns:
            La surface pygame représentant la tuile.
        """
        if self.sprite and self.sprite.get_width() == tile_size:
            return self.sprite

        surface = pygame.Surface((tile_size, tile_size))
        #couleurs assosiée à chaque type de terrain
        colors = {
            "asphalt": (80, 80, 90),
            "grass": (50, 150, 50),
            "dirt": (139, 90, 43),
            "ice": (120, 200, 230),
            "void": (20, 20, 20)
        }

        color = colors.get(self.terrain_type, (80, 80, 90))
        surface.fill(color)
        # Ajout d'une bordure pour distinguer les différentes tuiles
        pygame.draw.rect(surface, (60, 60, 70), surface.get_rect(), 2)
        self.sprite = surface
        return self.sprite