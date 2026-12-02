import pygame
import math
from constants import (
    CAR_ACCELERATION, CAR_WIDTH, CAR_HEIGHT, TILE_SIZE,
    WINDOW_WIDTH, WINDOW_HEIGHT
)
GRIP_SCALE = 0.87
AIR_FRICTION = 0.995

class Car:
    """Représente la voiture du joueur"""
    def __init__(self, start_col: int, start_row: int,
             color: tuple = (230, 35, 35)):        
        """Initialise la position, la vitesse et l'image de la voiture"""
        self.x = start_col * TILE_SIZE + TILE_SIZE // 2
        self.y = start_row * TILE_SIZE + TILE_SIZE // 2
        self.speed: float = 0.0
        self.traction: float = 1.0
        self.current_grip: float = 1.0
        self.boost_frames = 0
        self.angle: float = 0.0
        self.color = color
        self.sprite = self.build_sprite()
        self.drift_threshold = 0.8
        self.drift_friction = 0.80
        #
        self.velocity_x = 0.0 #vitesse horiz
        self.velocity_y = 0.0 #vitesse vertic
        #
    def accelerate(self) -> None:
        """Augmente la vitesse selon la traction du terrain."""
        self.speed += CAR_ACCELERATION * self.traction

    def brake(self) -> None:
        """Diminue la vitesse selon la traction du terrain."""
        self.speed = max(0,
            self.speed - CAR_ACCELERATION * self.traction
        )

    def reverse(self) -> None:
        """Fait reculer la voiture selon la traction du terrain."""
        self.speed -= CAR_ACCELERATION * self.traction
    def use_item(self) -> None:
        """Active un boost de vitesse pendant 2 secondes."""
        self.boost_frames = 300
    def update_terrain(self, circuit) -> None:
        """Actualise les caractéristiques du terrain sous la voiture."""
        tile = circuit.get_tile_at_pixel(self.x, self.y)

        if tile is not None:
            self.traction = tile.traction
            self.drift_threshold = tile.drift_threshold
            self.drift_friction = tile.drift_friction
        else:
            self.traction = 1.0
            self.drift_threshold = 0.8
            self.drift_friction = 0.80
    def update_position(self, grip: float = 1.0) -> None:
        """Met à jour la position de la voiture avec le drift"""
        # Direction vers laquelle la voiture regarde
        angle_rad = math.radians(self.angle)
        forward_x = math.sin(angle_rad)
        forward_y = -math.cos(angle_rad)
        # Direction perpendiculaire (glissement latéral)
        side_x = math.cos(angle_rad)
        side_y = math.sin(angle_rad)
        # Séparation de la vitesse en deux composantes
        forward_speed = (
            self.velocity_x * forward_x
            + self.velocity_y * forward_y)
        lateral_speed = (
            self.velocity_x * side_x
            + self.velocity_y * side_y)
        #Le boost augmente la vitesse de 50 % pendant 2 secondes, uniquement lorsque la voiture avance
        target_speed = self.speed

        if self.boost_frames > 0:
            if self.speed > 0:
                target_speed *= 1.5

            self.boost_frames -= 1

        forward_speed += (target_speed - forward_speed) * 0.25        # Le glissement latéral diminue progressivement
        # Détermine si la voiture commence à déraper
        if abs(forward_speed) >= self.drift_threshold:
            lateral_speed *= self.drift_friction
        else:
            # La voiture adhère davantage à la route
            lateral_speed *= 0.70
        # Reconstruction de la vitesse sur les deux axes
        self.velocity_x = (
            forward_speed * forward_x + lateral_speed * side_x
        )
        self.velocity_y = (
            forward_speed * forward_y + lateral_speed * side_y
        )
        # Déplacement
        self.x += self.velocity_x
        self.y += self.velocity_y

    def turn_left(self) -> None:
        """Tourne la voiture vers la gauche"""
        self.angle -= 5
    def turn_right(self) -> None:
        """Tourne la voiture vers la droite"""
        self.angle += 5
    def apply_friction(self) -> None:
        """Simule les frottements de l'air sur la vitesse de la voiture"""
        self.speed *= AIR_FRICTION
#
    
    def build_sprite(self) -> pygame.Surface:
        """Crée une voiture vue du dessus."""
        surf = pygame.Surface((CAR_WIDTH, CAR_HEIGHT), pygame.SRCALPHA)

        # Roues noires
        wheel_color = (25, 25, 25)
        pygame.draw.rect(surf, wheel_color, (1, 8, 7, 13), border_radius=2)
        pygame.draw.rect(surf, wheel_color, (CAR_WIDTH - 8, 8, 7, 13), border_radius=2)
        pygame.draw.rect(surf, wheel_color, (1, 30, 7, 13), border_radius=2)
        pygame.draw.rect(surf, wheel_color, (CAR_WIDTH - 8, 30, 7, 13), border_radius=2)

        # Carrosserie
        pygame.draw.rect(
            surf, self.color,
            (5, 2, CAR_WIDTH - 10, CAR_HEIGHT - 4),
            border_radius=7
        )

        # Pare-brise avant
        pygame.draw.rect(
            surf, (100, 190, 220),
            (9, 7, CAR_WIDTH - 18, 11),
            border_radius=4
        )

        # Vitre arrière
        pygame.draw.rect(
            surf, (70, 130, 160),
            (9, 29, CAR_WIDTH - 18, 9),
            border_radius=3
        )

        # Phares avant
        pygame.draw.rect(surf, (255, 245, 170), (8, 2, 5, 3), border_radius=1)
        pygame.draw.rect(surf, (255, 245, 170), (CAR_WIDTH - 13, 2, 5, 3), border_radius=1)

        return surf


    def get_rotated_sprite(self) -> tuple[pygame.Surface, pygame.Rect]:
        """Retourne l'image tournée et le rectangle de la voiture"""
        rotated = pygame.transform.rotate(self.sprite, -self.angle)
        rect = rotated.get_rect(center=(int(self.x), int(self.y)))
        return rotated, rect
