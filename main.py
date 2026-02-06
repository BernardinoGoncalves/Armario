import pygame
import sys
from game import Game

def main():
    # Initialize Pygame
    pygame.init()
    
    # Virtual Resolution (Logical Size)
    VIRTUAL_WIDTH, VIRTUAL_HEIGHT = 1280, 720
    virtual_surface = pygame.Surface((VIRTUAL_WIDTH, VIRTUAL_HEIGHT))
    
    # Initial Video Mode (Fullscreen by default)
    # We use pygame.display.Info() to get current screen resolution if needed, 
    # but set_mode with FULLSCREEN usually handles native resolution.
    screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    pygame.display.set_caption("Quiz Inova Tec Log")
    
    is_fullscreen = True
    
    # Clock
    clock = pygame.time.Clock()
    
    # Game Instance
    game = Game(virtual_surface) # Pass virtual surface so game knows its logical size
    
    # Main Loop
    running = True
    while running:
        dt = clock.tick(60) / 1000.0 # Delta time in seconds
        
        # Current Screen Info
        current_w, current_h = screen.get_width(), screen.get_height()
        
        # Calculate Scale
        scale_w = current_w / VIRTUAL_WIDTH
        scale_h = current_h / VIRTUAL_HEIGHT
        scale = min(scale_w, scale_h)
        
        new_w = int(VIRTUAL_WIDTH * scale)
        new_h = int(VIRTUAL_HEIGHT * scale)
        
        offset_x = (current_w - new_w) // 2
        offset_y = (current_h - new_h) // 2
        
        # Input Handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_F11:
                    is_fullscreen = not is_fullscreen
                    if is_fullscreen:
                        screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
                    else:
                        screen = pygame.display.set_mode((VIRTUAL_WIDTH, VIRTUAL_HEIGHT))

            # Transform Mouse Coordinates for Game Input
            # We map Real Screen Mouse -> Virtual Screen Mouse
            real_mouse_pos = pygame.mouse.get_pos()
            virtual_mouse_x = int((real_mouse_pos[0] - offset_x) / scale)
            virtual_mouse_y = int((real_mouse_pos[1] - offset_y) / scale)
            virtual_mouse_pos = (virtual_mouse_x, virtual_mouse_y)
            
            game.handle_input(event, virtual_mouse_pos)
            
        game.update(dt)
        
        # Draw everything to the virtual surface
        game.draw(virtual_surface)
        
        # Draw to Real Screen with Scaling
        screen.fill((0, 0, 0)) # Clean black bars
        
        scaled_surface = pygame.transform.scale(virtual_surface, (new_w, new_h))
        screen.blit(scaled_surface, (offset_x, offset_y))
        
        pygame.display.flip()
        
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
