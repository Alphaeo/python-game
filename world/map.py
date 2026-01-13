# world/map.py
import pygame
import pytmx

class Map:
    def __init__(self, filename):
        self.tmx_data = pytmx.load_pygame(filename)
        self.margin = 160 # Padding of 5 tiles (32px each)
        self.width = self.tmx_data.width * self.tmx_data.tilewidth + (self.margin * 2)
        self.height = self.tmx_data.height * self.tmx_data.tileheight + (self.margin * 2)
        
        # Extract transition objects (offset by margin)
        self.transitions = []
        for group in self.tmx_data.objectgroups:
            for obj in group:
                if obj.name == "transition" or group.name == "transition":
                    rect = pygame.Rect(obj.x + self.margin, obj.y + self.margin, obj.width, obj.height)
                    # Support for point objects (width/height 0)
                    if rect.width == 0: rect.width = 32
                    if rect.height == 0: rect.height = 32
                    self.transitions.append(rect)
                    print(f"Transition trouvée sur {filename}: {rect} (Layer: {group.name}, Obj: {obj.name})")
                
        self.make_minimap()

    def make_minimap(self):
        temp_surface = pygame.Surface((self.width, self.height))
        # Fill with a dark color for out-of-bounds
        temp_surface.fill((20, 20, 20))
        self.render(temp_surface, None) # None camera means no offset
        
        # Scale to 200px width
        scale = 200 / self.width
        new_size = (int(self.width * scale), int(self.height * scale))
        self.minimap_surface = pygame.transform.scale(temp_surface, new_size)
        self.minimap_rect = self.minimap_surface.get_rect(topright=(790, 10))

    def render(self, surface, camera):
        # Draw "border" or background for the whole map area
        # Only if we have a camera (actual gameplay) to avoid double filling minimap if needed
        # rect = pygame.Rect(0, 0, self.width, self.height)
        
        for layer in self.tmx_data.visible_layers:
            if hasattr(layer, "data"):
                for x, y, gid in layer:
                    tile = self.tmx_data.get_tile_image_by_gid(gid)
                    if tile:
                        # Calculate position with margin
                        pos_x = x * self.tmx_data.tilewidth + self.margin
                        pos_y = y * self.tmx_data.tileheight + self.margin
                        
                        if camera:
                             pos_x += camera.camera.x
                             pos_y += camera.camera.y
                        
                        # Optimization: Only draw if on screen
                        if -self.tmx_data.tilewidth < pos_x < surface.get_width() and -self.tmx_data.tileheight < pos_y < surface.get_height():
                            surface.blit(tile, (pos_x, pos_y))
