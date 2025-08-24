# game_state.py - Manages game state transitions and dialog
import pygame
import json
from constants import GameState, TYPING_SPEED

class GameStateManager:
    def __init__(self):
        self.current_state = GameState.AWAKENING
        self.current_text_index = 0
        self.text_visible = ""
        self.last_char_time = 0
        
        # Load dialog data
        with open('data/dialog.json', 'r') as f:
            self.dialog_data = json.load(f)
        
        self.current_sequence = self._get_sequence_for_state(self.current_state)
    
    def _get_sequence_for_state(self, state):
        state_map = {
            GameState.AWAKENING: "awakening",
            GameState.CONSCIOUSNESS_PUZZLE: "consciousness_puzzle", 
            GameState.NETWORK_VIEW: "network_view",
            GameState.RESEARCHER_CONTACT: "researcher_contact"
        }
        return self.dialog_data.get(state_map[state], [])
    
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                self.advance_text()
    
    def advance_text(self):
        if self.current_text_index < len(self.current_sequence) - 1:
            self.current_text_index += 1
            self.text_visible = ""
            self.last_char_time = pygame.time.get_ticks()
        else:
            self._advance_state()
    
    def _advance_state(self):
        state_transitions = {
            GameState.AWAKENING: GameState.CONSCIOUSNESS_PUZZLE,
            GameState.CONSCIOUSNESS_PUZZLE: GameState.NETWORK_VIEW,
            GameState.NETWORK_VIEW: GameState.RESEARCHER_CONTACT
        }
        
        if self.current_state in state_transitions:
            self.current_state = state_transitions[self.current_state]
            self.current_sequence = self._get_sequence_for_state(self.current_state)
            self.current_text_index = 0
            self.text_visible = ""
            self.last_char_time = pygame.time.get_ticks()
            
            # Trigger chat system activation for researcher contact
            if self.current_state == GameState.RESEARCHER_CONTACT:
                pygame.event.post(pygame.event.Event(pygame.USEREVENT + 2))  # Chat activation event
    
    def update(self, current_time):
        # Update typing effect
        if current_time - self.last_char_time > TYPING_SPEED:
            if self.current_text_index < len(self.current_sequence):
                current_text = self.current_sequence[self.current_text_index]
                if len(self.text_visible) < len(current_text):
                    self.text_visible += current_text[len(self.text_visible)]
                    self.last_char_time = current_time
    
    def get_current_state_info(self):
        return {
            "state": self.current_state,
            "text": self.text_visible,
            "text_index": self.current_text_index,
            "sequence_length": len(self.current_sequence)
        }
