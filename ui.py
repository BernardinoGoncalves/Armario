import pygame

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (50, 50, 50)
LIGHT_GRAY = (100, 100, 100)
GREEN = (39, 174, 96)
RED = (192, 57, 43)
BLUE = (41, 128, 185)
GOLD = (241, 196, 15)
DARK_PURPLE = (44, 62, 80)

class Button:
    def __init__(self, x, y, width, height, text, font, bg_color=BLUE, hover_color=LIGHT_GRAY, text_color=WHITE, number=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.font = font
        self.bg_color = bg_color
        self.base_color = bg_color
        self.hover_color = hover_color
        self.text_color = text_color
        self.is_hovered = False
        self.number = number

    def draw(self, surface):
        color = self.hover_color if self.is_hovered else self.bg_color
        pygame.draw.rect(surface, color, self.rect, border_radius=12)
        pygame.draw.rect(surface, WHITE, self.rect, 2, border_radius=12) # Border

        # Draw Number if exists
        if self.number is not None:
            num_surf = self.font.render(f"{self.number}", True, GOLD) # Use GOLD for number
            num_rect = num_surf.get_rect(midleft=(self.rect.x + 20, self.rect.centery))
            surface.blit(num_surf, num_rect)
            
            # Draw Text offset
            text_surf = self.font.render(self.text, True, self.text_color)
            text_rect = text_surf.get_rect(center=(self.rect.centerx + 15, self.rect.centery)) # Slight offset
            surface.blit(text_surf, text_rect)
        else:
            text_surf = self.font.render(self.text, True, self.text_color)
            text_rect = text_surf.get_rect(center=self.rect.center)
            surface.blit(text_surf, text_rect)

    def check_hover(self, mouse_pos):
        self.is_hovered = self.rect.collidepoint(mouse_pos)

    def is_clicked(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.is_hovered:
                return True
        return False

class TimerBar:
    def __init__(self, x, y, width, height, total_time):
        self.rect = pygame.Rect(x, y, width, height)
        self.total_time = total_time
        self.current_time = total_time
        
    def update(self, dt):
        self.current_time -= dt
        if self.current_time < 0:
            self.current_time = 0
            
    def draw(self, surface):
        # Background bar
        pygame.draw.rect(surface, GRAY, self.rect, border_radius=5)
        
        # Foreground bar
        ratio = self.current_time / self.total_time if self.total_time > 0 else 0
        fill_width = int(self.rect.width * ratio)
        fill_rect = pygame.Rect(self.rect.x, self.rect.y, fill_width, self.rect.height)
        
        color = GREEN
        if ratio < 0.5: color = GOLD
        if ratio < 0.2: color = RED
        
        pygame.draw.rect(surface, color, fill_rect, border_radius=5)

    def is_time_up(self):
        return self.current_time <= 0

def draw_text_centered(surface, text, font, color, center_pos):
    text_surf = font.render(text, True, color)
    text_rect = text_surf.get_rect(center=center_pos)
    surface.blit(text_surf, text_rect)

def draw_multiline_text(surface, text, font, color, rect):
    words = text.split(' ')
    lines = []
    current_line = []
    
    # Simple word wrap
    for word in words:
        current_line.append(word)
        test_surf = font.render(' '.join(current_line), True, color)
        if test_surf.get_width() > rect.width:
            current_line.pop()
            lines.append(' '.join(current_line))
            current_line = [word]
    lines.append(' '.join(current_line))
    
    y = rect.y
    for line in lines:
        text_surf = font.render(line, True, color)
        text_rect = text_surf.get_rect(center=(rect.centerx, y + text_surf.get_height()/2))
        surface.blit(text_surf, text_rect)
        y += font.get_height()
