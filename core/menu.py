import pygame
import os
import json

class Menu:
    def __init__(self, screen):
        self.screen = screen
        self.font = pygame.font.Font(None, 48)
        self.small_font = pygame.font.Font(None, 32)
        self.username = ""
        self.active_input = True
        
        self.new_game_rect = pygame.Rect(300, 300, 200, 50)
        self.continue_rect = pygame.Rect(300, 380, 200, 50)
        
        self.error_msg = ""

    def run(self):
        while True:
            self.screen.fill((30, 30, 30))
            
            # Title
            title = self.font.render("MY RPG ADVENTURE", True, (255, 255, 255))
            self.screen.blit(title, (400 - title.get_width() // 2, 80))

            # Username Input
            prompt = self.small_font.render("Enter Username:", True, (200, 200, 200))
            self.screen.blit(prompt, (400 - prompt.get_width() // 2, 200))
            
            # Input Box
            input_box = pygame.Rect(250, 230, 300, 40)
            pygame.draw.rect(self.screen, (255, 255, 255), input_box, 2)
            user_surface = self.small_font.render(self.username + "|", True, (255, 255, 255))
            self.screen.blit(user_surface, (input_box.x + 5, input_box.y + 10))

            # Buttons
            pygame.draw.rect(self.screen, (50, 150, 50), self.new_game_rect)
            new_text = self.small_font.render("New Game", True, (255, 255, 255))
            self.screen.blit(new_text, (self.new_game_rect.centerx - new_text.get_width() // 2, self.new_game_rect.centery - 10))

            pygame.draw.rect(self.screen, (50, 50, 150), self.continue_rect)
            cont_text = self.small_font.render("Continue", True, (255, 255, 255))
            self.screen.blit(cont_text, (self.continue_rect.centerx - cont_text.get_width() // 2, self.continue_rect.centery - 10))

            if self.error_msg:
                error = self.small_font.render(self.error_msg, True, (255, 100, 100))
                self.screen.blit(error, (400 - error.get_width() // 2, 450))

            pygame.display.flip()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    import sys; sys.exit()
                
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_BACKSPACE:
                        self.username = self.username[:-1]
                    else:
                        if len(self.username) < 15 and event.unicode.isalnum():
                            self.username += event.unicode
                
                if event.type == pygame.MOUSEBUTTONDOWN:
                    allowed_accounts = ["louis", "jimin"]
                    user = self.username.lower().strip()

                    if self.new_game_rect.collidepoint(event.pos):
                        if user in allowed_accounts:
                            return user, "new"
                        else:
                            self.error_msg = "Compte non autorisé"
                    
                    if self.continue_rect.collidepoint(event.pos):
                        if user in allowed_accounts:
                            save_path = f"assets/saves/{user}.json"
                            if os.path.exists(save_path):
                                return user, "continue"
                            else:
                                self.error_msg = "Aucune sauvegarde pour ce compte"
                        else:
                            self.error_msg = "Compte non autorisé"
