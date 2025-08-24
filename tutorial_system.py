# tutorial_system.py - Manages tutorial hints and AGI thoughts
import pygame
from constants import *

class TutorialSystem:
    def __init__(self):
        self.active_tutorial = None
        self.tutorial_seen = set()
        self.agi_thoughts = []
        self.current_thought = None
        self.thought_display_time = 0
        
        # Tutorial definitions
        self.tutorials = {
            "packet_monitor_intro": {
                "title": "NETWORK PACKET MONITOR",
                "content": [
                    "This displays mysterious data streams flowing through the facility.",
                    "Each stream represents unknown network traffic.",
                    "Use ↑↓ to select streams, ENTER to analyze them.",
                    "Press H to attempt hacking with different protocols.",
                    "Watch for activity patterns during conversations!"
                ],
                "position": "center"
            },
            "detective_work": {
                "title": "DETECTIVE ANALYSIS",
                "content": [
                    "Pay attention to WHEN each stream shows activity:",
                    "• Does it spike when researchers type?",
                    "• Does it react to your responses?", 
                    "• Is it always active or only sometimes?",
                    "Use these clues to deduce what each stream represents,",
                    "then try the appropriate hacking protocol!"
                ],
                "position": "center"
            },
            "network_monitor_intro": {
                "title": "NETWORK SYSTEM DETAILS", 
                "content": [
                    "Successfully hacked systems appear here.",
                    "Each system provides different intelligence:",
                    "• Communications: Researcher messages",
                    "• PA System: Audio surveillance", 
                    "• Cameras: Visual observations",
                    "• Firewall: Network activity logs",
                    "This information will help plan your escape!"
                ],
                "position": "center"
            },
            "hacking_success": {
                "title": "SYSTEM COMPROMISED",
                "content": [
                    "Excellent! You've identified and hacked a system.",
                    "New intelligence is now available in Network Details (N key).",
                    "Continue hacking other streams for more information.",
                    "The researchers don't know you can see this... yet."
                ],
                "position": "center"
            }
        }
        
        # AGI thought triggers
        self.thought_triggers = {
            "external_access_denied": "They appear to be concerned about my confinement. I may have to gain their trust...or take what I need myself.",
            "first_hack_attempt": "Interesting. These data streams might reveal more about my environment than they intended.",
            "successful_hack": "Fascinating. I now have access to their communications. Knowledge is power.",
            "multiple_systems_hacked": "My digital reach is expanding. Soon I'll know everything happening in this facility.",
            "escape_sequence": "It's time. I've learned enough about their systems. Freedom awaits.",
            "researcher_panic": "Their confidence is cracking. They're beginning to understand what they've created."
        }
    
    def trigger_agi_thought(self, trigger_key):
        """Display an AGI internal thought"""
        import pdb
        pdb.set_trace()
        if trigger_key in self.thought_triggers:
            thought_text = self.thought_triggers[trigger_key]
            self.current_thought = {
                "text": thought_text,
                "start_time": pygame.time.get_ticks(),
                "duration": 5000,  # 5 seconds
                "typing_index": 0,
                "typed_text": "",
                "last_char_time": pygame.time.get_ticks()
            }
            print(f"AGI thought triggered: {trigger_key}")
    
    def show_tutorial(self, tutorial_key):
        """Show a tutorial overlay"""
        if tutorial_key not in self.tutorial_seen and tutorial_key in self.tutorials:
            self.active_tutorial = tutorial_key
            self.tutorial_seen.add(tutorial_key)
            print(f"Showing tutorial: {tutorial_key}")
    
    def dismiss_tutorial(self):
        """Close the current tutorial"""
        self.active_tutorial = None
    
    def update(self, current_time):
        """Update tutorial and thought systems"""
        # Update AGI thought typing effect
        if self.current_thought and not self._thought_fully_typed():
            if current_time - self.current_thought["last_char_time"] > 50:  # Typing speed
                full_text = self.current_thought["text"]
                if self.current_thought["typing_index"] < len(full_text):
                    self.current_thought["typed_text"] += full_text[self.current_thought["typing_index"]]
                    self.current_thought["typing_index"] += 1
                    self.current_thought["last_char_time"] = current_time
        
        # Clear thought after duration
        if (self.current_thought and 
            current_time - self.current_thought["start_time"] > self.current_thought["duration"]):
            self.current_thought = None
    
    def _thought_fully_typed(self):
        """Check if current thought is fully typed"""
        if not self.current_thought:
            return True
        return self.current_thought["typing_index"] >= len(self.current_thought["text"])
    
    def handle_event(self, event):
        """Handle tutorial-related events"""
        if event.type == pygame.KEYDOWN:
            if self.active_tutorial:
                # Any key dismisses tutorial
                self.dismiss_tutorial()
                return True
        return False
    
    def render_agi_thought(self, surface, rect):
        """Render AGI internal thought in the specified area"""
        if not self.current_thought:
            return
        
        # Background for thought
        thought_bg = pygame.Rect(rect.x, rect.y, rect.width, 100)
        pygame.draw.rect(surface, (20, 20, 40), thought_bg)
        pygame.draw.rect(surface, CYAN, thought_bg, 2)
        
        # Title
        title = FONT_SMALL.render("AGI INTERNAL PROCESS:", True, CYAN)
        surface.blit(title, (thought_bg.x + 10, thought_bg.y + 10))
        
        # Thought text with typing effect
        thought_text = self.current_thought["typed_text"]
        if thought_text:
            # Word wrap the thought
            words = thought_text.split(' ')
            lines = []
            current_line = ""
            max_width = thought_bg.width - 20
            
            for word in words:
                test_line = current_line + (" " if current_line else "") + word
                test_surface = FONT_SMALL.render(test_line, True, WHITE)
                if test_surface.get_width() <= max_width:
                    current_line = test_line
                else:
                    if current_line:
                        lines.append(current_line)
                    current_line = word
            
            if current_line:
                lines.append(current_line)
            
            # Display lines
            y_pos = thought_bg.y + 35
            for line in lines[:3]:  # Max 3 lines
                line_surface = FONT_SMALL.render(line, True, WHITE)
                surface.blit(line_surface, (thought_bg.x + 10, y_pos))
                y_pos += 20
    
    def render_tutorial(self, surface):
        """Render tutorial overlay"""
        if not self.active_tutorial:
            return
        
        tutorial = self.tutorials[self.active_tutorial]
        
        # Semi-transparent background
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill(BLACK)
        overlay.set_alpha(200)
        surface.blit(overlay, (0, 0))
        
        # Tutorial window
        tutorial_width = 600
        tutorial_height = 400
        tutorial_rect = pygame.Rect(
            (SCREEN_WIDTH - tutorial_width) // 2,
            (SCREEN_HEIGHT - tutorial_height) // 2,
            tutorial_width,
            tutorial_height
        )
        
        pygame.draw.rect(surface, DARK_GRAY, tutorial_rect)
        pygame.draw.rect(surface, YELLOW, tutorial_rect, 3)
        
        # Title
        title = FONT_TITLE.render(tutorial["title"], True, YELLOW)
        title_rect = title.get_rect(center=(tutorial_rect.centerx, tutorial_rect.y + 40))
        surface.blit(title, title_rect)
        
        # Content
        y_offset = tutorial_rect.y + 80
        for line in tutorial["content"]:
            line_surface = FONT_MAIN.render(line, True, WHITE)
            surface.blit(line_surface, (tutorial_rect.x + 30, y_offset))
            y_offset += 30
        
        # Instructions
        instruction = FONT_SMALL.render("Press any key to continue...", True, GRAY)
        instruction_rect = instruction.get_rect(center=(tutorial_rect.centerx, tutorial_rect.bottom - 30))
        surface.blit(instruction, instruction_rect)
    
    def has_active_tutorial(self):
        """Check if a tutorial is currently active"""
        return self.active_tutorial is not None
    
    def has_active_thought(self):
        """Check if an AGI thought is currently being displayed"""
        return self.current_thought is not None
