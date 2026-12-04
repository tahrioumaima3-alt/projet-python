## Projet Python:
Marioo Kart est un jeu de course en 2D développé en Python avec la bibliothèque Pygame, dans le cadre du projet de programmation du Master 1.

Le jeu s'inspire de l'univers des jeux de course de type Mario Kart. Il permet à deux joueurs de s'affronter sur différents circuits, avec des mécanismes de déplacement, de dérapage et d'interaction avec l'environnement.

L'objectif est de terminer la course en parcourant le nombre de tours demandé et en passant par les checkpoints dans le bon ordre.

## Fonctionnalités principales:

    -Menu principal : accès aux différentes options du jeu.
    -Sélection du circuit : possibilité de choisir parmi les 2 circuits disponibles.
    -Course à deux joueurs : deux voitures peuvent participer à la même course.
    -Déplacement des voitures : accélération, marche arrière et freinage.
    -Système de dérapage (drift) : glissement de la voiture lors des changements de direction.
    -Différents types de terrains : asphalte, herbe, terre, glace et vide, avec des effets différents sur l'adhérence des voitures.
    -Checkpoints : validation du parcours dans un ordre défini.
    -Système de tours : suivi de la progression de chaque joueur.
    -Objets de jeu : pièces, boîtes à objets.
    -Effets temporaires : certains objets permettent notamment d'obtenir un boost.
    -Gestion de la course : compte à rebours, pause, notifications et détection du vainqueur.
    -Interface graphique : affichage du chronomètre, des informations des joueurs et du classement final.

## Prérequis d'instalation :
    -Python 3 installé.
    -pip (gestionnaire de paquets Python).

## Installation des dépendances:
    -Cloner le dépôt GitHub :git clone https://github.com/tahrioumaima3-alt/projet-python
    -Accéder au dossier du projet : cd marioo_kart
    -Installer les dépendances : python -m pip install -r requirements.txt

## Lancement du jeu:
    -Depuis le dossier principal du projet, exécuter :
    python main.py
    -Le menu principal s'affiche et permet d'accéder aux différentes options du jeu.

## Commandes du jeu:
    -Les commandes sont gérées par le module controller/input_handler.py.
    -Les actions disponibles comprennent notamment :
        Accélérer.
        Reculer.
        Freiner.
        Tourner à gauche et à droite.
        Utiliser les actions proposées pendant la course.
        - Flèches directionnelles : naviguer dans les menus (mode, cylindrée, circuit)
        - Entrée : valider / lancer la course
        - P : mettre en pause ou reprendre
        - R : relancer la course (en pause ou à la fin)
        - Échap : revenir au menu ou quitter
        Joueur 1 (Mario) :
        - Z / S (ou W / S) : accélérer / freiner et reculer
        - Q / D (ou A / D) : tourner à gauche / à droite
        - E ou Espace : utiliser un objet

        Joueur 2 (Luigi) :
        - Flèche Haut / Bas : accélérer / freiner et reculer
        - Flèche Gauche / Droite : tourner à gauche / à droite
        - Shift Droit ou Entrée : utiliser un objet

## Organisation du code

    Le projet suit une architecture MVC :
    - main.py : initialise pygame et lance le contrôleur.
    - constants.py : regroupe les constantes (taille de fenêtre, FPS, couleurs, états du jeu).
    - model/ : gestion de la physique des voitures (car.py), des cases et circuits (road_tile.py, circuit.py) et des règles de course (game_model.py).
    - view/ : affichage des menus, des circuits, des voitures, du HUD et du podium (game_view.py).
    - controller/ : boucle principale du jeu (game_controller.py) et gestion du clavier (input_handler.py).

## Travail collaboratif:
    Membres du groupe
    Ce projet a été réalisé par :
    - Oumaima Tahri
    - Abdoulaye Sidibe
    - Omar Zarrouk
    -Le développement a été réparti entre les membres afin de travailler sur les différentes parties du jeu : modèle, affichage graphique, contrôleur et circuits.
    -Git et GitHub ont été utilisés pour partager le code, suivre les modifications et intégrer le travail de chaque membre.

## Utilisation de l'IA :

    L'intelligence artificielle a été utilisée comme outil d'assistance au cours du développement, notamment pour :
        -comprendre certaines parties du code et les concepts de programmation utilisés.
        -pour la planification des tâches et la roadmap du projet
        -Aider à identifier et corriger des erreurs.
        -Améliorer la rédaction des commentaires et des docstrings.
        -Obtenir des explications sur certaines fonctionnalités du projet.
    Les choix de conception, les tests et l'intégration des différentes parties ont été réalisés dans le cadre du travail du groupe.
