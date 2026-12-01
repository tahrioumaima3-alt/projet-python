import pygame
import sys
from constants import WINDOW_WIDTH, WINDOW_HEIGHT, FPS, GameState
from model.game_model import GameModel
from view.game_view import GameView
from controller.input_handler import InputHandler


class GameController:
    """Contrôleur principal gérant la boucle de jeu et les entrées."""

    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()
        self.model = GameModel()
        self.view = GameView(self.screen)
        self.input_handler = InputHandler()
        self.running = True

    def run(self) -> None:
        """Boucle principale du jeu."""
        while self.running:
            self.handle_events()
            self.update()
            self.render()
            self.clock.tick(FPS)
    def handle_events(self) -> None:
        """Gère les événements pygame."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()
            elif event.type == pygame.KEYDOWN:
                self.handle_keydown(event.key)

    def handle_keydown(self, key: int) -> None:
        """Redirige la touche appuyée selon l'état courant du jeu."""
        state = self.model.state
        if state == GameState.MENU:
            self.handle_menu_key(key)
        elif state == GameState.SELECT_CIRCUIT:
            self.handle_select_key(key)
        #KEYDOWN détecte l'appui initial sur la touche. Le boost ne sera donc pas réactivé à chaque image tant que le joueur garde la touche appuyée
        elif state == GameState.RACING:
            if key == pygame.K_ESCAPE:
                self.model.state = GameState.MENU
                return
            # Utilisation des objets
            for i, mapping in enumerate(self.input_handler.mappings):
                if mapping.get(key) == "use_item":
                    if i < len(self.model.cars):
                        self.model.cars[i].use_item()

        elif state == GameState.FINISHED:
            if key in (pygame.K_RETURN, pygame.K_ESCAPE):
                self.model.state = GameState.MENU
                
    def handle_menu_key(self, key: int) -> None:
        """Gère les touches dans le menu principal."""
        if key == pygame.K_RETURN:
            self.model.state = GameState.SELECT_CIRCUIT
        elif key == pygame.K_ESCAPE:
            self.quit()

    def handle_select_key(self, key: int) -> None:
        """Gère la navigation dans l'écran de sélection du circuit."""
        if key == pygame.K_UP:
            self.model.select_previous_circuit()
        elif key == pygame.K_DOWN:
            self.model.select_next_circuit()
        elif key == pygame.K_RETURN:
            self.model.load_circuit()
            self.model.state = GameState.RACING
        elif key == pygame.K_ESCAPE:
            self.model.state = GameState.MENU

    def update(self) -> None:
        """Met à jour les actions des joueurs et le modèle à chaque frame."""
        if self.model.state != GameState.RACING:
            return
        
        if hasattr(self.model, "cars") and len(self.model.cars) > 0:
            for i in range(len(self.model.cars)):
                car = self.model.cars[i]

                car.update_terrain(self.model.circuit)
                p_input = self.input_handler.get_inputs(i)
                self.apply_input(car, p_input)
        elif self.model.car is not None:
            p1_input = self.input_handler.get_inputs(0)
            self.apply_input(self.model.car, p1_input)
        
        self.model.update()
        if getattr(self.model, "winner", None) is not None:
            self.model.state = GameState.FINISHED

    def apply_input(self, car, player_input: dict) -> None:
        """Applique les commandes d'un joueur à sa voiture."""
        if player_input["accelerate"]:
            car.accelerate()
        if player_input["reverse"]:
            car.reverse()
        if player_input["left"]:
            car.turn_left()
        if player_input["right"]:
            car.turn_right()
        

    def render(self) -> None:
        """Demande à la vue de dessiner l'état courant."""
        self.view.draw(self.model)

    def quit(self) -> None:
        """Ferme proprement pygame et quitte le programme."""
        self.running = False
        pygame.quit()
        sys.exit()
