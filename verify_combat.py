import sys
import pygame
try:
    pygame.init()
    pygame.display.set_mode((100, 100))
    from entities.enemy import Enemy
    e = Enemy(0,0)
    print("Enemy created")
    
    from combat.weapon import Sword, Bow, Magic, Projectile
    print("Weapons imported")
    
    from entities.player import Player
    p = Player(0,0)
    
    # Check weapon switching logic existence
    if not hasattr(p, 'projectiles'):
        raise Exception("Player projectiles missing")
    if not hasattr(p, 'bow'):
         raise Exception("Player bow missing")
    
    # Check attack return
    res = p.bow.attack()
    if res['type'] != 'projectile':
        raise Exception("Bow attack failed")
        
    print("Verification successful")
except Exception as e:
    print(f"Error: {e}")
    sys.exit(1)
