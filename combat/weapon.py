import pygame
import math

class Weapon:
    def __init__(self, owner, cooldown):
        self.owner = owner
        self.cooldown = cooldown
        self.timer = 0

    def update(self, dt):
        self.timer -= dt

    def can_attack(self):
        return self.timer <= 0

    def attack(self):
        if self.can_attack():
            self.timer = self.cooldown
            return self.perform_attack()
        return None

    def perform_attack(self):
        pass

class Sword(Weapon):
    def __init__(self, owner):
        super().__init__(owner, 0.4)

    def perform_attack(self):
        rect = self.owner.rect.copy()
        # Simple hitbox in front of player based on direction, default right
        if self.owner.direction.length() == 0:
             rect.x += 30
        else:
            rect.center += self.owner.direction * 30
        return {"type": "melee", "rect": rect, "damage": 20}

class Projectile(pygame.sprite.Sprite):
    def __init__(self, x, y, direction, speed, damage, color, duration=2):
        super().__init__()
        self.image = pygame.Surface((10, 10))
        self.image.fill(color)
        self.rect = self.image.get_rect(center=(x, y))
        self.direction = direction
        self.speed = speed
        self.damage = damage
        self.duration = duration

    def update(self, dt):
        self.rect.center += self.direction * self.speed * dt
        self.duration -= dt
        if self.duration <= 0:
            self.kill()

class Bow(Weapon):
    def __init__(self, owner):
        super().__init__(owner, 0.8)

    def perform_attack(self):
        direction = self.owner.direction
        if direction.length() == 0:
            direction = pygame.Vector2(1, 0)
        
        return {
            "type": "projectile", 
            "object": Projectile(self.owner.rect.centerx, self.owner.rect.centery, direction, 400, 10, (255, 255, 0)) # Yellow arrow
        }

class Magic(Weapon):
    def __init__(self, owner):
        super().__init__(owner, 1.5)

    def perform_attack(self):
        # Fireball
        direction = self.owner.direction
        if direction.length() == 0:
            direction = pygame.Vector2(1, 0)

        return {
            "type": "projectile",
            "object": Projectile(self.owner.rect.centerx, self.owner.rect.centery, direction, 250, 40, (0, 0, 255), 3) # Blue fireball
        }
