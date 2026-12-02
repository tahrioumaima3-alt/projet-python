"""Modèle principal du jeu : état global, circuit courant, voitures.

Cette classe est le point d'entrée du modèle.
Elle orchestre le chargement du circuit, la sélection de circuit, et
délègue la logique de course au RaceCoordinator.
"""

from constants import GameState, GRID_ROWS, GRID_COLS, TILE_SIZE
from model.car import Car
from model.circuit import Circuit
from model.road_tile import RoadTile
import math

class GameModel:
    """État complet du jeu, indépendant de pygame.

    Attributes:
        state: État courant du jeu (voir ``GameState``).
        circuit: Circuit actuellement chargé, ou ``None`` avant chargement.
        car: Voiture du joueur (une seule pour l'instant).
        available_circuits: Liste des identifiants de circuits disponibles.
        selected_circuit_index: Index du circuit sélectionné dans le menu.
    """

    def __init__(self):
        self.state: str = GameState.MENU
        self.circuit: Circuit | None = None
        self.cars: list[Car] = []
        self.available_circuits: list[str] = ["track1", "track2"]
        self.selected_circuit_index: int = 0

    # ---- Sélection de circuit ----------------------------------------

    def select_next_circuit(self) -> None:
        """Passe au circuit suivant dans la liste (bouclage en fin de liste)."""
        self.selected_circuit_index = (
            (self.selected_circuit_index + 1) % len(self.available_circuits)
        )

    def select_previous_circuit(self) -> None:
        """Passe au circuit précédent dans la liste (bouclage en début)."""
        self.selected_circuit_index = (
            (self.selected_circuit_index - 1) % len(self.available_circuits)
        )

    def get_selected_circuit_name(self) -> str:
        """Retourne l'identifiant du circuit actuellement sélectionné."""
        return self.available_circuits[self.selected_circuit_index]

    # ---- Chargement --------------------------------------------------
    def load_circuit(self) -> None:
        """Construit un circuit en serpent avec plusieurs terrains."""
        grid = []
        track_cells = set()
        # Première ligne horizontale
        for col in range(2, 14):
            for row in (1, 2):
                track_cells.add((col, row))
        # Virage à droite
        for row in range(1, 5):
            for col in (12, 13):
                track_cells.add((col, row))
        # Deuxième ligne horizontale
        for col in range(2, 14):
            for row in (4, 5):
                track_cells.add((col, row))
        # Virage à gauche
        for row in range(4, 8):
            for col in (2, 3):
                track_cells.add((col, row))
        # Troisième ligne horizontale
        for col in range(2, 14):
            for row in (7, 8):
                track_cells.add((col, row))
        # Dernier virage à droite
        for row in range(7, 11):
            for col in (12, 13):
                track_cells.add((col, row))
        # Dernière ligne horizontale
        for col in range(2, 14):
            for row in (10, 11):
                track_cells.add((col, row))
        # Fermeture du circuit par le bord gauche
        for row in range(1, 11):
            track_cells.add((0, row))

        # Raccord avec la ligne de départ
        track_cells.add((1, 1))

        # Raccord avec la dernière ligne
        track_cells.add((1, 10))
        """Cela crée une route verticale à gauche qui relie la première ligne horizontale à la dernière
        Le circuit formera ainsi une boucle fermée"""
        for row in range(1, 12):
            for col in (2, 3):
                track_cells = set()
                # Ligne horizontale du haut
                for col in range(2, 14):
                    for row in (1, 2):
                        track_cells = set()
                        # Première ligne horizontale
                        for col in range(2, 14):
                            for row in (1, 2):
                                track_cells.add((col, row))

                        # Virage à droite
                        for row in range(1, 5):
                            for col in (12, 13):
                                track_cells.add((col, row))

                        # Deuxième ligne horizontale
                        for col in range(2, 14):
                            for row in (4, 5):
                                track_cells.add((col, row))

                        # Virage à gauche
                        for row in range(4, 8):
                            for col in (2, 3):
                                track_cells.add((col, row))

                        # Troisième ligne horizontale
                        for col in range(2, 14):
                            for row in (7, 8):
                                track_cells.add((col, row))

                        # Dernier virage à droite
                        for row in range(7, 11):
                            for col in (12, 13):
                                track_cells.add((col, row))

                        # Dernière ligne horizontale
                        for col in range(2, 14):
                            for row in (10, 11):
                                track_cells.add((col, row))
        # Construction des terrains
        for row_idx in range(GRID_ROWS):
            row = []

            for col_idx in range(GRID_COLS):
                if (col_idx, row_idx) in track_cells:
                    terrain = "asphalt"
                elif row_idx < 6 and col_idx > 8:
                    terrain = "ice"
                elif row_idx > 6 and col_idx < 8:
                    terrain = "dirt"
                elif col_idx == 0 or col_idx == GRID_COLS - 1:
                    terrain = "void"
                else:
                    terrain = "grass"

                row.append(RoadTile(col=col_idx,row=row_idx,
                    terrain_type=terrain))

            grid.append(row)

        self.circuit = Circuit(
            grid=grid,
            checkpoints=[(12, 1), (2, 4), (12, 7)],
            finish_line = (2, 10)
        )
        self.spawn_car()

    
    def spawn_car(self) -> None:
        self.cars = [
            Car(3, 1),
            Car(3, 2)
        ]

        for car in self.cars:
            car.angle = 90

        # Prochain checkpoint à atteindre pour chaque joueur
        self.checkpoint_progress = [0, 0]
        # Nombre de tours effectués par chaque joueur
        self.lap_counts = [0, 0]
        # Nombre de tours nécessaires pour terminer la course
        self.total_laps = 3
        # Dernière position sûre de chaque voiture
        self.last_safe_positions = [
            (car.x, car.y) for car in self.cars
            ]
    def check_checkpoints(self) -> None:
        """Vérifie le prochain checkpoint de chaque joueur."""

        if self.circuit is None:
            return

        for i, car in enumerate(self.cars):

            # Vérifier s'il reste des checkpoints
            progress = self.checkpoint_progress[i]

            if progress >= len(self.circuit.checkpoints):
                continue

            # Position du prochain checkpoint
            col, row = self.circuit.checkpoints[progress]

            # Centre de la case du checkpoint
            checkpoint_x = col * TILE_SIZE + TILE_SIZE // 2
            checkpoint_y = row * TILE_SIZE + TILE_SIZE // 2

            # Distance entre la voiture et le checkpoint
            distance = math.sqrt(
                (car.x - checkpoint_x) ** 2
                + (car.y - checkpoint_y) ** 2
            )

            # Le checkpoint est validé si la voiture est suffisamment proche
            if distance < TILE_SIZE / 2:
                self.checkpoint_progress[i] += 1
                self.last_safe_positions[i] = (car.x, car.y)
                """ à chaque checkpoint validé, on enregistre la position actuelle de la voiture. Si elle tombe ensuite dans le vide, 
                on pourra la téléporter à cet endroit"""
                print(f"Joueur {i + 1} : checkpoint C{progress + 1} validé !")
    def check_finish_line(self) -> None:
        '''Vérifie si une voiture franchit l'une des 2 lignes d'arrivée après tous les checkpoints.'''
        if self.circuit is None or self.circuit.finish_line is None:
            return
        col, row = self.circuit.finish_line
        min_y = row * TILE_SIZE - 10
        max_y = (row + 2) * TILE_SIZE + 10
        max_x = (col + 1) * TILE_SIZE
        data = self.__dict__
        init_states = data.get("initial_car_states", [])

        for i, car in enumerate(self.cars):
            # Obligation de valider tous les checkpoints dans l'ordre
            if self.checkpoint_progress[i] < len(self.circuit.checkpoints):
                continue
            if car.x <= max_x and min_y <= car.y <= max_y:
                self.lap_counts[i] += 1
                self.checkpoint_progress[i] = 0
                if self.lap_counts[i] >= self.total_laps:
                    names = data.get("player_names", [])
                    self.winner = names[i] if i < len(names) else f"Joueur {i + 1}"
                    self.winner_index = i
                    self.state = GameState.FINISHED
                    return
                # Replacer la voiture dans son état initial exact pour le circuit courant
                if i < len(init_states):
                    start_x, start_y, start_angle = init_states[i]
                else:
                    start_x = 3 * TILE_SIZE + TILE_SIZE // 2
                    start_y = (1 + i) * TILE_SIZE + TILE_SIZE // 2
                    start_angle = 0
                car.x = start_x
                car.y = start_y
                car.angle = start_angle
                car.speed = 0
                car.velocity_x = 0
                car.velocity_y = 0
                safe_pos = data.get("last_safe_positions", [])
                if i < len(safe_pos):
                    safe_pos[i] = (start_x, start_y)
                # Couper tout effet résiduel (tête-à-queue, boost) au changement de tour
                stuns = data.get("stun_timers", [])
                if i < len(stuns):
                    stuns[i] = 0.0
                boosts = data.get("boost_timers", [])
                if i < len(boosts):
                    boosts[i] = 0.0

    def respawn_car(self, i: int) -> None:
        """Replace la voiture à sa dernière position sûre."""
        car = self.cars[i]
        # Récupérer la dernière position sûre
        car.x, car.y = self.last_safe_positions[i]
        # Annuler toute sa vitesse
        car.speed = 0
        car.velocity_x = 0
        car.velocity_y = 0
    def check_void(self) -> None:
        """On calcule la colonne et la ligne où se trouve la voiture
           Si elle sort de la grille, on considère qu'elle est dans le vide
           Si la case contient le terrain "void", on la téléporte"""
        if self.circuit is None:
            return
        for i, car in enumerate(self.cars):
            col = int(car.x // TILE_SIZE)
            row = int(car.y // TILE_SIZE)
            # Vérifier si la voiture est hors de la carte
            if not (0 <= col < self.circuit.cols and
                    0 <= row < self.circuit.rows):
                self.respawn_car(i)
                continue
            # Vérifier si la case est du vide
            tile = self.circuit.grid[row][col]
            if tile.terrain_type == "void":
                self.respawn_car(i)
    # ---- Mise à jour -------------------------------------------------
    def update(self) -> None:
        """Met à jour les deux voitures à chaque frame."""
        if self.state != GameState.RACING or self.circuit is None:
            return

        for car in self.cars:
            car.apply_friction()
            car.update_position(car.current_grip)
        self.check_checkpoints()
        self.check_finish_line()
        self.check_void() #on vérifie la position des voitures après leur déplacement
        """vérifier à chaque mise à jour si un joueur a terminé ses checkpoints et atteint la ligne d'arrivée""" 