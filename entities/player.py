# entities/player.py
import pygame
from combat.weapon import Sword, Bow, Magic

class Player(pygame.sprite.Sprite):
    SPEED = 200

    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.image.load("assets/sprites/player.png").convert_alpha()
        self.rect = self.image.get_rect(center=(x, y))

        self.direction = pygame.Vector2()

        # Stats
        self.max_health = 100
        self.health = 100
        self.max_mana = 50
        self.mana = 50

        # Inventory
        from inventory.inventory import Inventory
        self.inventory = Inventory()
        self.active_slot = 0

        # Combat
        self.sword = Sword(self)
        self.bow = Bow(self)
        self.magic = Magic(self)
        self.current_weapon = None # Start with no weapon
        self.attack_hitbox = None # For melee
        self.projectiles = pygame.sprite.Group() # For ranged
        
        # Animations
        self.attack_animation_timer = 0
        self.attack_animation_duration = 0.2
        self.attack_direction = pygame.Vector2(1, 0)

    def input(self):
        keys = pygame.key.get_pressed()
        self.direction.xy = 0, 0

        # Déplacement
        if keys[pygame.K_UP]: self.direction.y = -1
        if keys[pygame.K_DOWN]: self.direction.y = 1
        if keys[pygame.K_LEFT]: self.direction.x = -1
        if keys[pygame.K_RIGHT]: self.direction.x = 1

        if self.direction.length() > 0:
            self.direction = self.direction.normalize()

        # Weapon Switching (By Inventory Slot 1-5)
        slot_keys = [pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5]
        for i, key in enumerate(slot_keys):
            if keys[key] and i < len(self.inventory.items):
                self.active_slot = i
                item = self.inventory.items[i]
                if item.type == "weapon":
                    if item.name == "sword": self.current_weapon = self.sword
                    elif item.name == "bow": self.current_weapon = self.bow
                    elif item.name == "magic": self.current_weapon = self.magic

        # Attaque (Clic Droit)
        mouse_buttons = pygame.mouse.get_pressed()
        if mouse_buttons[2] and self.current_weapon: # 2: Clic Droit
            attack_result = self.current_weapon.attack()
            if attack_result:
                if attack_result["type"] == "melee":
                    self.attack_hitbox = attack_result["rect"]
                    self.damage_dealt = attack_result["damage"]
                    # Déclencher l'animation
                    self.attack_animation_timer = self.attack_animation_duration
                    if self.direction.length() > 0:
                        self.attack_direction = self.direction.copy()
                elif attack_result["type"] == "projectile":
                    self.projectiles.add(attack_result["object"])

    def interact(self, chests):
        # Open chests
        hits = pygame.sprite.spritecollide(self, chests, False)
        for chest in hits:
            item = chest.open()
            if item:
                self.inventory.add(item)
                print(f"Looted: {item.name}")

    def to_dict(self):
        return {
            "health": self.health,
            "mana": self.mana,
            "x": self.rect.centerx,
            "y": self.rect.centery,
            "inventory": self.inventory.to_dict()
        }

    def from_dict(self, data):
        self.health = data.get("health", self.max_health)
        self.mana = data.get("mana", self.max_mana)
        self.rect.center = (data.get("x", 400), data.get("y", 300))
        if "inventory" in data:
            self.inventory.from_dict(data["inventory"])

    def respawn(self, x, y):
        self.health = self.max_health
        self.mana = self.max_mana
        self.rect.center = (x, y)
        self.direction.xy = 0, 0
        # Optional: clear active projectiles on death? 
        # For now just reset position and stats.

    def update(self, dt):
        self.input()
        self.rect.center += self.direction * self.SPEED * dt

        # Update cooldown
        if self.current_weapon:
             self.current_weapon.update(dt)
        self.projectiles.update(dt)
        
        # Update animation
        if self.attack_animation_timer > 0:
            self.attack_animation_timer -= dt

        # La hitbox melee ne dure qu'une frame
        if self.attack_hitbox:
            self.attack_hitbox = None
            self.damage_dealt = 0

class OtherPlayer(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.image.load("assets/sprites/player.png").convert_alpha()
        # Light tint or transparent to differentiate?
        self.image.fill((100, 100, 255, 128), special_flags=pygame.BLEND_RGBA_MULT)
        self.rect = self.image.get_rect(center=(x, y))

    def update_position(self, x, y):
        self.rect.center = (x, y)

    def draw(self, screen):
        screen.blit(self.image, self.rect)
        self.projectiles.draw(screen) # Wrong, this draws without camera. Handled in Game.

        # DEBUG : afficher la hitbox
        if self.attack_hitbox:
            pygame.draw.rect(screen, (255, 0, 0), self.attack_hitbox, 2)
