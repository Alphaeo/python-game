import pygame
import random

class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        enemy_type = random.choice(["ennemy_1", "ennemy_2"])
        try:
            self.image = pygame.image.load(f"assets/sprites/{enemy_type}.png").convert_alpha()
        except:
            self.image = pygame.Surface((32, 32))
            color = (200, 50, 50) if enemy_type == "ennemy_1" else (200, 50, 200)
            self.image.fill(color) # Fallback if image not found
            
        self.rect = self.image.get_rect(center=(x, y))
        self.max_health = 50
        self.health = 50
        self.speed = 60 # Slower speed
        self.detection_radius = 250
        self.damage = 10
        self.attack_cooldown = 1.0
        self.attack_timer = 0

    def update(self, dt, player):
        # Move towards player only if in detection radius
        vec_to_player = pygame.Vector2(player.rect.center) - pygame.Vector2(self.rect.center)
        distance = vec_to_player.length()

        if distance < self.detection_radius and distance > 0:
            direction = vec_to_player.normalize()
            self.rect.center += direction * self.speed * dt
        
        self.attack_timer -= dt

    def take_damage(self, amount):
        self.health -= amount
        if self.health <= 0:
            self.kill()
