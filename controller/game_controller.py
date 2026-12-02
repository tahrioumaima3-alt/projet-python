import pygame
import sys
import math
import random
from constants import WINDOW_WIDTH, WINDOW_HEIGHT, TILE_SIZE, FPS, GameState
from model.game_model import GameModel
from view.game_view import GameView
from controller.input_handler import InputHandler


class GameController:
    '''Contrôleur principal gérant la boucle de jeu, les modes Mario Kart et les entrées.'''

    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Mario Kart 2D - Projet Python")
        self.clock = pygame.time.Clock()
        self.model = GameModel()
        self.view = GameView(self.screen)
        self.input_handler = InputHandler()
        self.running = True

        # Options Mario Kart stockées dans le modèle
        self.model.game_modes = [("Grand Prix (3 tours)", 3), ("Sprint (1 tour)", 1)]
        self.model.selected_mode_index = 0
        self.model.cc_modes = [("50cc", 1.0), ("100cc", 1.15), ("150cc", 1.30)]
        self.model.selected_cc_index = 1
        self.model.player_names = ["Mario (J1)", "Luigi (J2)"]
        self.model.initial_car_states = []
        self._reset_mario_state()

    def _reset_mario_state(self) -> None:
        self.model.race_time = 0.0
        self.model.countdown = 3.0
        self.model.go_timer = 0.0
        self.model.winner = None
        self.model.player_items = [None, None]
        self.model.player_coins = [0, 0]
        self.model.boost_timers = [0.0, 0.0]
        self.model.star_timers = [0.0, 0.0]
        self.model.stun_timers = [0.0, 0.0]
        self.model.item_boxes = []
        self.model.coins = []
        self.model.bananas = []
        self.model.notification = ""
        self.model.notification_timer = 0.0

    def start_race(self) -> None:
        '''Charge le circuit, applique le mode de jeu et place les objets Mario Kart.'''
        circuit_name = self.model.available_circuits[self.model.selected_circuit_index]
        self.model.load_circuit(circuit_name)
        self.model.initial_car_states = []
        for car in self.model.cars:
            car.speed = 0
            car.velocity_x = 0
            car.velocity_y = 0
            self.model.initial_car_states.append((car.x, car.y, car.angle))
        _, laps = self.model.game_modes[self.model.selected_mode_index]
        self.model.total_laps = laps
        self._reset_mario_state()
        self._spawn_mario_pickups()
        self.model.state = GameState.RACING

    def _spawn_mario_pickups(self) -> None:
        '''Place des boîtes à objets (?) et des pièces d'or sur les cases de route valides.'''
        if self.model.circuit is None:
            return
        grid = self.model.circuit.grid
        rows = len(grid)
        cols = len(grid[0]) if rows > 0 else 0
        if rows < 3 or cols < 5:
            return

        road_type = grid[1][3].terrain_type
        forbidden = set(self.model.circuit.checkpoints)
        forbidden.update({(3, 1), (3, 2), (2, 10), (2, 11)})
        if self.model.circuit.finish_line is not None:
            fc, fr = self.model.circuit.finish_line
            forbidden.update({(fc, fr), (fc, fr + 1)})

        road_tiles = []
        for r in range(1, rows - 1):
            for c in range(1, cols - 1):
                if (c, r) not in forbidden and grid[r][c].terrain_type == road_type:
                    road_tiles.append((c, r))

        if not road_tiles:
            return

        # 6 boîtes à objets réparties sur le circuit
        step_box = max(1, len(road_tiles) // 6)
        box_tiles = road_tiles[::step_box][:6]
        for c, r in box_tiles:
            self.model.item_boxes.append({
                "x": c * TILE_SIZE + TILE_SIZE // 2,
                "y": r * TILE_SIZE + TILE_SIZE // 2,
                "active": True,
                "respawn": 0.0
            })

        # 10 pièces d'or réparties sur d'autres cases de route
        remaining = [t for t in road_tiles if t not in box_tiles]
        step_coin = max(1, len(remaining) // 10)
        for c, r in remaining[::step_coin][:10]:
            self.model.coins.append({
                "x": c * TILE_SIZE + TILE_SIZE // 2,
                "y": r * TILE_SIZE + TILE_SIZE // 2,
                "active": True,
                "respawn": 0.0
            })

    def run(self) -> None:
        '''Boucle principale du jeu.'''
        while self.running:
            self.handle_events()
            self.update()
            self.render()
            self.clock.tick(FPS)

    def handle_events(self) -> None:
        '''Gère les événements pygame.'''
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()
            elif event.type == pygame.KEYDOWN:
                self.handle_keydown(event.key)

    def handle_keydown(self, key: int) -> None:
        '''Redirige la touche appuyée selon l'état courant du jeu.'''
        state = self.model.state
        if state == GameState.MENU:
            self.handle_menu_key(key)
        elif state == GameState.SELECT_CIRCUIT:
            self.handle_select_key(key)
        elif state == GameState.RACING:
            if key == pygame.K_ESCAPE:
                self.model.state = GameState.MENU
                return
            if key == pygame.K_p:
                self.model.state = GameState.PAUSED
                return
            # Utilisation des objets Mario Kart (J1: E / Espace, J2: Shift Droit / Entrée)
            if key in (pygame.K_e, pygame.K_SPACE):
                self._use_mario_item(0)
            elif key in (pygame.K_RSHIFT, pygame.K_RETURN):
                self._use_mario_item(1)
            for i, mapping in enumerate(self.input_handler.mappings):
                if mapping.get(key) == "use_item" and i < len(self.model.cars):
                    self._use_mario_item(i)
        elif state == GameState.PAUSED:
            if key in (pygame.K_p, pygame.K_RETURN):
                self.model.state = GameState.RACING
            elif key == pygame.K_r:
                self.start_race()
            elif key == pygame.K_ESCAPE:
                self.model.state = GameState.MENU
        elif state == GameState.FINISHED:
            if key == pygame.K_r:
                self.start_race()
            elif key in (pygame.K_RETURN, pygame.K_ESCAPE):
                self.model.state = GameState.MENU

    def handle_menu_key(self, key: int) -> None:
        '''Gère les touches dans le menu principal (mode de jeu, cylindrée, lancer).'''
        if key == pygame.K_LEFT:
            self.model.selected_mode_index = (self.model.selected_mode_index - 1) % len(self.model.game_modes)
        elif key == pygame.K_RIGHT:
            self.model.selected_mode_index = (self.model.selected_mode_index + 1) % len(self.model.game_modes)
        elif key == pygame.K_UP:
            self.model.selected_cc_index = (self.model.selected_cc_index + 1) % len(self.model.cc_modes)
        elif key == pygame.K_DOWN:
            self.model.selected_cc_index = (self.model.selected_cc_index - 1) % len(self.model.cc_modes)
        elif key == pygame.K_RETURN:
            self.model.state = GameState.SELECT_CIRCUIT
        elif key == pygame.K_ESCAPE:
            self.quit()

    def handle_select_key(self, key: int) -> None:
        '''Gère la navigation dans l'écran de sélection du circuit.'''
        if key == pygame.K_UP:
            self.model.select_previous_circuit()
        elif key == pygame.K_DOWN:
            self.model.select_next_circuit()
        elif key == pygame.K_RETURN:
            self.start_race()
        elif key == pygame.K_ESCAPE:
            self.model.state = GameState.MENU

    def _notify(self, text: str) -> None:
        self.model.notification = text
        self.model.notification_timer = 2.2

    def _use_mario_item(self, player_idx: int) -> None:
        '''Déclenche l'effet de l'objet Mario Kart du joueur.'''
        if player_idx >= len(self.model.player_items):
            return
        item = self.model.player_items[player_idx]
        if not item:
            return

        self.model.player_items[player_idx] = None
        name = self.model.player_names[player_idx] if player_idx < len(self.model.player_names) else f"J{player_idx + 1}"

        if item == "Champignon":
            self.model.boost_timers[player_idx] = 2.0
            self._notify(f"{name} utilise un Champignon Turbo !")
        elif item == "Étoile":
            self.model.star_timers[player_idx] = 4.0
            self._notify(f"{name} active la Super Étoile !")
        elif item == "Banane" and player_idx < len(self.model.cars):
            car = self.model.cars[player_idx]
            self.model.bananas.append({"x": car.x, "y": car.y, "owner": player_idx, "grace": 1.2})
            self._notify(f"{name} pose une Peau de Banane !")
        elif item == "Carapace":
            other = 1 - player_idx
            if other < len(self.model.cars) and self.model.star_timers[other] <= 0:
                self.model.stun_timers[other] = 1.2
                target = self.model.player_names[other] if other < len(self.model.player_names) else f"J{other + 1}"
                self._notify(f"{name} touche {target} avec une Carapace Rouge !")
            else:
                self._notify(f"{name} lance une Carapace Rouge !")

    def update(self) -> None:
        '''Met à jour le décompte, le chrono, les objets Mario Kart et le modèle.'''
        if self.model.state != GameState.RACING:
            return

        dt = 1.0 / FPS

        # Décompte 3, 2, 1 avant le départ
        if self.model.countdown > 0:
            self.model.countdown = max(0.0, self.model.countdown - dt)
            if self.model.countdown == 0.0:
                self.model.go_timer = 0.8
            return

        if self.model.go_timer > 0:
            self.model.go_timer = max(0.0, self.model.go_timer - dt)

        if self.model.notification_timer > 0:
            self.model.notification_timer = max(0.0, self.model.notification_timer - dt)
            if self.model.notification_timer == 0.0:
                self.model.notification = ""

        self.model.race_time += dt
        _, cc_mult = self.model.cc_modes[self.model.selected_cc_index]

        if len(self.model.cars) > 0:
            for i, car in enumerate(self.model.cars):
                car.update_terrain(self.model.circuit)

                # Mise à jour des timers d'effets Mario
                if self.model.boost_timers[i] > 0:
                    self.model.boost_timers[i] = max(0.0, self.model.boost_timers[i] - dt)
                if self.model.star_timers[i] > 0:
                    self.model.star_timers[i] = max(0.0, self.model.star_timers[i] - dt)

                if self.model.stun_timers[i] > 0:
                    self.model.stun_timers[i] = max(0.0, self.model.stun_timers[i] - dt)
                    car.speed *= 0.85
                    car.angle = (car.angle + 16) % 360
                    continue

                p_input = self.input_handler.get_inputs(i)
                self.apply_input(car, p_input)

                # Bonus vitesse (Champignon, Étoile, Cylindrée, Pièces)
                extra_mult = (cc_mult - 1.0) + min(self.model.player_coins[i], 10) * 0.015
                if self.model.boost_timers[i] > 0 or self.model.star_timers[i] > 0:
                    car.accelerate()
                    extra_mult += 0.25
                if extra_mult > 0 and p_input["accelerate"]:
                    car.x += car.velocity_x * extra_mult
                    car.y += car.velocity_y * extra_mult

        self._update_mario_pickups(dt)
        self.model.update()

        if self.model.winner is not None:
            self.model.state = GameState.FINISHED
            return

        for i, laps in enumerate(self.model.lap_counts):
            if laps >= self.model.total_laps:
                self.model.winner = self.model.player_names[i] if i < len(self.model.player_names) else f"Joueur {i + 1}"
                self.model.state = GameState.FINISHED
                break

    def _update_mario_pickups(self, dt: float) -> None:
        '''Gère les collisions avec les boîtes (?), les pièces et les bananes.'''
        for box in self.model.item_boxes:
            if not box["active"]:
                box["respawn"] -= dt
                if box["respawn"] <= 0:
                    box["active"] = True
                continue
            for i, car in enumerate(self.model.cars):
                if math.hypot(car.x - box["x"], car.y - box["y"]) < 30:
                    box["active"] = False
                    box["respawn"] = 5.0
                    if self.model.player_items[i] is None:
                        item = random.choice(["Champignon", "Étoile", "Banane", "Carapace"])
                        self.model.player_items[i] = item
                        name = self.model.player_names[i] if i < len(self.model.player_names) else f"J{i + 1}"
                        self._notify(f"{name} obtient : {item} !")
                    break

        for coin in self.model.coins:
            if not coin["active"]:
                coin["respawn"] -= dt
                if coin["respawn"] <= 0:
                    coin["active"] = True
                continue
            for i, car in enumerate(self.model.cars):
                if math.hypot(car.x - coin["x"], car.y - coin["y"]) < 26:
                    coin["active"] = False
                    coin["respawn"] = 8.0
                    self.model.player_coins[i] += 1
                    break

        remaining_bananas = []
        for b in self.model.bananas:
            if b["grace"] > 0:
                b["grace"] -= dt
            hit = False
            for i, car in enumerate(self.model.cars):
                if i == b["owner"] and b["grace"] > 0:
                    continue
                if math.hypot(car.x - b["x"], car.y - b["y"]) < 26:
                    hit = True
                    if self.model.star_timers[i] <= 0:
                        self.model.stun_timers[i] = 1.2
                        name = self.model.player_names[i] if i < len(self.model.player_names) else f"J{i + 1}"
                        self._notify(f"{name} glisse sur une Banane !")
                    break
            if not hit:
                remaining_bananas.append(b)
        self.model.bananas = remaining_bananas

    def apply_input(self, car, player_input: dict) -> None:
        '''Applique les commandes d'un joueur à sa voiture.'''
        if player_input["accelerate"]:
            car.accelerate()
        if player_input["reverse"]:
            car.reverse()
        if player_input["left"]:
            car.turn_left()
        if player_input["right"]:
            car.turn_right()

    def render(self) -> None:
        '''Demande à la vue de dessiner l'état courant.'''
        self.view.draw(self.model)

    def quit(self) -> None:
        '''Ferme proprement pygame et quitte le programme.'''
        self.running = False
        pygame.quit()
        sys.exit()
