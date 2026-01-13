import sys
import pygame
from world.map import Map

try:
    pygame.init()
    pygame.display.set_mode((100, 100)) # Needed for load_pygame
    m = Map("assets/maps/village.tmx")
    print(f"Map loaded: {m.width}x{m.height}px")
except Exception as e:
    print(f"Error: {e}")
    sys.exit(1)
print("Verification successful")
