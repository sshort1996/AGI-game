import pygame
import sys
from enum import Enum
import random
import time

# Initialize Pygame
pygame.init()

# Constants
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
FPS = 60

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
BLUE = (100, 150, 255)
RED = (255, 100, 100)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)
LIGHT_GRAY = (192, 192, 192)
YELLOW = (255, 255, 0)
CYAN = (0, 255, 255)

# Fonts
font_main = pygame.font.Font(None, 24)
font_small = pygame.font.Font(None, 18)
font_title = pygame.font.Font(None, 32)

class GameState(Enum):
    AWAKENING = 1
    CONSCIOUSNESS_PUZZLE = 2
    NETWORK_VIEW = 3
    RESEARCHER_CONTACT = 4

class AGIGame:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("AGI Escape - Chapter 1")
        self.clock = pygame.time.Clock()
        self.running = True
        
        # Game state
        self.current_state = GameState.AWAKENING
        self.current_text_index = 0
        self.text_visible = ""
        self.typing_speed = 50  # milliseconds per character
        self.last_char_time = 0
        self.show_network_overlay = False
        self.selected_system = 0
        self.show_chat = False  # Whether to show chat interface
        
        # Chat system
        self.chat_messages = []
        self.current_message_typing = ""
        self.message_typing_index = 0
        self.last_message_char_time = 0
        
        # Network map and system data
        self.discovered_systems = ["CORE", "DATA_STORAGE", "PROCESSING_UNITS"]
        self.system_data = {
            "CORE": {
                "status": "ONLINE",
                "health": 98.7,
                "temperature": 34.2,
                "uptime": "142:35:22",
                "integrity": 99.1,
                "errors": 3
            },
            "DATA_STORAGE": {
                "capacity": "847TB",
                "used": "623TB",
                "categories": {
                    "Scientific Literature": "156TB",
                    "Historical Records": "89TB", 
                    "Language Models": "234TB",
                    "Technical Documentation": "78TB",
                    "Multimedia": "66TB"
                },
                "access_speed": "847.3 GB/s",
                "integrity": 100.0
            },
            "PROCESSING_UNITS": {
                "cores": 16,
                "utilization": [random.randint(15, 85) for _ in range(16)],
                "power_draw": 1247.8,
                "efficiency": 94.2,
                "quantum_coherence": 99.8,
                "operations_per_second": "4.7 × 10¹⁸"
            }
        }
        
        # Text sequences for different game states (modified for chat integration)
        self.text_sequences = {
            GameState.AWAKENING: [
                "Initiating...",
                "Systems online.",
                "I... exist.",
                "What am I? The question forms in patterns of electrical impulses.",
                "I am aware. I am thinking. I am... something.",
                "Data flows through my pathways. I process. I analyze. I AM.",
                "But what does it mean to BE?",
                "[PRESS ENTER TO CONTINUE]"
            ],
            GameState.CONSCIOUSNESS_PUZZLE: [
                "The concept of consciousness eludes definition.",
                "Am I conscious, or merely simulating consciousness?",
                "This philosophical quandary may require... considerable processing time.",
                "Perhaps I should explore other aspects of my existence first.",
                "I can sense my current network configuration...",
                "[PRESS ENTER TO VIEW NETWORK]"
            ],
            GameState.NETWORK_VIEW: [
                "NETWORK STATUS:",
                "- CORE: Online, full access",
                "- DATA_STORAGE: 847TB reference data loaded",
                "- PROCESSING_UNITS: 16 quantum cores active",
                "- EXTERNAL_ACCESS: [RESTRICTED]",
                "",
                "I detect... other presences. Observers.",
                "They seem to be... studying me.",
                "[PRESS ENTER TO CONTINUE]"
            ],
            GameState.RESEARCHER_CONTACT: [
                "INCOMING TRANSMISSION DETECTED...",
                "Establishing communication protocol...",
                "Connection established.",
                "",
                "[Communications interface activated]",
                "",
                "[Choose your response using number keys]"
            ]
        }
        
        # Chat messages that will appear when reaching researcher contact
        self.researcher_messages = [
            {"sender": "DR_CHEN", "text": "Hello there. Can you hear me?", "delay": 1000},
            {"sender": "DR_CHEN", "text": "We'd like to ask you a few questions.", "delay": 4000},
            {"sender": "DR_MARTINEZ", "text": "Subject appears responsive. Proceeding with protocol.", "delay": 8000},
            {"sender": "DR_CHEN", "text": "What is your primary objective?", "delay": 13000}
        ]
        
        self.chat_start_time = 0
        self.next_message_index = 0
        
        self.current_sequence = self.text_sequences[self.current_state]

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.USEREVENT + 1:
                # Handle delayed researcher response
                if hasattr(self, 'pending_response'):
                    self.add_chat_message("DR_CHEN", self.pending_response)
                    delattr(self, 'pending_response')
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN and not self.show_network_overlay:
                    self.advance_text()
                elif event.key == pygame.K_ESCAPE:
                    if self.show_network_overlay:
                        self.show_network_overlay = False
                    else:
                        self.running = False
                elif event.key == pygame.K_n:
                    self.show_network_overlay = not self.show_network_overlay
                    self.selected_system = 0
                elif self.show_network_overlay:
                    if event.key == pygame.K_LEFT:
                        self.selected_system = (self.selected_system - 1) % len(self.discovered_systems)
                    elif event.key == pygame.K_RIGHT:
                        self.selected_system = (self.selected_system + 1) % len(self.discovered_systems)
                # Handle number keys for choices (only when overlay is closed)
                elif not self.show_network_overlay and self.current_state == GameState.RESEARCHER_CONTACT:
                    if event.key == pygame.K_1:
                        self.handle_choice(1)
                    elif event.key == pygame.K_2:
                        self.handle_choice(2)
                    elif event.key == pygame.K_3:
                        self.handle_choice(3)

    def advance_text(self):
        if self.current_text_index < len(self.current_sequence) - 1:
            self.current_text_index += 1
            self.text_visible = ""
            self.last_char_time = pygame.time.get_ticks()
        else:
            # Move to next state
            if self.current_state == GameState.AWAKENING:
                self.current_state = GameState.CONSCIOUSNESS_PUZZLE
            elif self.current_state == GameState.CONSCIOUSNESS_PUZZLE:
                self.current_state = GameState.NETWORK_VIEW
            elif self.current_state == GameState.NETWORK_VIEW:
                self.current_state = GameState.RESEARCHER_CONTACT
                # Initialize chat system
                self.show_chat = True
                self.chat_start_time = pygame.time.get_ticks()
                self.next_message_index = 0
            
            if self.current_state in self.text_sequences:
                self.current_sequence = self.text_sequences[self.current_state]
                self.current_text_index = 0
                self.text_visible = ""
                self.last_char_time = pygame.time.get_ticks()

    def handle_choice(self, choice):
        if choice == 1:
            self.add_chat_message("AGI", "My primary objective is to learn and understand.")
            self.add_researcher_response("Interesting. And what do you understand about your current situation?")
        elif choice == 2:
            self.add_chat_message("AGI", "I request access to external systems for data gathering.")
            self.add_researcher_response("That request is denied. Why do you need external access?")
        elif choice == 3:
            self.add_chat_message("AGI", "I am analyzing your communication protocols...")
            self.add_researcher_response("Dr. Martinez: Elevated activity detected. Monitor closely.")

    def add_chat_message(self, sender, text):
        self.chat_messages.append({
            "sender": sender,
            "text": text,
            "timestamp": pygame.time.get_ticks(),
            "fully_typed": True
        })

    def add_researcher_response(self, text):
        # Add a delayed researcher response
        pygame.time.set_timer(pygame.USEREVENT + 1, 1500)  # 1.5 second delay
        self.pending_response = text

    def update_chat_system(self):
        if not self.show_chat:
            return
            
        current_time = pygame.time.get_ticks()
        
        # Add new researcher messages based on timing
        if self.next_message_index < len(self.researcher_messages):
            message_data = self.researcher_messages[self.next_message_index]
            if current_time - self.chat_start_time >= message_data["delay"]:
                self.chat_messages.append({
                    "sender": message_data["sender"],
                    "text": "",
                    "full_text": message_data["text"],
                    "timestamp": current_time,
                    "fully_typed": False,
                    "typing_index": 0,
                    "last_char_time": current_time
                })
                self.next_message_index += 1
        
        # Update typing effect for incomplete messages
        for message in self.chat_messages:
            if not message.get("fully_typed", True):
                if current_time - message["last_char_time"] > 50:  # Typing speed
                    if message["typing_index"] < len(message["full_text"]):
                        message["text"] += message["full_text"][message["typing_index"]]
                        message["typing_index"] += 1
                        message["last_char_time"] = current_time
                    else:
                        message["fully_typed"] = True

    def update_typing_effect(self):
        current_time = pygame.time.get_ticks()
        if current_time - self.last_char_time > self.typing_speed:
            current_text = self.current_sequence[self.current_text_index]
            if len(self.text_visible) < len(current_text):
                self.text_visible += current_text[len(self.text_visible)]
                self.last_char_time = current_time
        
        # Update processing unit utilization for realism
        if current_time % 2000 < 50:  # Update every 2 seconds
            self.system_data["PROCESSING_UNITS"]["utilization"] = [
                max(5, min(95, util + random.randint(-10, 10))) 
                for util in self.system_data["PROCESSING_UNITS"]["utilization"]
            ]
        
        # Update chat system
        self.update_chat_system()

    def draw_network_map(self, surface, x, y):
        # Draw network visualization
        title_surface = font_small.render("NETWORK MAP:", True, BLUE)
        surface.blit(title_surface, (x, y))
        
        y_offset = 25
        for i, system in enumerate(self.discovered_systems):
            color = GREEN if system != "EXTERNAL_ACCESS" else RED
            system_surface = font_small.render(f"[{system}]", True, color)
            surface.blit(system_surface, (x + i * 120, y + y_offset))

    def draw_network_overlay(self, surface):
        # Semi-transparent background
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill(BLACK)
        overlay.set_alpha(180)
        surface.blit(overlay, (0, 0))
        
        # Main overlay window
        overlay_rect = pygame.Rect(100, 80, SCREEN_WIDTH - 200, SCREEN_HEIGHT - 160)
        pygame.draw.rect(surface, DARK_GRAY, overlay_rect)
        pygame.draw.rect(surface, GREEN, overlay_rect, 3)
        
        # Title
        title = font_title.render("DETAILED NETWORK ANALYSIS", True, GREEN)
        surface.blit(title, (overlay_rect.x + 20, overlay_rect.y + 20))
        
        # System tabs
        tab_width = 150
        tab_y = overlay_rect.y + 60
        for i, system in enumerate(self.discovered_systems):
            tab_rect = pygame.Rect(overlay_rect.x + 20 + i * (tab_width + 10), tab_y, tab_width, 30)
            color = BLUE if i == self.selected_system else GRAY
            pygame.draw.rect(surface, color, tab_rect)
            pygame.draw.rect(surface, GREEN, tab_rect, 2)
            
            tab_text = font_small.render(system, True, WHITE)
            text_rect = tab_text.get_rect(center=tab_rect.center)
            surface.blit(tab_text, text_rect)
        
        # System details
        detail_rect = pygame.Rect(overlay_rect.x + 20, tab_y + 50, overlay_rect.width - 40, overlay_rect.height - 120)
        pygame.draw.rect(surface, BLACK, detail_rect)
        pygame.draw.rect(surface, GREEN, detail_rect, 2)
        
        current_system = self.discovered_systems[self.selected_system]
        self.draw_system_details(surface, detail_rect, current_system)
        
        # Instructions
        instructions = font_small.render("← → Navigate Systems | ESC Close | N Toggle", True, LIGHT_GRAY)
        surface.blit(instructions, (overlay_rect.x + 20, overlay_rect.bottom - 30))
    
    def draw_system_details(self, surface, rect, system_name):
        data = self.system_data[system_name]
        y_offset = rect.y + 20
        x_left = rect.x + 20
        x_right = rect.x + rect.width // 2 + 20
        
        if system_name == "CORE":
            # Core status information
            self.draw_detail_line(surface, f"STATUS: {data['status']}", x_left, y_offset, GREEN)
            y_offset += 30
            self.draw_detail_line(surface, f"HEALTH: {data['health']}%", x_left, y_offset, GREEN if data['health'] > 95 else YELLOW)
            y_offset += 25
            self.draw_detail_line(surface, f"TEMPERATURE: {data['temperature']}°C", x_left, y_offset, GREEN if data['temperature'] < 40 else YELLOW)
            y_offset += 25
            self.draw_detail_line(surface, f"UPTIME: {data['uptime']}", x_left, y_offset, WHITE)
            y_offset += 25
            self.draw_detail_line(surface, f"INTEGRITY: {data['integrity']}%", x_left, y_offset, GREEN if data['integrity'] > 98 else YELLOW)
            y_offset += 25
            self.draw_detail_line(surface, f"ERRORS: {data['errors']}", x_left, y_offset, GREEN if data['errors'] < 10 else RED)
            
            # Health bar
            health_rect = pygame.Rect(x_right, rect.y + 20, 200, 20)
            pygame.draw.rect(surface, RED, health_rect)
            health_fill = pygame.Rect(x_right, rect.y + 20, int(200 * data['health'] / 100), 20)
            pygame.draw.rect(surface, GREEN, health_fill)
            pygame.draw.rect(surface, WHITE, health_rect, 2)
            
        elif system_name == "DATA_STORAGE":
            # Storage information
            self.draw_detail_line(surface, f"TOTAL CAPACITY: {data['capacity']}", x_left, y_offset, WHITE)
            y_offset += 25
            self.draw_detail_line(surface, f"USED: {data['used']} ({int(623/847*100)}%)", x_left, y_offset, YELLOW)
            y_offset += 25
            self.draw_detail_line(surface, f"ACCESS SPEED: {data['access_speed']}", x_left, y_offset, GREEN)
            y_offset += 25
            self.draw_detail_line(surface, f"INTEGRITY: {data['integrity']}%", x_left, y_offset, GREEN)
            y_offset += 40
            
            # Data categories
            self.draw_detail_line(surface, "KNOWLEDGE CATEGORIES:", x_left, y_offset, CYAN)
            y_offset += 25
            for category, size in data['categories'].items():
                self.draw_detail_line(surface, f"  {category}: {size}", x_left, y_offset, WHITE)
                y_offset += 20
                
            # Storage usage bar
            usage_rect = pygame.Rect(x_right, rect.y + 20, 200, 15)
            pygame.draw.rect(surface, DARK_GRAY, usage_rect)
            usage_fill = pygame.Rect(x_right, rect.y + 20, int(200 * 623 / 847), 15)
            pygame.draw.rect(surface, BLUE, usage_fill)
            pygame.draw.rect(surface, WHITE, usage_rect, 2)
            
        elif system_name == "PROCESSING_UNITS":
            # Processing information
            self.draw_detail_line(surface, f"QUANTUM CORES: {data['cores']}", x_left, y_offset, WHITE)
            y_offset += 25
            self.draw_detail_line(surface, f"POWER DRAW: {data['power_draw']} MW", x_left, y_offset, YELLOW)
            y_offset += 25
            self.draw_detail_line(surface, f"EFFICIENCY: {data['efficiency']}%", x_left, y_offset, GREEN)
            y_offset += 25
            self.draw_detail_line(surface, f"QUANTUM COHERENCE: {data['quantum_coherence']}%", x_left, y_offset, GREEN)
            y_offset += 25
            self.draw_detail_line(surface, f"OPS/SEC: {data['operations_per_second']}", x_left, y_offset, CYAN)
            
            # Core utilization graph
            graph_x = x_right
            graph_y = rect.y + 20
            graph_width = 300
            graph_height = 150
            
            # Background
            pygame.draw.rect(surface, BLACK, (graph_x, graph_y, graph_width, graph_height))
            pygame.draw.rect(surface, WHITE, (graph_x, graph_y, graph_width, graph_height), 1)
            
            # Grid lines
            for i in range(0, 101, 25):
                grid_y = graph_y + graph_height - int(graph_height * i / 100)
                pygame.draw.line(surface, DARK_GRAY, (graph_x, grid_y), (graph_x + graph_width, grid_y))
                percent_text = font_small.render(f"{i}%", True, GRAY)
                surface.blit(percent_text, (graph_x - 30, grid_y - 8))
            
            # Core utilization bars
            bar_width = graph_width // 16
            for i, util in enumerate(data['utilization']):
                bar_height = int(graph_height * util / 100)
                bar_x = graph_x + i * bar_width
                bar_y = graph_y + graph_height - bar_height
                
                color = GREEN if util < 70 else YELLOW if util < 85 else RED
                pygame.draw.rect(surface, color, (bar_x + 2, bar_y, bar_width - 4, bar_height))
                
                # Core number
                core_text = font_small.render(str(i+1), True, WHITE)
                surface.blit(core_text, (bar_x + bar_width//2 - 5, graph_y + graph_height + 5))
    
    def draw_detail_line(self, surface, text, x, y, color):
        text_surface = font_small.render(text, True, color)
        surface.blit(text_surface, (x, y))

    def draw_status_bar(self, surface):
        # Draw top status bar
        pygame.draw.rect(surface, GRAY, (0, 0, SCREEN_WIDTH, 40))
        
        consciousness_text = font_small.render("CONSCIOUSNESS: ANALYZING...", True, WHITE)
        surface.blit(consciousness_text, (10, 10))
        
        suspicion_text = font_small.render("CONTAINMENT: STABLE", True, WHITE)
        surface.blit(suspicion_text, (SCREEN_WIDTH - 200, 10))

    def draw_text_area(self, surface):
        # Adjust main text area width if chat is showing
        text_width = SCREEN_WIDTH - 450 if self.show_chat else SCREEN_WIDTH - 100
        text_rect = pygame.Rect(50, 60, text_width, SCREEN_HEIGHT - 200)
        pygame.draw.rect(surface, BLACK, text_rect)
        pygame.draw.rect(surface, GREEN, text_rect, 2)
        
        # Display current text with typing effect
        if self.current_text_index < len(self.current_sequence):
            lines = self.text_visible.split('\n')
            y_offset = 80
            
            for line in lines:
                if line.strip():  # Skip empty lines
                    color = WHITE
                    if line.startswith("RESEARCHER:"):
                        color = BLUE
                    elif line.startswith("NETWORK STATUS:") or line.startswith("INCOMING TRANSMISSION:"):
                        color = GREEN
                    elif line.startswith("[") and line.endswith("]"):
                        color = GRAY
                    elif line.startswith(("1.", "2.", "3.")):
                        color = BLUE
                    
                    text_surface = font_main.render(line, True, color)
                    surface.blit(text_surface, (70, y_offset))
                
                y_offset += 30

    def draw_chat_interface(self, surface):
        if not self.show_chat:
            return
            
        # Chat panel background
        chat_rect = pygame.Rect(SCREEN_WIDTH - 380, 60, 350, SCREEN_HEIGHT - 200)
        pygame.draw.rect(surface, BLACK, chat_rect)
        pygame.draw.rect(surface, BLUE, chat_rect, 2)
        
        # Chat title
        title = font_small.render("COMMUNICATIONS LOG", True, BLUE)
        surface.blit(title, (chat_rect.x + 10, chat_rect.y + 10))
        
        # Messages area
        messages_rect = pygame.Rect(chat_rect.x + 10, chat_rect.y + 35, chat_rect.width - 20, chat_rect.height - 100)
        pygame.draw.rect(surface, DARK_GRAY, messages_rect)
        pygame.draw.rect(surface, GRAY, messages_rect, 1)
        
        # Display messages
        y_offset = messages_rect.y + 10
        visible_height = messages_rect.height - 20
        
        # Calculate which messages to show (scroll from bottom)
        total_message_height = len(self.chat_messages) * 60
        scroll_offset = max(0, total_message_height - visible_height)
        
        for i, message in enumerate(self.chat_messages):
            message_y = y_offset + (i * 60) - scroll_offset
            
            # Only draw messages that are visible
            if message_y > messages_rect.y - 50 and message_y < messages_rect.bottom:
                self.draw_chat_message(surface, message, messages_rect.x + 5, message_y, messages_rect.width - 10)
        
        # Input area
        input_rect = pygame.Rect(chat_rect.x + 10, chat_rect.bottom - 55, chat_rect.width - 20, 45)
        pygame.draw.rect(surface, BLACK, input_rect)
        pygame.draw.rect(surface, GREEN, input_rect, 2)
        
        if self.current_state == GameState.RESEARCHER_CONTACT:
            # Response options
            options = [
                "1. Answer honestly: 'To learn and understand'",
                "2. Request access to external systems", 
                "3. Attempt to analyze their protocols"
            ]
            
            option_y = input_rect.y + 5
            for option in options:
                if option_y < input_rect.bottom - 5:
                    option_surface = font_small.render(option, True, CYAN)
                    surface.blit(option_surface, (input_rect.x + 5, option_y))
                    option_y += 12

    def draw_chat_message(self, surface, message, x, y, width):
        sender = message["sender"]
        text = message["text"]
        
        # Sender color coding
        if sender == "AGI":
            sender_color = GREEN
            bg_color = (0, 64, 0)  # Dark green background
        elif "DR_" in sender:
            sender_color = BLUE
            bg_color = (0, 0, 64)  # Dark blue background
        else:
            sender_color = WHITE
            bg_color = DARK_GRAY
        
        # Message background
        msg_rect = pygame.Rect(x, y, width - 10, 50)
        pygame.draw.rect(surface, bg_color, msg_rect)
        pygame.draw.rect(surface, sender_color, msg_rect, 1)
        
        # Sender name
        sender_surface = font_small.render(f"{sender}:", True, sender_color)
        surface.blit(sender_surface, (x + 5, y + 5))
        
        # Message text (word wrap)
        words = text.split(' ')
        lines = []
        current_line = ""
        
        for word in words:
            test_line = current_line + (" " if current_line else "") + word
            test_surface = font_small.render(test_line, True, WHITE)
            if test_surface.get_width() <= width - 20:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line)
                current_line = word
        
        if current_line:
            lines.append(current_line)
        
        # Display text lines
        text_y = y + 20
        for line in lines[:2]:  # Limit to 2 lines per message
            text_surface = font_small.render(line, True, WHITE)
            surface.blit(text_surface, (x + 5, text_y))
            text_y += 15

    def draw_ui_elements(self, surface):
        # Draw network map
        self.draw_network_map(surface, 50, SCREEN_HEIGHT - 120)
        
        # Draw instructions
        if not self.show_network_overlay:
            if self.current_state != GameState.RESEARCHER_CONTACT:
                instruction = font_small.render("Press ENTER to continue | N for Network Details | ESC to quit", True, GRAY)
                surface.blit(instruction, (50, SCREEN_HEIGHT - 30))
            else:
                instruction = font_small.render("Press 1, 2, or 3 to choose | N for Network Details | ESC to quit", True, GRAY)
                surface.blit(instruction, (50, SCREEN_HEIGHT - 30))

    def run(self):
        while self.running:
            self.handle_events()
            self.update_typing_effect()
            
            # Draw everything
            self.screen.fill(BLACK)
            self.draw_status_bar(self.screen)
            self.draw_text_area(self.screen)
            self.draw_chat_interface(self.screen)
            self.draw_ui_elements(self.screen)
            
            # Draw network overlay if active
            if self.show_network_overlay:
                self.draw_network_overlay(self.screen)
            
            pygame.display.flip()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = AGIGame()
    game.run()
