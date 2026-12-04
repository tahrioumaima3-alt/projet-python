import pygame
import math
from constants import (
    CAR_ACCELERATION, CAR_WIDTH, CAR_HEIGHT, TILE_SIZE,
    WINDOW_WIDTH, WINDOW_HEIGHT
)
GRIP_SCALE = 0.87
AIR_FRICTION = 0.995

class Car:
    """Gère une voiture du jeu et les éléments nécessaires à son déplacement
    La voiture possède une position, une vitesse, une orientation et une
    couleur. Son comportement dépend également du terrain sur lequel elle roule""" 
    def __init__(self, start_col: int, start_row: int,
             color: tuple = (230, 35, 35)):        
        """Crée une voiture à partir de sa case de départ
        Initialise sa position au centre de la case, sa vitesse, son angle,
        ses paramètres de conduite et son apparence"""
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
        self.velocity_x = 0.0 #vitesse horiz
        self.velocity_y = 0.0 #vitesse vertic

    def accelerate(self) -> None:
        """Fait augmenter la vitesse de la voiture
        en tenant compte de la traction du terrain"""        
        self.speed += CAR_ACCELERATION * self.traction

    def brake(self) -> None:
        """Ralentit la voiture progressivement sans lui permettre 
        de passer en marche arrière"""
        self.speed = max(0,self.speed - CAR_ACCELERATION * self.traction)

    def reverse(self) -> None:
        """Diminue la vitesse pour permettre à la voiture de reculer"""
        self.speed -= CAR_ACCELERATION * self.traction

    def use_item(self) -> None:
        """Active un boost qui augmente temporairement la vitesse de la voiture"""
        self.boost_frames = 300

    def update_terrain(self, circuit) -> None:
        """Récupère les propriétés du terrain situé sous la voiture
        Met à jour la traction, le seuil de dérapage et les frottements
        en fonction de la case occupée par la voiture"""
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
        """la mise à jour de la position de la voiture avec le drift
        Sépare la vitesse en une composante vers l'avant et une composante
        latérale. Le comportement de ces deux composantes dépend de l'adhérence
        et des propriétés du terrain"""
        #on calcule la direction dans laquelle la voiture est orientée
        angle_rad = math.radians(self.angle)
        forward_x = math.sin(angle_rad)
        forward_y = -math.cos(angle_rad)
        #on calcule la direction du glissement sur les côtés
        side_x = math.cos(angle_rad)
        side_y = math.sin(angle_rad)
        #pour séparer la vitesse en une partie longitudinale et une partie latérale
        forward_speed = (
            self.velocity_x * forward_x
            + self.velocity_y * forward_y)
        lateral_speed = (
            self.velocity_x * side_x
            + self.velocity_y * side_y)
        #le boost augmente de 50 % la vitesse cible lorsque la voiture avance
        target_speed = self.speed
        if self.boost_frames > 0:
            if self.speed > 0:
                target_speed *= 1.5
            self.boost_frames -= 1
        forward_speed += (target_speed - forward_speed) * 0.25 #Rapproche progressivement la vitesse vers l'avant de la vitesse cible
        #on vérifie si la vitesse est suffisante pour déclencher le dérapage
        if abs(forward_speed) >= self.drift_threshold:
            lateral_speed *= self.drift_friction
        else:
            #en cas d'absence de drift, le glissement latéral est davantage réduit
            lateral_speed *= 0.70
        #on recalcule les composantes horizontale et verticale de la vitesse
        self.velocity_x = (forward_speed * forward_x 
                            + lateral_speed* side_x )
        self.velocity_y = (forward_speed * forward_y 
                            + lateral_speed * side_y)
        #la mise à jour de la position de la voiture à partir de sa vitesse
        self.x += self.velocity_x
        self.y += self.velocity_y

    def turn_left(self) -> None:
        """fait tourner la voiture vers la gauche en modifiant son angle"""
        self.angle -= 5

    def turn_right(self) -> None:
        """tourne la voiture vers la droite"""
        self.angle += 5

    def apply_friction(self) -> None:
        """Applique les frottements de l'air pour réduire progressivement la vitesse"""
        self.speed *= AIR_FRICTION

    def build_sprite(self) -> pygame.Surface:
        """Dessine l'apparence de la voiture vue du dessus.
        Crée une image avec la carrosserie, les roues, les vitres et les phares,
        en utilisant la couleur choisie pour la voiture"""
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
            border_radius=7)
        # Pare-brise avant
        pygame.draw.rect(
            surf, (100, 190, 220),
            (9, 7, CAR_WIDTH - 18, 11),
            border_radius=4)
        # Vitre arrière
        pygame.draw.rect(
            surf, (70, 130, 160),
            (9, 29, CAR_WIDTH - 18, 9),
            border_radius=3)
        # Phares avant
        pygame.draw.rect(surf, (255, 245, 170), (8, 2, 5, 3), border_radius=1)
        pygame.draw.rect(surf, (255, 245, 170), (CAR_WIDTH - 13, 2, 5, 3), border_radius=1)
        return surf

    def get_rotated_sprite(self) -> tuple[pygame.Surface, pygame.Rect]:
        """Retourne l'image tournée et le rectangle de la voiture
        L'image est tournée selon l'angle actuel de la voiture et son rectangle
        est recalculé pour conserver son centre à la bonne position"""
        rotated = pygame.transform.rotate(self.sprite, -self.angle)
        rect = rotated.get_rect(center=(int(self.x), int(self.y)))
        return rotated, rect

