import pygame


MAPPING_P1 = {
    pygame.K_z: "accelerate",
    pygame.K_w: "accelerate",
    pygame.K_s: "reverse",
    pygame.K_q: "left",
    pygame.K_a: "left",
    pygame.K_d: "right",
    pygame.K_SPACE: "use_item"
}

MAPPING_P2 = {
    pygame.K_UP: "accelerate",
    pygame.K_DOWN: "reverse",
    pygame.K_LEFT: "left",
    pygame.K_RIGHT: "right",
    pygame.K_RETURN: "use_item"
}


class InputHandler:
    """Gère les entrées clavier des deux joueurs."""
    def __init__(self):
        """Initialise les dictionnaires de touches pour chaque joueur."""
        self.mappings = [MAPPING_P1, MAPPING_P2]

    def get_inputs(self, player_index: int = 0) -> dict:
        """Retourne un dictionnaire des actions actives pour le joueur donné."""
        keys = pygame.key.get_pressed()
        mapping = self.mappings[player_index]
        actions = {
            "accelerate": False,
            "brake": False,
            "reverse": False,
            "left": False,
            "right": False,
            "use_item": False
        }
        for key, action in mapping.items():
            if keys[key]:
                actions[action] = True
        return actions
