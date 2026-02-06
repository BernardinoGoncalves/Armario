import pygame
import sys
import json
import os
try:
    import serial
except ImportError:
    serial = None
from question_manager import QuestionManager
from ui import *

class Game:
    def __init__(self, screen):
        self.screen = screen
        self.width = screen.get_width()
        self.height = screen.get_height()
        
        # Load Config
        self.config = self.load_config()
        self.time_limit = self.config.get("time_per_question", 15)
        
        # Serial Setup
        self.serial_conn = None
        if self.config.get("use_serial", False):
            self.init_serial()
            
        # Load Questions
        self.qm = QuestionManager(filepath=None) # Start empty
        self.available_themes = []
        self.scan_themes()
        
        # Fonts
        self.font_large = pygame.font.Font(None, 74)
        self.font_medium = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 36)
        
        # Game State
        self.state = "MENU" # MENU, THEME_SELECTION, PLAYING, FEEDBACK, GAMEOVER
        self.score = 0
        self.timer = TimerBar(50, 80, self.width - 100, 20, self.time_limit)
        
        # UI Elements
        self.start_button = Button(self.width//2 - 100, self.height//2, 200, 60, "Começar", self.font_medium)
        self.restart_button = Button(self.width//2 - 100, self.height//2 + 50, 200, 60, "Jogar Novamente", self.font_medium)
        
        self.option_buttons = []
        self.create_option_buttons()
        
        self.feedback_timer = 0
        self.feedback_duration = 2.0 # Seconds to show feedback
        self.feedback_message = ""
        self.feedback_color = BLACK

    def load_config(self):
        try:
            with open('config.json', 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            return {}

    def scan_themes(self):
        import os
        self.available_themes = []
        themes_dir = 'themes'
        if os.path.exists(themes_dir):
            for f in os.listdir(themes_dir):
                if f.endswith('.json'):
                    self.available_themes.append(f)
        self.available_themes.sort()

    def load_theme(self, index):
        if 0 <= index < len(self.available_themes):
            theme_file = self.available_themes[index]
            self.qm.load_file(os.path.join('themes', theme_file))
            self.state = "PLAYING"
            self.load_new_question()

    def init_serial(self):
        if serial is None:
            print("Serial module not found. Please install pyserial.")
            return

        port = self.config.get("serial_port", "COM6")
        baud = self.config.get("baud_rate", 9600)
        try:
            self.serial_conn = serial.Serial(port, baud, timeout=0.1)
            print(f"Connected to serial port {port}")
        except serial.SerialException as e:
            print(f"Error connecting to serial port: {e}")

    def create_option_buttons(self):
        self.option_buttons = []
        start_y = 250
        gap = 80
        for i in range(4):
            # Pass number to button
            btn = Button(100, start_y + i*gap, self.width - 200, 60, "", self.font_small, bg_color=DARK_PURPLE, number=i+1)
            self.option_buttons.append(btn)

    def reset_game(self):
        self.score = 0
        self.scan_themes()
        if not self.available_themes:
            print("No themes found!")
            return
        self.state = "THEME_SELECTION"

    def load_new_question(self):
        self.timer.current_time = self.time_limit # Reset timer from config
        self.timer.total_time = self.time_limit
        q = self.qm.get_current_question()
        if q:
            # Update buttons text
            for i, opt in enumerate(q['options']):
                if i < len(self.option_buttons):
                    self.option_buttons[i].text = opt
                    self.option_buttons[i].bg_color = DARK_PURPLE # Reset color
        else:
            self.state = "GAMEOVER"

    def check_serial(self):
        if self.serial_conn and self.serial_conn.is_open:
            if self.serial_conn.in_waiting > 0:
                try:
                    line = self.serial_conn.read().decode('utf-8').strip()
                    
                    if self.state == "PLAYING":
                        if line in ['1', '2', '3', '4']:
                            idx = int(line) - 1
                            self.check_answer(idx)
                            
                    elif self.state == "THEME_SELECTION":
                        if line.isdigit() and int(line) > 0:
                            idx = int(line) - 1
                            self.load_theme(idx)

                    elif self.state == "LOCKER_SELECTION":
                        if line in ['1', '2', '3', '4', '5', '6']:
                            # Send corresponding letter back
                            # 1->A, 2->B, ...
                            mapping = ['A', 'B', 'C', 'D', 'E', 'F']
                            idx = int(line) - 1
                            char_to_send = mapping[idx]
                            
                            self.serial_conn.write(char_to_send.encode('utf-8'))
                            print(f"Received {line}, sent {char_to_send}")
                            
                            self.state = "GAMEOVER"
                            
                    elif self.state == "MENU" and line == '*': 
                         self.reset_game()
                    elif self.state == "GAMEOVER" and line == '*':
                         self.state = "MENU"
                         
                except Exception as e:
                    print(f"Serial read error: {e}")

    def handle_input(self, event, mouse_pos=None):
        if mouse_pos is None:
            mouse_pos = pygame.mouse.get_pos()
        
        if self.state == "MENU":
            self.start_button.check_hover(mouse_pos)
            if self.start_button.is_clicked(event):
                self.reset_game()
        
        elif self.state == "THEME_SELECTION":
            # Keyboard selection for testing
            if event.type == pygame.KEYDOWN:
                 if event.unicode.isdigit() and event.unicode != '0':
                     idx = int(event.unicode) - 1
                     self.load_theme(idx)
                
        elif self.state == "PLAYING":
            # Mouse Input
            for idx, btn in enumerate(self.option_buttons):
                btn.check_hover(mouse_pos)
                if btn.is_clicked(event):
                    self.check_answer(idx)
            
            # Keyboard Input
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1 or event.key == pygame.K_KP1:
                    self.check_answer(0)
                elif event.key == pygame.K_2 or event.key == pygame.K_KP2:
                    self.check_answer(1)
                elif event.key == pygame.K_3 or event.key == pygame.K_KP3:
                    self.check_answer(2)
                elif event.key == pygame.K_4 or event.key == pygame.K_KP4:
                    self.check_answer(3)

        elif self.state == "LOCKER_SELECTION":
            # Keyboard Input for Testing LOCKER_SELECTION without Serial
            if event.type == pygame.KEYDOWN:
                char_to_send = None
                if event.key == pygame.K_1 or event.key == pygame.K_KP1: char_to_send = 'A'
                elif event.key == pygame.K_2 or event.key == pygame.K_KP2: char_to_send = 'B'
                elif event.key == pygame.K_3 or event.key == pygame.K_KP3: char_to_send = 'C'
                elif event.key == pygame.K_4 or event.key == pygame.K_KP4: char_to_send = 'D'
                elif event.key == pygame.K_5 or event.key == pygame.K_KP5: char_to_send = 'E'
                elif event.key == pygame.K_6 or event.key == pygame.K_KP6: char_to_send = 'F'
                
                if char_to_send:
                    if self.serial_conn and self.serial_conn.is_open:
                        self.serial_conn.write(char_to_send.encode('utf-8'))
                        print(f"Keyboard Test: Sent {char_to_send}")
                    else:
                        print(f"Keyboard Test (No Serial): Simulated sending {char_to_send}")
                    
                    self.state = "GAMEOVER"
                    
        elif self.state == "GAMEOVER":
            self.restart_button.check_hover(mouse_pos)
            if self.restart_button.is_clicked(event):
                self.state = "MENU"

    def check_answer(self, selected_index):
        # Prevent out of bounds for keyboard input
        if selected_index >= len(self.qm.get_current_question()['options']):
            return

        is_correct = self.qm.check_answer(selected_index)
        correct_index = self.qm.get_current_question()['correct_index']
        
        if is_correct:
            self.score += 10
            self.feedback_message = "Correto!"
            self.feedback_color = GREEN
            self.option_buttons[selected_index].bg_color = GREEN
        else:
            self.feedback_message = "Errado! A resposta era: " + self.qm.get_current_question()['options'][correct_index]
            self.feedback_color = RED
            self.option_buttons[selected_index].bg_color = RED
            self.option_buttons[correct_index].bg_color = GREEN # Show correct one
            
        self.state = "FEEDBACK"
        self.feedback_timer = self.feedback_duration

    def update(self, dt):
        self.check_serial() # Check for serial input every frame

        if self.state == "PLAYING":
            self.timer.update(dt)
            if self.timer.is_time_up():
                # TIMEOUT = GAME OVER logic
                self.state = "GAMEOVER"
                
        elif self.state == "FEEDBACK":
            self.feedback_timer -= dt
            if self.feedback_timer <= 0:
                if self.qm.next_question():
                    self.load_new_question()
                    self.state = "PLAYING"
                else:
                    self.state = "LOCKER_SELECTION" # Completed all questions -> Go to Locker

    def draw(self, surface):
        surface.fill(DARK_PURPLE) # Background
        
        # Decorative Elements (Hogwarts Style)
        pygame.draw.rect(surface, GOLD, (0, 0, self.width, 10))
        pygame.draw.rect(surface, GOLD, (0, self.height-10, self.width, 10))
        
        # Serial Status Indicator
        status_color = RED
        if self.serial_conn and self.serial_conn.is_open:
            status_color = GREEN
        
        # Draw indicator (Top-Right corner)
        pygame.draw.circle(surface, status_color, (self.width - 30, 30), 10)
        pygame.draw.circle(surface, WHITE, (self.width - 30, 30), 10, 2) # Border
        
        if self.state == "MENU":
            # Branding from Config
            title = self.config.get("intro_title", "Quiz Inova Tec Log")
            subtitle = self.config.get("intro_subtitle", "Teste seus conhecimentos!")
            
            draw_text_centered(surface, title, self.font_large, GOLD, (self.width//2, 150))
            draw_text_centered(surface, subtitle, self.font_small, WHITE, (self.width//2, 220))
            self.start_button.draw(surface)
            
        elif self.state == "PLAYING" or self.state == "FEEDBACK":
            # Header
            draw_text_centered(surface, f"Pontos: {self.score}", self.font_small, GOLD, (self.width - 100, 40))
            draw_text_centered(surface, f"Questão: {self.qm.current_index + 1}/{self.qm.get_total_questions()}", self.font_small, WHITE, (100, 40))
            
            # Timer
            self.timer.draw(surface)
            
            # Question
            q = self.qm.get_current_question()
            if q:
                pygame.draw.rect(surface, BLACK, (50, 120, self.width-100, 100), border_radius=10)
                draw_multiline_text(surface, q['question'], self.font_medium, WHITE, pygame.Rect(60, 130, self.width-120, 80))
            
            # Options
            for btn in self.option_buttons:
                btn.draw(surface)
                
            # Feedback Overlay
            if self.state == "FEEDBACK":
                s = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
                s.fill((0, 0, 0, 150)) # Semi-transparent black
                surface.blit(s, (0,0))
                
                # Feedback Box
                pygame.draw.rect(surface, self.feedback_color, (self.width//2 - 300, self.height//2 - 100, 600, 200), border_radius=20)
                pygame.draw.rect(surface, WHITE, (self.width//2 - 300, self.height//2 - 100, 600, 200), 5, border_radius=20)
                
                draw_multiline_text(surface, self.feedback_message, self.font_medium, WHITE, pygame.Rect(self.width//2 - 280, self.height//2 - 80, 560, 160))

        elif self.state == "THEME_SELECTION":
            draw_text_centered(surface, "Selecione o Tema", self.font_large, GOLD, (self.width//2, 100))
            draw_text_centered(surface, "Pressione o número correspondente", self.font_small, LIGHT_GRAY, (self.width//2, 160))
            
            start_y = 220
            for i, theme_file in enumerate(self.available_themes):
                theme_name = theme_file.replace('.json', '').replace('_', ' ').title()
                rect = pygame.Rect(self.width//2 - 300, start_y + i*60, 600, 50)
                pygame.draw.rect(surface, DARK_PURPLE, rect, border_radius=8)
                pygame.draw.rect(surface, GOLD, rect, 2, border_radius=8)
                
                # Number
                draw_text_centered(surface, f"{i+1}.", self.font_medium, GOLD, (rect.x + 30, rect.centery))
                # Name
                draw_text_centered(surface, theme_name, self.font_medium, WHITE, rect.center)

        elif self.state == "LOCKER_SELECTION":
            draw_text_centered(surface, "Parabéns, você completou o Quiz!", self.font_medium, GOLD, (self.width//2, 150))
            draw_text_centered(surface, "Escolha um armário", self.font_large, WHITE, (self.width//2, 250))
            draw_text_centered(surface, "Pressione um número de 1 a 6", self.font_small, LIGHT_GRAY, (self.width//2, 320))
            
            # Draw visual boxes 1-6
            start_x = self.width//2 - 300 + 25
            for i in range(6):
                 rect = pygame.Rect(start_x + i*90, 400, 80, 80)
                 pygame.draw.rect(surface, DARK_PURPLE, rect, border_radius=10)
                 pygame.draw.rect(surface, GOLD, rect, 3, border_radius=10)
                 draw_text_centered(surface, str(i+1), self.font_medium, WHITE, rect.center)

        elif self.state == "GAMEOVER":
            draw_text_centered(surface, "Fim de Jogo!", self.font_large, GOLD, (self.width//2, 150))
            draw_text_centered(surface, f"Sua pontuação final: {self.score}", self.font_medium, WHITE, (self.width//2, 250))
            self.restart_button.draw(surface)

