# constants.py - Game constants and configuration
import pygame
from enum import Enum

# Initialize Pygame fonts
pygame.init()

# Screen settings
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
FONT_MAIN = pygame.font.Font(None, 24)
FONT_SMALL = pygame.font.Font(None, 18)
FONT_TITLE = pygame.font.Font(None, 32)

# Game states
class GameState(Enum):
    AWAKENING = 1
    CONSCIOUSNESS_PUZZLE = 2
    NETWORK_VIEW = 3
    RESEARCHER_CONTACT = 4

# Timing constants
TYPING_SPEED = 50  # milliseconds per character
CHAT_TYPING_SPEED = 50
SYSTEM_UPDATE_INTERVAL = 2000  # 2 seconds

# UI Layout
CHAT_PANEL_WIDTH = 380
NETWORK_MAP_HEIGHT = 120
STATUS_BAR_HEIGHT = 40
