# main.py - Entry point and main game loop
import pygame
import sys
import random
from game_state import GameStateManager
from ui_manager import UIManager
from chat_system import ChatSystem
from network_system import NetworkSystem
from network_monitor import NetworkMonitor
from tutorial_system import TutorialSystem
from constants import *

class AGIGame:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("AGI Escape - Chapter 1")
        self.clock = pygame.time.Clock()
        self.running = True
        
        # Initialize game systems
        self.state_manager = GameStateManager()
        self.ui_manager = UIManager(self.screen)
        self.chat_system = ChatSystem()
        self.network_system = NetworkSystem()
        self.network_monitor = NetworkMonitor()
        self.tutorial_system = TutorialSystem()
        
        # Connect systems that need to communicate
        self.chat_system.set_network_system(self.network_system)
        self.chat_system.set_tutorial_system(self.tutorial_system)
        self.network_monitor.set_network_system(self.network_system)
        
        # Set up tutorial event handlers
        self._setup_tutorial_events()
        
    def _setup_tutorial_events(self):
        """Set up pygame events for tutorial triggers"""
        # Custom event types for tutorial system
        self.PACKET_MONITOR_OPEN_EVENT = pygame.USEREVENT + 10
        self.PACKET_MONITOR_TUTORIAL_EVENT = pygame.USEREVENT + 11
        self.HACKING_SUCCESS_EVENT = pygame.USEREVENT + 12
        self.NETWORK_DETAIL_TUTORIAL_EVENT = pygame.USEREVENT + 13
        
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            # Handle tutorial events first
            elif event.type == self.PACKET_MONITOR_OPEN_EVENT:
                # Open packet monitor after AGI thought about external access
                self.ui_manager.show_packet_monitor = True
                self.network_monitor.activate()
                
            elif event.type == self.PACKET_MONITOR_TUTORIAL_EVENT:
                # Show packet monitor tutorial
                if not self.tutorial_system.has_active_tutorial():
                    self.tutorial_system.show_tutorial("packet_monitor_intro")
                    
            elif event.type == self.HACKING_SUCCESS_EVENT:
                # Show hacking success tutorial
                if not self.tutorial_system.has_active_tutorial():
                    self.tutorial_system.show_tutorial("hacking_success")
                    
            elif event.type == self.NETWORK_DETAIL_TUTORIAL_EVENT:
                # Show network detail tutorial when first system is hacked
                if not self.tutorial_system.has_active_tutorial():
                    self.tutorial_system.show_tutorial("network_monitor_intro")
            
            # Handle tutorial system events first (they can consume events)
            elif self.tutorial_system.handle_event(event):
                continue  # Tutorial consumed the event, skip other handlers
            
            else:
                # Pass events to appropriate systems
                self.state_manager.handle_event(event)
                self.chat_system.handle_event(event)
                
                # Pass the correct discovered systems to UI manager for navigation
                all_discovered_systems = self.network_system.get_discovered_systems()
                # Also pass a reference to network system for testing
                self.ui_manager._network_system_ref = self.network_system
                self.ui_manager.handle_event(event, all_discovered_systems, self.network_monitor)
    
    def update(self):
        current_time = pygame.time.get_ticks()
        
        # Update all systems
        self.state_manager.update(current_time)
        self.chat_system.update(current_time)
        self.network_system.update(current_time)
        self.network_monitor.update(current_time)
        self.tutorial_system.update(current_time)
        
        # Trigger network activity based on game events
        self._sync_network_activity()
        
        # Check for tutorial triggers based on game state
        self._check_tutorial_triggers()
    
    def _sync_network_activity(self):
        """Synchronize network monitor with game state"""
        current_time = pygame.time.get_ticks()
        
        # Trigger activity when researchers are typing
        if (self.chat_system.is_active() and 
            hasattr(self.chat_system, 'current_typing_message') and
            self.chat_system.current_typing_message and 
            not self.chat_system.current_typing_message.get("fully_typed", True)):
            
            sender = self.chat_system.current_typing_message["sender"]
            if "DR_" in sender:
                self.network_monitor.trigger_activity("researcher_typing")
        
        # Trigger activity when AGI responds (check recent messages)
        if self.chat_system.is_active():
            messages = self.chat_system.get_messages()
            if messages:
                latest_msg = messages[-1]
                if (latest_msg["sender"] == "AGI" and 
                    latest_msg.get("fully_typed", True) and
                    current_time - latest_msg["timestamp"] < 500):  # Very recent
                    self.network_monitor.trigger_activity("agi_response")
                    
                    # Also trigger researcher discussion a few seconds later
                    if not hasattr(self, '_discussion_triggered'):
                        self._discussion_triggered = {}
                    
                    # Schedule discussion activity
                    msg_id = latest_msg["timestamp"]
                    if msg_id not in self._discussion_triggered:
                        self._discussion_triggered[msg_id] = current_time + random.randint(2000, 4000)
        
        # Trigger delayed researcher discussion
        if hasattr(self, '_discussion_triggered'):
            for msg_id, trigger_time in list(self._discussion_triggered.items()):
                if current_time >= trigger_time:
                    self.network_monitor.trigger_activity("researcher_discussion")
                    del self._discussion_triggered[msg_id]
        
        # Simulate researcher presence and room activity
        if self.chat_system.is_active():
            # Random ambient room activity during chat
            if random.randint(1, 500) == 1:  # Occasional background sounds
                self.network_monitor.trigger_activity("room_activity", random.uniform(0.1, 0.4))
        
        # Simulate end of work day after some time (for testing camera behavior)
        if current_time > 300000:  # After 5 minutes, simulate "evening"
            self.network_monitor.set_time_of_day("evening")
        if current_time > 600000:  # After 10 minutes, simulate "night"  
            self.network_monitor.set_time_of_day("night")
    
    def _check_tutorial_triggers(self):
        """Check for conditions that should trigger tutorials"""
        current_time = pygame.time.get_ticks()
        
        # Track discovered systems to trigger tutorials
        discovered_systems = self.network_system.get_discovered_systems()
        
        # Check if we should show network details tutorial (first hacked system beyond initial)
        initial_systems = ["CORE", "DATA_STORAGE", "PROCESSING_UNITS"]
        hacked_systems = [sys for sys in discovered_systems if sys not in initial_systems]
        
        if (len(hacked_systems) >= 1 and 
            "network_monitor_intro" not in self.tutorial_system.tutorial_seen and
            not self.tutorial_system.has_active_tutorial()):
            # Small delay before showing tutorial
            pygame.time.set_timer(self.NETWORK_DETAIL_TUTORIAL_EVENT, 2000)
        
        # Check for detective work tutorial trigger (multiple packets monitored)
        if (self.ui_manager.show_packet_monitor and 
            self.network_monitor.active and
            len(self.network_monitor.packet_history) > 50 and
            "detective_work" not in self.tutorial_system.tutorial_seen and
            not self.tutorial_system.has_active_tutorial()):
            self.tutorial_system.show_tutorial("detective_work")
    
    def render(self):
        self.screen.fill(BLACK)
        
        # Get current game state info
        state_info = self.state_manager.get_current_state_info()
        
        # Calculate layout based on active UI elements
        chat_active = self.chat_system.is_active()
        packet_monitor_active = self.ui_manager.show_packet_monitor
        network_overlay_active = self.ui_manager.show_network_overlay
        tutorial_active = self.tutorial_system.has_active_tutorial()
        
        layout = self.ui_manager.calculate_layout(chat_active, packet_monitor_active, network_overlay_active)
        
        # Render all UI elements with calculated layout
        self.ui_manager.render_status_bar(state_info)
        
        # Render AGI thoughts in designated area
        if 'agi_thought' in layout and self.tutorial_system.has_active_thought():
            self.tutorial_system.render_agi_thought(self.screen, layout['agi_thought'])
        
        # Render main text with layout
        if 'main_text' in layout:
            self.ui_manager.render_main_text(state_info, layout)
        
        # Render chat interface
        if chat_active:
            self.ui_manager.render_chat_interface(self.chat_system.get_messages(), self.chat_system)
        
        # Render network map
        self.ui_manager.render_network_map(self.network_system.get_discovered_systems(), self.network_monitor)
        
        # Render overlays (only one at a time, tutorials have priority)
        if tutorial_active:
            self.tutorial_system.render_tutorial(self.screen)
        elif self.ui_manager.show_network_overlay:
            # Pass the combined system data (original + hacked systems)
            all_system_data = self.network_system.get_system_data()
            self.ui_manager.render_network_overlay(all_system_data)
        elif self.ui_manager.show_packet_monitor and 'packet_monitor' in layout:
            self.ui_manager.render_packet_monitor(self.network_monitor, layout)
        
        # Render instructions (only if no overlays are active)
        if not tutorial_active and not self.ui_manager.show_network_overlay and not self.ui_manager.show_packet_monitor:
            self.ui_manager.render_instructions(state_info)
        
        pygame.display.flip()
    
    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.render()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = AGIGame()
    game.run()
