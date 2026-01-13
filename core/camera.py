import pygame

class Camera:
    def __init__(self, width, height):
        self.camera = pygame.Rect(0, 0, width, height)
        self.width = width
        self.height = height

    def apply(self, entity):
        return entity.rect.move(self.camera.topleft)

    def apply_rect(self, rect):
        return rect.move(self.camera.topleft)

    def update(self, target):
        x = -target.rect.centerx + int(800 / 2)
        y = -target.rect.centery + int(600 / 2)

        # Limit scrolling to map size
        x = min(0, max(x, -(self.width - 800)))
        y = min(0, max(y, -(self.height - 600)))

        self.camera = pygame.Rect(x, y, self.width, self.height)
