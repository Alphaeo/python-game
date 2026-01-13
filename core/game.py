# core/game.py
import pygame
import json
import random
import os
import math
from entities.player import Player, OtherPlayer
from entities.enemy import Enemy
from entities.chest import Chest
from inventory.item import Item
from world.map import Map
from core.camera import Camera
from core.ui import UI
from network.client import NetworkClient

class Game:
    def __init__(self, username, mode):
        pygame.init()
        pygame.mixer.init() # Initialise le mixer audio
        self.screen = pygame.display.set_mode((800, 600))
        self.clock = pygame.time.Clock()
        self.current_map_name = "village.tmx"
        self.map = Map(f"assets/maps/{self.current_map_name}")
        self.username = username
        self.player = Player(self.map.width // 2, self.map.height // 2)
        
        # Charger la sauvegarde si nécessaire
        if mode == "continue":
            self.load_game()
        
        self.camera = Camera(self.map.width, self.map.height)
        self.ui = UI()

        # Réseau
        from core.settings import NETWORK_HOST, NETWORK_PORT
        self.client = NetworkClient(host=NETWORK_HOST, port=NETWORK_PORT)
        self.is_connected = self.client.connect()
        self.other_players = pygame.sprite.Group()
        self.other_players_map = {} # id -> sprite
        
        # Musique de fond
        self.load_music()
        
        self.save_timer = 0

    def load_game(self):
        save_path = f"assets/saves/{self.username}.json"
        if os.path.exists(save_path):
            with open(save_path, "r") as f:
                data = json.load(f)
                self.player.from_dict(data)
                print(f"Bienvenue {self.username}, partie chargée !")

    def save_game(self):
        save_path = f"assets/saves/{self.username}.json"
        data = self.player.to_dict()
        with open(save_path, "w") as f:
            json.dump(data, f)
        # print("Sauvegarde effectuée...")

    def load_music(self):
        music_path = "assets/music/music_pok.mp3"
        if os.path.exists(music_path):
            pygame.mixer.music.load(music_path)
            pygame.mixer.music.play(-1) # -1 pour boucler indéfiniment
            print("Musique de fond lancée.")
        else:
            print(f"Avertissement : Fichier de musique non trouvé à {music_path}")
        
        self.enemies = pygame.sprite.Group()
        self.chests = pygame.sprite.Group()
        self.spawn_objects()
        
        self.is_dead = False
        self.death_timer = 0
        self.respawn_delay = 2.0 # seconds

    def check_map_transitions(self):
        for rect in self.map.transitions:
            if self.player.rect.colliderect(rect):
                print(f"Transition détectée ! Passage vers l'autre map.")
                if self.current_map_name == "village.tmx":
                    self.change_map("forest.tmx")
                else:
                    self.change_map("village.tmx")
                break

    def change_map(self, target_map_name):
        print(f"Transition vers {target_map_name}...")
        self.current_map_name = target_map_name
        self.map = Map(f"assets/maps/{target_map_name}")
        self.camera.width = self.map.width
        self.camera.height = self.map.height
        
        # Clear entities and respawn
        self.enemies.empty()
        self.chests.empty()
        self.spawn_objects()
        
        # Move player to a safe spot (center of the TMX area, not the whole map with margins)
        self.player.rect.center = (self.map.width // 2, self.map.height // 2)

    def spawn_objects(self):
        # Spawn enemies further away (e.g., top right and bottom left corners of the map)
        for _ in range(5):
             x = random.randint(600, 1500)
             y = random.randint(100, 800)
             self.enemies.add(Enemy(x, y))
        
        # Spawn 3 chests with different weapons
        self.chests.add(Chest(200, 200, Item("sword", "weapon")))
        self.chests.add(Chest(250, 200, Item("bow", "weapon")))
        self.chests.add(Chest(300, 200, Item("magic", "weapon")))

    def run(self):
        running = True
        while running:
            dt = self.clock.tick(60) / 1000

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                if not self.is_dead and event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_e:
                        self.player.interact(self.chests)

            if not self.is_dead:
                self.player.update(dt)
                
                # Restreindre le joueur aux limites de la map (Légèrement assoupli pour les transitions)
                margin_limit = self.map.margin - 10
                self.player.rect.left = max(margin_limit, self.player.rect.left)
                self.player.rect.right = min(self.map.width - margin_limit, self.player.rect.right)
                self.player.rect.top = max(margin_limit, self.player.rect.top)
                self.player.rect.bottom = min(self.map.height - margin_limit, self.player.rect.bottom)
                
                self.check_map_transitions()
                self.enemies.update(dt, self.player)
                self.camera.update(self.player)

                # Periodic Save (toutes les 5 secondes)
                self.save_timer += dt
                if self.save_timer > 5:
                    self.save_game()
                    self.save_timer = 0

                # Send position to server
                if self.is_connected:
                    self.client.send({"type": "move", "x": self.player.rect.centerx, "y": self.player.rect.centery})

                # Receive and update other players
                self.sync_multiplayer()

                # Collisions
                # 1. Projectiles vs Enemies
                for projectile in self.player.projectiles:
                    hits = pygame.sprite.spritecollide(projectile, self.enemies, False)
                    for enemy in hits:
                        enemy.take_damage(projectile.damage)
                        projectile.kill()
                
                # 2. Melee vs Enemies
                if self.player.attack_hitbox:
                    # Manually check rect collision for melee since hitbox isn't a sprite
                    for enemy in self.enemies:
                        if self.player.attack_hitbox.colliderect(enemy.rect):
                            enemy.take_damage(self.player.damage_dealt)

                # 3. Enemies vs Player
                hits = pygame.sprite.spritecollide(self.player, self.enemies, False)
                if hits:
                    self.player.health -= 15 * dt # Slightly increased DPS
                    if self.player.health <= 0:
                        self.player.health = 0
                        self.is_dead = True
                        self.death_timer = self.respawn_delay
            else:
                self.death_timer -= dt
                if self.death_timer <= 0:
                    self.is_dead = False
                    self.player.respawn(self.map.width // 2, self.map.height // 2) # Point de départ au centre de la map actuelle

            self.screen.fill((0, 0, 0))
            
            # Render map with camera
            self.map.render(self.screen, self.camera)
            
            # Render Chests with camera
            for chest in self.chests:
                 self.screen.blit(chest.image, self.camera.apply(chest))
            
            # Render other players
            for other in self.other_players:
                self.screen.blit(other.image, self.camera.apply(other))

            # Render player with camera
            self.screen.blit(self.player.image, self.camera.apply(self.player))
            
            # Render Enemies with camera
            for enemy in self.enemies:
                 self.screen.blit(enemy.image, self.camera.apply(enemy))

            # Render Projectiles with camera
            for projectile in self.player.projectiles:
                 self.screen.blit(projectile.image, self.camera.apply(projectile))
            
            # Debug hitbox with camera
            if self.player.attack_hitbox:
                rect = self.camera.apply_rect(self.player.attack_hitbox)
                pygame.draw.rect(self.screen, (255, 0, 0), rect, 2)
            
            # Render Sword Attack Animation
            if self.player.attack_animation_timer > 0:
                sword_img = self.ui.item_images.get("sword")
                if sword_img:
                    # Calculate position and rotation based on attack_direction
                    offset = self.player.attack_direction * 40
                    sword_pos = self.player.rect.center + offset
                    
                    # Rotate toward direction
                    angle = math.degrees(math.atan2(-self.player.attack_direction.y, self.player.attack_direction.x))
                    rotated_sword = pygame.transform.rotate(sword_img, angle - 45) # Offset for sprite orientation
                    
                    sprite_rect = rotated_sword.get_rect(center=sword_pos)
                    self.screen.blit(rotated_sword, self.camera.apply_rect(sprite_rect))

            # Debug transitions
            for t_rect in self.map.transitions:
                pygame.draw.rect(self.screen, (0, 255, 0), self.camera.apply_rect(t_rect), 2)
            
            # Render UI
            self.ui.draw(self.screen, self.player)
            self.ui.draw_minimap(self.screen, self.player, self.map)

            if self.is_dead:
                 self.ui.draw_death_message(self.screen)

            pygame.display.flip()

    def sync_multiplayer(self):
        if not self.is_connected: return

        data_copy = self.client.other_players_data.copy()
        for pid, data in data_copy.items():
            if data["type"] == "quit":
                if pid in self.other_players_map:
                    self.other_players_map[pid].kill()
                    del self.other_players_map[pid]
                    del self.client.other_players_data[pid]
            elif data["type"] == "move":
                if pid not in self.other_players_map:
                    new_player = OtherPlayer(data["x"], data["y"])
                    self.other_players_map[pid] = new_player
                    self.other_players.add(new_player)
                else:
                    self.other_players_map[pid].update_position(data["x"], data["y"])
