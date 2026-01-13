import pygame

class Chest(pygame.sprite.Sprite):
    def __init__(self, x, y, content_item):
        super().__init__()
        self.image = pygame.Surface((32, 32))
        self.image.fill((139, 69, 19)) # Brown
        self.rect = self.image.get_rect(center=(x, y))
        self.content = content_item
        self.is_open = False

    def open(self):
        if not self.is_open:
            self.is_open = True
            self.image.fill((200, 200, 200)) # Grey when open
            return self.content
        return None
