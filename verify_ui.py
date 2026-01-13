import sys
import pygame
try:
    from core.camera import Camera
    from core.ui import UI
    from entities.player import Player
    from inventory.inventory import Inventory
    from core.game import Game
    
    g = Game()
    c = Camera(1000, 1000)
    u = UI()
    p = Player(0,0)
    
    print("Imports and init successful")
except Exception as e:
    print(f"Error: {e}")
    sys.exit(1)
