import sys
import pygame
try:
    pygame.init()
    pygame.display.set_mode((100, 100))
    from world.map import Map
    m = Map("assets/maps/village.tmx")
    
    if not hasattr(m, 'minimap_surface'):
        raise Exception("minimap_surface missing")
    if not hasattr(m, 'minimap_rect'):
        raise Exception("minimap_rect missing")
        
    print(f"Minimap created: {m.minimap_rect}")
    
    from core.ui import UI
    ui = UI()
    if not hasattr(ui, 'draw_minimap'):
        raise Exception("UI.draw_minimap missing")
        
    print("Verification successful")
except Exception as e:
    print(f"Error: {e}")
    sys.exit(1)
