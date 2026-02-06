import pygame
import sys
from game import Game

def main():
    # Initialize Pygame
    pygame.init()
    
    # Screen Settings
    WIDTH, HEIGHT = 1280, 720
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Quiz Inova Tec Log")
    
    # Clock
    clock = pygame.time.Clock()
    
    # Game Instance
    game = Game(screen)
    
    # Main Loop
    running = True
    while running:
        dt = clock.tick(60) / 1000.0 # Delta time in seconds
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            game.handle_input(event)
            
        game.update(dt)
        game.draw(screen)
        
        pygame.display.flip()
        
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
