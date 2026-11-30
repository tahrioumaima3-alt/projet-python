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
    def __init__(self, start_col: int, start_row: int):
        """Initialise la position, la vitesse et l'image de la voiture"""
        self.x = start_col * TILE_SIZE + TILE_SIZE // 2
        self.y = start_row * TILE_SIZE + TILE_SIZE // 2
        self.speed: float = 0.0
        self.traction: float = 1.0
        self.current_grip: float = 1.0
        self.boost_frames = 0
        self.angle: float = 0.0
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

        # Empêcher la voiture de sortir de la fenêtre
        half_width = CAR_WIDTH / 2
        half_height = CAR_HEIGHT / 2
        """si la voiture touche un bord, sa vitesse dans cette direction est annulée"""
        if self.x < half_width:
            self.x = half_width
            self.velocity_x = 0

        elif self.x > WINDOW_WIDTH - half_width:
            self.x = WINDOW_WIDTH - half_width
            self.velocity_x = 0

        if self.y < half_height:
            self.y = half_height
            self.velocity_y = 0

        elif self.y > WINDOW_HEIGHT - half_height:
            self.y = WINDOW_HEIGHT - half_height
            self.velocity_y = 0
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
        """Crée l'image rectangulaire de la voiture"""
        surf = pygame.Surface((CAR_WIDTH, CAR_HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(surf, (255, 0, 0), (0, 0, CAR_WIDTH,
                         CAR_HEIGHT), border_radius=5)
        return surf

    def get_rotated_sprite(self) -> tuple[pygame.Surface, pygame.Rect]:
        """Retourne l'image tournée et le rectangle de la voiture"""
        rotated = pygame.transform.rotate(self.sprite, -self.angle)
        rect = rotated.get_rect(center=(int(self.x), int(self.y)))
        return rotated, rect
