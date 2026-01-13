from core.game import Game
from core.menu import Menu
import pygame

def main():
    pygame.init()
    screen = pygame.display.set_mode((800, 600))
    
    # Écran d'accueil
    menu = Menu(screen)
    username, mode = menu.run()
    
    # Lancement du jeu
    game = Game(username, mode)
    game.run()

if __name__ == "__main__":
    main()
