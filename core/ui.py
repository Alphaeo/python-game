import pygame

class UI:
    def __init__(self):
        # Basic font
        self.font = pygame.font.SysFont("arial", 18)
        self.bar_height = 20
        self.health_bar_width = 200
        self.mana_bar_width = 150
        self.item_box_size = 50
        
        # Item Sprite Mapping
        self.item_images = {}
        self.load_item_images()

    def load_item_images(self):
        # Map item names to filenames
        mapping = {
            "sword": "sword_base.png",
            "bow": "bow_base.png",
            # Add others as they become available
        }
        for item_name, filename in mapping.items():
            path = f"assets/sprites/{filename}"
            try:
                img = pygame.image.load(path).convert_alpha()
                # Scale to fit box
                img = pygame.transform.scale(img, (self.item_box_size - 10, self.item_box_size - 10))
                self.item_images[item_name] = img
            except:
                print(f"Erreur chargement image item: {path}")

    def draw(self, screen, player):
        # Health Bar
        health_rect = pygame.Rect(10, 10, self.health_bar_width, self.bar_height)
        current_health_width = int(player.health / player.max_health * self.health_bar_width)
        current_health_rect = pygame.Rect(10, 10, current_health_width, self.bar_height)
        
        pygame.draw.rect(screen, (60, 60, 60), health_rect)
        pygame.draw.rect(screen, (200, 0, 0), current_health_rect)
        pygame.draw.rect(screen, (255, 255, 255), health_rect, 2)

        # Mana Bar
        mana_rect = pygame.Rect(10, 35, self.mana_bar_width, self.bar_height)
        current_mana_width = int(player.mana / player.max_mana * self.mana_bar_width)
        current_mana_rect = pygame.Rect(10, 35, current_mana_width, self.bar_height)

        pygame.draw.rect(screen, (60, 60, 60), mana_rect)
        pygame.draw.rect(screen, (0, 0, 200), current_mana_rect)
        pygame.draw.rect(screen, (255, 255, 255), mana_rect, 2)

        # Inventory (bottom left)
        # 5 slots
        for i in range(5):
            x = 10 + i * (self.item_box_size + 5)
            y = screen.get_height() - self.item_box_size - 10
            rect = pygame.Rect(x, y, self.item_box_size, self.item_box_size)
            
            # Color: Highlight if active
            bg_color = (100, 100, 100) if i == player.active_slot else (60, 60, 60)
            pygame.draw.rect(screen, bg_color, rect)
            
            border_color = (255, 255, 0) if i == player.active_slot else (255, 255, 255)
            pygame.draw.rect(screen, border_color, rect, 2)
            
            # Draw item if exists
            if i < len(player.inventory.items):
                item = player.inventory.items[i]
                if item.name in self.item_images:
                    img = self.item_images[item.name]
                    screen.blit(img, (x + 5, y + 5))
                else:
                    # Fallback to text if no image
                    text = self.font.render(item.name[:3], True, (255, 255, 255))
                    screen.blit(text, (x + 10, y + 15))

    def draw_minimap(self, screen, player, game_map):
        screen.blit(game_map.minimap_surface, game_map.minimap_rect)
        
        # Player dot
        # Ratio
        rx = player.rect.centerx / game_map.width
        ry = player.rect.centery / game_map.height
        
        mx = game_map.minimap_rect.x + rx * game_map.minimap_rect.width
        my = game_map.minimap_rect.y + ry * game_map.minimap_rect.height
        
        pygame.draw.circle(screen, (255, 0, 0), (int(mx), int(my)), 3)

    def draw_death_message(self, screen):
        # Overlay black semi-transparent?
        overlay = pygame.Surface((screen.get_width(), screen.get_height()), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        screen.blit(overlay, (0,0))

        text = self.font.render("good job you died :)", True, (255, 255, 255))
        rect = text.get_rect(center=(screen.get_width() // 2, screen.get_height() // 2))
        screen.blit(text, rect)
