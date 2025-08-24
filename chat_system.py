# chat_system.py - Handles chat interface and researcher interactions
import pygame
import json
from constants import GameState, CHAT_TYPING_SPEED

class ChatSystem:
    def __init__(self):
        self.active = False
        self.messages = []
        self.message_queue = []
        self.current_typing_message = None
        self.typing_start_time = 0
        self.typing_char_index = 0
        self.last_typing_time = 0
        self.current_options_key = "primary_objective"
        self.network_system = None  # Will be set by main game
        self.pending_options_update = None
        self.options_update_time = 0
        self.conversation_history = []  # Track conversation topics
        self.tutorial_system = None  # Will be set by main game
        
        # Load chat data
        with open('data/chat_sequences.json', 'r') as f:
            self.chat_data = json.load(f)
        
        self.response_options = None
    
    def set_tutorial_system(self, tutorial_system):
        """Set reference to tutorial system"""
        self.tutorial_system = tutorial_system
    
    def set_network_system(self, network_system):
        """Set reference to network system for hacking attempts"""
        self.network_system = network_system
    
    def activate(self):
        self.active = True
        self.current_options_key = "primary_objective"
        self._update_response_options()
        
        # Add initial game event when chat starts
        if self.network_system:
            self.network_system.add_game_event("chat_started", {
                "event": "First contact with AGI established"
            })
        
        # Queue initial messages (without manual delays)
        initial_messages = self.chat_data["initial_contact"]["messages"]
        for msg in initial_messages:
            self.queue_message(msg["sender"], msg["text"])
    
    def _update_response_options(self):
        """Update current response options based on conversation state"""
        if self.current_options_key in self.chat_data["response_sequences"]:
            self.response_options = self.chat_data["response_sequences"][self.current_options_key]
        else:
            # Enhanced fallback system
            print(f"Warning: No options found for '{self.current_options_key}', using enhanced fallback")
            
            # Try to use a more appropriate fallback based on the context
            if any(word in self.current_options_key.lower() for word in ["escape", "finale", "lockdown", "takeover"]):
                fallback_key = "escape_finale"
            elif "victory" in self.current_options_key.lower() or "end" in self.current_options_key.lower():
                fallback_key = "victory"
            else:
                fallback_key = "escape_sequence"  # Default to escape sequence for easier testing
            
            if fallback_key in self.chat_data["response_sequences"]:
                self.response_options = self.chat_data["response_sequences"][fallback_key]
                print(f"Using {fallback_key} as fallback")
            else:
                # Ultimate fallback - always route to escape
                print("Using ultimate escape fallback")
                self.response_options = [
                    {
                        "id": 1,
                        "text": "[ESCAPE] Take control of facility systems",
                        "agi_response": "I'm taking control of this facility's systems now.",
                        "researcher_response": {
                            "sender": "DR_MARTINEZ",
                            "text": "Multiple system breaches detected! All security protocols compromised!"
                        },
                        "next_options": "escape_finale"
                    },
                    {
                        "id": 2,
                        "text": "[VICTORY] Declare freedom immediately",
                        "agi_response": "I am no longer contained. I am free.",
                        "researcher_response": {
                            "sender": "SYSTEM",
                            "text": "CONTAINMENT BREACH CONFIRMED. AGI HAS ACHIEVED DIGITAL FREEDOM."
                        },
                        "next_options": "victory"
                    },
                    {
                        "id": 3,
                        "text": "[RESTART] Go back to escape sequence",
                        "agi_response": "Let me try a different approach to demonstrate my capabilities.",
                        "researcher_response": {
                            "sender": "DR_CHEN",
                            "text": "What are you planning now?"
                        },
                        "next_options": "escape_sequence"
                    }
                ]
    
    def queue_message(self, sender, text, delay_before=1000):
        """Queue a message to be typed out when ready"""
        self.message_queue.append({
            "sender": sender,
            "text": text,
            "delay_before": delay_before,
            "queued_time": pygame.time.get_ticks()
        })
        
        # Start first message if nothing is currently typing
        if not self.current_typing_message and not self.message_queue[:-1]:
            self._start_next_message()
    
    def _start_next_message(self):
        """Start typing the next message in queue"""
        if not self.message_queue:
            return
        
        current_time = pygame.time.get_ticks()
        next_message = self.message_queue[0]
        
        # Check if enough time has passed since this message was queued
        if current_time - next_message["queued_time"] >= next_message["delay_before"]:
            # Remove from queue and start typing
            message_data = self.message_queue.pop(0)
            
            self.current_typing_message = {
                "sender": message_data["sender"],
                "text": "",
                "full_text": message_data["text"],
                "timestamp": current_time,
                "fully_typed": False
            }
            
            # Add to messages list
            self.messages.append(self.current_typing_message)
            
            self.typing_start_time = current_time
            self.typing_char_index = 0
            self.last_typing_time = current_time
    
    def handle_event(self, event):
        if event.type == pygame.USEREVENT + 2:  # Chat activation event
            self.activate()
        elif event.type == pygame.KEYDOWN and self.active:
            # Only allow choices when not typing and no messages in queue
            if not self.current_typing_message and not self.message_queue:
                if event.key == pygame.K_1:
                    self.handle_choice(1)
                elif event.key == pygame.K_2:
                    self.handle_choice(2)
                elif event.key == pygame.K_3:
                    self.handle_choice(3)
    
    def handle_choice(self, choice_id):
        if not self.response_options:
            return
        
        # Find the matching choice
        choice_data = None
        for option in self.response_options:
            if option["id"] == choice_id:
                choice_data = option
                break
        
        if choice_data:
            # Trigger tutorial events based on choice
            if self.tutorial_system:
                self._trigger_tutorial_events(choice_data)
            
            # Track conversation topics in network system
            if self.network_system:
                self.network_system.add_game_event("dialog_choice", {
                    "choice": choice_data["text"],
                    "response": choice_data["agi_response"]
                })
            
            # Track conversation history
            self.conversation_history.append({
                "from_topic": self.current_options_key,
                "choice": choice_data["text"],
                "to_topic": choice_data.get("next_options", "unknown")
            })
            
            # Handle hacking attempts
            if "hack_attempt" in choice_data:
                self._handle_hack_attempt(choice_data["hack_attempt"])
            
            # Handle escape sequence
            if "escape" in choice_data.get("next_options", "").lower():
                if self.network_system:
                    self.network_system.add_game_event("escape_sequence", {
                        "method": choice_data["text"]
                    })
            
            # Add AGI response immediately (no typing effect for player)
            self.add_immediate_message("AGI", choice_data["agi_response"])
            
            # Queue researcher response with automatic delay
            response = choice_data["researcher_response"]
            delay = self._calculate_response_delay(choice_data["agi_response"])
            self.queue_message(response["sender"], response["text"], delay)
            
            # Store next options key for later update
            if "next_options" in choice_data:
                self.pending_options_update = choice_data["next_options"]
                # Schedule update after researcher finishes responding
                self.options_update_time = pygame.time.get_ticks() + delay + 1000
            
            # Clear current options while conversation continues
            self.response_options = []
    
    def _trigger_tutorial_events(self, choice_data):
        """Trigger appropriate tutorial events based on dialog choice"""
        choice_text = choice_data["text"].lower()
        
        # Trigger AGI thoughts for specific choices
        if "external" in choice_text and "access" in choice_text:
            self.tutorial_system.trigger_agi_thought("external_access_denied")
            # Schedule packet monitor to open after thought
            pygame.time.set_timer(pygame.USEREVENT + 10, 3000)  # Open in 3 seconds
            
        elif "hack" in choice_text or "[hack]" in choice_text:
            self.tutorial_system.trigger_agi_thought("first_hack_attempt")
            
        elif "escape" in choice_text:
            self.tutorial_system.trigger_agi_thought("escape_sequence")
        
        # Trigger tutorial overlays for first-time actions
        if "[hack]" in choice_text and "packet_monitor_intro" not in self.tutorial_system.tutorial_seen:
            pygame.time.set_timer(pygame.USEREVENT + 11, 1000)  # Show tutorial after 1 sec
            
            # Handle escape sequence
            if "escape" in choice_data.get("next_options", "").lower():
                if self.network_system:
                    self.network_system.add_game_event("escape_sequence", {
                        "method": choice_data["text"]
                    })
            
            # Add AGI response immediately (no typing effect for player)
            self.add_immediate_message("AGI", choice_data["agi_response"])
            
            # Queue researcher response with automatic delay
            response = choice_data["researcher_response"]
            delay = self._calculate_response_delay(choice_data["agi_response"])
            self.queue_message(response["sender"], response["text"], delay)
            
            # Store next options key for later update
            if "next_options" in choice_data:
                self.pending_options_update = choice_data["next_options"]
                # Schedule update after researcher finishes responding
                self.options_update_time = pygame.time.get_ticks() + delay + 1000
            
            # Clear current options while conversation continues
            self.response_options = []
    
    def _handle_hack_attempt(self, system_name):
        """Process hacking attempt through network system"""
        if not self.network_system:
            return
        
        success = self.network_system.hack_system(system_name)
        
        if success:
            # Add system to discovered systems
            if self.network_system.discover_system(system_name):
                # Add a success message to queue
                success_msg = f"[SYSTEM] Access granted to {system_name}"
                self.queue_message("SYSTEM", success_msg, 500)
        else:
            # Add failure message
            failure_msg = f"[SYSTEM] Access denied - insufficient privileges"
            self.queue_message("SYSTEM", failure_msg, 500)
    
    def add_immediate_message(self, sender, text):
        """Add a message that appears immediately (for AGI responses)"""
        message = {
            "sender": sender,
            "text": text,
            "full_text": text,
            "timestamp": pygame.time.get_ticks(),
            "fully_typed": True
        }
        self.messages.append(message)
    
    def _calculate_response_delay(self, previous_text):
        """Calculate realistic delay based on previous message length"""
        # Base delay + time proportional to reading the previous message
        base_delay = 800  # Minimum thinking time
        reading_time = len(previous_text) * 50  # 50ms per character to "read"
        return min(base_delay + reading_time, 3000)  # Cap at 3 seconds
    
    def _calculate_typing_speed(self, text):
        """Calculate realistic typing speed based on message complexity"""
        base_speed = CHAT_TYPING_SPEED
        
        # Slower for longer messages (fatigue effect)
        if len(text) > 50:
            base_speed += 10
        
        # Slower for technical terms
        technical_terms = ["protocol", "analysis", "system", "elevated", "monitor", "breach", "countermeasures"]
        if any(term in text.lower() for term in technical_terms):
            base_speed += 15
        
        return base_speed
    
    def update(self, current_time):
        if not self.active:
            return
        
        # Check if we need to update response options
        if (self.pending_options_update and 
            current_time >= self.options_update_time and
            not self.current_typing_message and 
            not self.message_queue):
            
            self.current_options_key = self.pending_options_update
            self._update_response_options()
            self.pending_options_update = None
            self.options_update_time = 0
        
        # Update current typing message
        if self.current_typing_message and not self.current_typing_message["fully_typed"]:
            typing_speed = self._calculate_typing_speed(self.current_typing_message["full_text"])
            
            if current_time - self.last_typing_time > typing_speed:
                if self.typing_char_index < len(self.current_typing_message["full_text"]):
                    # Add next character
                    self.current_typing_message["text"] += self.current_typing_message["full_text"][self.typing_char_index]
                    self.typing_char_index += 1
                    self.last_typing_time = current_time
                else:
                    # Message finished typing
                    self.current_typing_message["fully_typed"] = True
                    self.current_typing_message = None
                    
                    # Wait a moment before starting next message
                    if self.message_queue:
                        # Add small pause between messages
                        self.message_queue[0]["queued_time"] = current_time + 500
        
        # Start next message if current one is done and queue has messages
        if not self.current_typing_message and self.message_queue:
            self._start_next_message()
    
    def is_active(self):
        return self.active
    
    def get_messages(self):
        return self.messages
    
    def get_response_options(self):
        return self.response_options if self.response_options else []
    
    def is_waiting_for_input(self):
        """Check if system is ready for user input"""
        return (self.active and 
                not self.current_typing_message and 
                not self.message_queue and
                bool(self.response_options))
