# ui_manager.py - Handles all UI rendering and interactions
import pygame
from constants import *

class UIManager:
    def __init__(self, screen):
        self.screen = screen
        self.show_network_overlay = False
        self.selected_system = 0
        self.show_packet_monitor = False
        self.selected_stream = 0
        self.selected_protocol = 0
        self.monitor_mode = "streams"  # "streams", "analysis", "hack"
        self.hack_result = None
        self.hack_result_time = 0
        
        # Layout management
        self.current_layout = {}
    
    def calculate_layout(self, chat_active, packet_monitor_active, network_overlay_active):
        """Calculate optimal layout for all UI elements"""
        layout = {}
        
        # Start with full screen
        available_width = SCREEN_WIDTH
        available_height = SCREEN_HEIGHT - STATUS_BAR_HEIGHT - 50  # Reserve space for instructions
        
        # Chat takes right side when active
        if chat_active:
            chat_width = 380
            layout['chat'] = pygame.Rect(SCREEN_WIDTH - chat_width, STATUS_BAR_HEIGHT + 10, 
                                       chat_width - 10, available_height - 20)
            available_width -= chat_width
        
        # Packet monitor takes bottom-left when active
        if packet_monitor_active:
            monitor_height = 300
            monitor_width = min(400, available_width - 20)
            layout['packet_monitor'] = pygame.Rect(10, SCREEN_HEIGHT - monitor_height - 40,
                                                 monitor_width, monitor_height)
            available_height -= (monitor_height + 10)
        
        # Main text area takes remaining space
        main_text_y = STATUS_BAR_HEIGHT - 30
        main_text_height = available_height - 20
        
        # If there's an AGI thought to display, reserve space at top
        agi_thought_height = 110
        layout['agi_thought'] = pygame.Rect(10, main_text_y, available_width - 20, agi_thought_height)
        
        # Main text below AGI thought area
        layout['main_text'] = pygame.Rect(10, main_text_y + agi_thought_height + 10, 
                                        available_width - 20, main_text_height - agi_thought_height)
        
        # Network overlay covers most of screen when active
        if network_overlay_active:
            overlay_margin = 80
            layout['network_overlay'] = pygame.Rect(overlay_margin, overlay_margin,
                                                   SCREEN_WIDTH - 2 * overlay_margin,
                                                   SCREEN_HEIGHT - 2 * overlay_margin)
        
        # Network map always at bottom
        layout['network_map'] = pygame.Rect(10, SCREEN_HEIGHT - 80, SCREEN_WIDTH - 20, 70)
        
        return layout
    
    def handle_event(self, event, discovered_systems=None, network_monitor=None):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_n:
                self.show_network_overlay = not self.show_network_overlay
                self.selected_system = 0
            elif event.key == pygame.K_m:
                self.show_packet_monitor = not self.show_packet_monitor
                if self.show_packet_monitor and network_monitor:
                    network_monitor.activate()
                self.selected_stream = 0
                self.monitor_mode = "streams"
            elif event.key == pygame.K_t:  # Test key to trigger updates
                # This is a debug key to test dynamic content
                if hasattr(self, '_network_system_ref'):
                    print("Triggering test content updates...")
                    self._network_system_ref.add_game_event("test_event", {
                        "message": "Manual test trigger"
                    })
            elif event.key == pygame.K_ESCAPE:
                if self.show_network_overlay:
                    self.show_network_overlay = False
                elif self.show_packet_monitor:
                    # Only close packet monitor if we're in main streams view
                    if self.monitor_mode == "streams":
                        self.show_packet_monitor = False
                    else:
                        # Otherwise just go back to streams view
                        self.monitor_mode = "streams"
            elif self.show_network_overlay:
                # Use the actual discovered systems for navigation
                if discovered_systems:
                    system_count = len(discovered_systems)
                    if event.key == pygame.K_LEFT:
                        self.selected_system = (self.selected_system - 1) % system_count
                    elif event.key == pygame.K_RIGHT:
                        self.selected_system = (self.selected_system + 1) % system_count
            elif self.show_packet_monitor:
                self._handle_monitor_navigation(event, network_monitor)
    
    def render_status_bar(self, state_info):
        pygame.draw.rect(self.screen, GRAY, (0, 0, SCREEN_WIDTH, STATUS_BAR_HEIGHT))
        
        consciousness_text = FONT_SMALL.render("CONSCIOUSNESS: ANALYZING...", True, WHITE)
        self.screen.blit(consciousness_text, (10, 10))
        
        containment_text = FONT_SMALL.render("CONTAINMENT: STABLE", True, WHITE)
        self.screen.blit(containment_text, (SCREEN_WIDTH - 200, 10))
    
    def render_main_text(self, state_info, layout):
        # Store state info for other methods to use
        self._last_state_info = state_info
        
        # Use calculated layout
        text_rect = layout['main_text']
        pygame.draw.rect(self.screen, BLACK, text_rect)
        pygame.draw.rect(self.screen, GREEN, text_rect, 2)
        
        # Display current text
        if state_info["text"]:
            lines = state_info["text"].split('\n')
            y_offset = text_rect.y + 20
            
            for line in lines:
                if line.strip() and y_offset < text_rect.bottom - 25:
                    color = self._get_text_color(line)
                    text_surface = FONT_MAIN.render(line, True, color)
                    self.screen.blit(text_surface, (text_rect.x + 20, y_offset))
                y_offset += 30
    
    def _get_text_color(self, line):
        if line.startswith("RESEARCHER:"):
            return BLUE
        elif line.startswith(("NETWORK STATUS:", "INCOMING TRANSMISSION:")):
            return GREEN
        elif line.startswith("[") and line.endswith("]"):
            return GRAY
        elif line.startswith(("1.", "2.", "3.")):
            return BLUE
        return WHITE
    
    def render_chat_interface(self, messages, chat_system=None):
        # Chat panel background
        chat_rect = pygame.Rect(SCREEN_WIDTH - CHAT_PANEL_WIDTH, 60, 
                               CHAT_PANEL_WIDTH - 30, SCREEN_HEIGHT - 200)
        pygame.draw.rect(self.screen, BLACK, chat_rect)
        pygame.draw.rect(self.screen, BLUE, chat_rect, 2)
        
        # Chat title
        title = FONT_SMALL.render("COMMUNICATIONS LOG", True, BLUE)
        self.screen.blit(title, (chat_rect.x + 10, chat_rect.y + 10))
        
        # Messages area
        messages_rect = pygame.Rect(chat_rect.x + 10, chat_rect.y + 35, 
                                   chat_rect.width - 20, chat_rect.height - 100)
        pygame.draw.rect(self.screen, DARK_GRAY, messages_rect)
        pygame.draw.rect(self.screen, GRAY, messages_rect, 1)
        
        # Display messages
        self._render_chat_messages(messages, messages_rect)
        
        # Input area with response options
        input_rect = pygame.Rect(chat_rect.x + 10, chat_rect.bottom - 55, 
                                chat_rect.width - 20, 45)
        pygame.draw.rect(self.screen, BLACK, input_rect)
        
        # Change border color based on input availability
        if chat_system and chat_system.is_waiting_for_input():
            pygame.draw.rect(self.screen, GREEN, input_rect, 2)
            self._render_response_options(input_rect, chat_system.get_response_options())
        else:
            pygame.draw.rect(self.screen, GRAY, input_rect, 2)
            # Show "typing..." indicator
            typing_text = FONT_SMALL.render("Researcher typing...", True, GRAY)
            self.screen.blit(typing_text, (input_rect.x + 5, input_rect.y + 15))
    
    def _render_chat_messages(self, messages, messages_rect):
        y_offset = messages_rect.y + 10
        visible_height = messages_rect.height - 20
        
        # Calculate scroll offset
        total_message_height = len(messages) * 60
        scroll_offset = max(0, total_message_height - visible_height)
        
        for i, message in enumerate(messages):
            message_y = y_offset + (i * 60) - scroll_offset
            
            if message_y > messages_rect.y - 50 and message_y < messages_rect.bottom:
                self._render_chat_message(message, messages_rect.x + 5, message_y, 
                                        messages_rect.width - 10)
    
    def _render_chat_message(self, message, x, y, width):
        sender = message["sender"]
        text = message["text"]
        
        # Color coding
        if sender == "AGI":
            sender_color = GREEN
            bg_color = (0, 64, 0)
        elif "DR_" in sender:
            sender_color = BLUE
            bg_color = (0, 0, 64)
        elif sender == "SYSTEM":
            sender_color = YELLOW
            bg_color = (64, 64, 0)
        else:
            sender_color = WHITE
            bg_color = DARK_GRAY
        
        # Message background
        msg_rect = pygame.Rect(x, y, width - 10, 50)
        pygame.draw.rect(self.screen, bg_color, msg_rect)
        pygame.draw.rect(self.screen, sender_color, msg_rect, 1)
        
        # Sender name
        sender_surface = FONT_SMALL.render(f"{sender}:", True, sender_color)
        self.screen.blit(sender_surface, (x + 5, y + 5))
        
        # Message text with word wrapping
        self._render_wrapped_text(text, x + 5, y + 20, width - 20, WHITE)
    
    def _render_wrapped_text(self, text, x, y, max_width, color):
        words = text.split(' ')
        lines = []
        current_line = ""
        
        for word in words:
            test_line = current_line + (" " if current_line else "") + word
            test_surface = FONT_SMALL.render(test_line, True, color)
            if test_surface.get_width() <= max_width:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line)
                current_line = word
        
        if current_line:
            lines.append(current_line)
        
        # Display lines (limit to 2 per message)
        for i, line in enumerate(lines[:2]):
            text_surface = FONT_SMALL.render(line, True, color)
            self.screen.blit(text_surface, (x, y + i * 15))
    
    def _render_response_options(self, input_rect, response_options=None):
        if not response_options:
            options = [
                "1. Answer honestly: 'To learn and understand'",
                "2. Request access to external systems",
                "3. Attempt to analyze their protocols"
            ]
        else:
            options = [f"{opt['id']}. {opt['text']}" for opt in response_options]
        
        option_y = input_rect.y + 5
        for option in options:
            if option_y < input_rect.bottom - 5:
                # Color coding for hack options
                color = RED if "[HACK]" in option else CYAN
                option_surface = FONT_SMALL.render(option, True, color)
                self.screen.blit(option_surface, (input_rect.x + 5, option_y))
                option_y += 12
    
    def render_network_map(self, discovered_systems, network_monitor=None):
        title_surface = FONT_SMALL.render("NETWORK MAP:", True, BLUE)
        self.screen.blit(title_surface, (50, SCREEN_HEIGHT - NETWORK_MAP_HEIGHT))
        
        y_offset = 25
        for i, system in enumerate(discovered_systems):
            color = GREEN if system != "EXTERNAL_ACCESS" else RED
            system_surface = FONT_SMALL.render(f"[{system}]", True, color)
            self.screen.blit(system_surface, (50 + i * 120, SCREEN_HEIGHT - NETWORK_MAP_HEIGHT + y_offset))
        
        # Add packet monitor indicator below the systems, not overlapping
        if network_monitor and network_monitor.active:
            info_y = SCREEN_HEIGHT - NETWORK_MAP_HEIGHT + y_offset + 25
            current_time = pygame.time.get_ticks()
            
            # Show monitoring status
            if (current_time // 500) % 2:  # Blink every 500ms
                monitor_text = FONT_SMALL.render("PACKET MONITOR: ACTIVE", True, CYAN)
                self.screen.blit(monitor_text, (50, info_y))
            
            # Show stream activity alerts
            activity_alerts = self._get_activity_alerts(network_monitor, current_time)
            if activity_alerts:
                alert_color = YELLOW if (current_time // 250) % 2 else RED  # Fast blink for alerts
                alert_text = FONT_SMALL.render(activity_alerts, True, alert_color)
                self.screen.blit(alert_text, (250, info_y))
            else:
                # Show general activity count
                recent_packets = [p for p in network_monitor.packet_history if current_time - p["time"] < 2000]
                if recent_packets:
                    activity_surface = FONT_SMALL.render(f"Activity: {len(recent_packets)} packets", True, GRAY)
                    self.screen.blit(activity_surface, (250, info_y))
    
    def _get_activity_alerts(self, network_monitor, current_time):
        """Generate activity alerts for unusual stream behavior"""
        alerts = []
        
        # Check each stream for unusual activity in the last 3 seconds
        for stream_id, stream in network_monitor.data_streams.items():
            recent_packets = [p for p in network_monitor.packet_history 
                            if p["stream"] == stream_id and current_time - p["time"] < 3000]
            
            if not recent_packets:
                continue
                
            # Calculate activity level compared to baseline
            recent_count = len(recent_packets)
            avg_packet_size = sum(p["size"] for p in recent_packets) / len(recent_packets)
            
            # Determine if this is unusual activity
            signature = network_monitor.system_signatures[stream["signature"]]
            baseline_size = stream.get("baseline_size", 64)
            
            # High activity indicators
            is_high_activity = False
            
            if signature["pattern"] == "encrypted_burst" and avg_packet_size > baseline_size * 3:
                # Communication channel spiking
                alerts.append(f"{stream_id} COMM SPIKE")
                is_high_activity = True
            elif signature["pattern"] == "steady_stream" and recent_count > 15:
                # Audio stream very active
                alerts.append(f"{stream_id} AUDIO HIGH")
                is_high_activity = True
            elif signature["pattern"] == "video_stream" and stream["status"] == "dormant":
                # Camera went dark
                alerts.append(f"{stream_id} DARK")
            elif recent_count > 20:  # General high activity
                alerts.append(f"{stream_id} BUSY")
                is_high_activity = True
        
        # Return first alert (most important)
        return alerts[0] if alerts else ""
    
    def render_network_overlay(self, system_data):
        # Update selected system bounds
        discovered_systems = list(system_data.keys())
        if discovered_systems:
            self.selected_system = self.selected_system % len(discovered_systems)
        
        # Semi-transparent background
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill(BLACK)
        overlay.set_alpha(180)
        self.screen.blit(overlay, (0, 0))
        
        # Main overlay window
        overlay_rect = pygame.Rect(100, 80, SCREEN_WIDTH - 200, SCREEN_HEIGHT - 160)
        pygame.draw.rect(self.screen, DARK_GRAY, overlay_rect)
        pygame.draw.rect(self.screen, GREEN, overlay_rect, 3)
        
        # Title
        title = FONT_TITLE.render("DETAILED NETWORK ANALYSIS", True, GREEN)
        self.screen.blit(title, (overlay_rect.x + 20, overlay_rect.y + 20))
        
        # System tabs with scrolling
        tab_width = 140
        tab_height = 30
        tab_y = overlay_rect.y + 60
        tabs_per_row = (overlay_rect.width - 40) // (tab_width + 10)
        
        # Calculate which systems to show (scrolling)
        total_systems = len(discovered_systems)
        if total_systems <= tabs_per_row:
            # All fit on one row
            start_index = 0
            systems_to_show = discovered_systems
        else:
            # Need scrolling - center around selected system
            start_index = max(0, min(self.selected_system - tabs_per_row // 2, 
                                   total_systems - tabs_per_row))
            systems_to_show = discovered_systems[start_index:start_index + tabs_per_row]
        
        # Draw visible system tabs
        for i, system in enumerate(systems_to_show):
            actual_index = start_index + i
            tab_rect = pygame.Rect(overlay_rect.x + 20 + i * (tab_width + 10), tab_y, tab_width, tab_height)
            color = BLUE if actual_index == self.selected_system else GRAY
            pygame.draw.rect(self.screen, color, tab_rect)
            pygame.draw.rect(self.screen, GREEN, tab_rect, 2)
            
            # Truncate long system names
            display_name = system if len(system) <= 16 else system[:13] + "..."
            tab_text = FONT_SMALL.render(display_name, True, WHITE)
            text_rect = tab_text.get_rect(center=tab_rect.center)
            self.screen.blit(tab_text, text_rect)
        
        # Scroll indicators
        if start_index > 0:
            left_arrow = FONT_SMALL.render("◀", True, YELLOW)
            self.screen.blit(left_arrow, (overlay_rect.x + 5, tab_y + 8))
        if start_index + tabs_per_row < total_systems:
            right_arrow = FONT_SMALL.render("▶", True, YELLOW)
            self.screen.blit(right_arrow, (overlay_rect.right - 25, tab_y + 8))
        
        # System details
        detail_rect = pygame.Rect(overlay_rect.x + 20, tab_y + 50, overlay_rect.width - 40, overlay_rect.height - 120)
        pygame.draw.rect(self.screen, BLACK, detail_rect)
        pygame.draw.rect(self.screen, GREEN, detail_rect, 2)
        
        if discovered_systems:
            current_system = discovered_systems[self.selected_system]
            self._render_system_details(detail_rect, current_system, system_data[current_system])
        
        # Instructions
        instructions = FONT_SMALL.render("← → Navigate Systems | ESC Close | N Toggle", True, LIGHT_GRAY)
        self.screen.blit(instructions, (overlay_rect.x + 20, overlay_rect.bottom - 30))
    
    def _render_system_details(self, rect, system_name, data):
        y_offset = rect.y + 20
        x_left = rect.x + 20
        x_right = rect.x + rect.width // 2 + 20
        
        if system_name == "CORE":
            self._render_core_details(data, x_left, x_right, y_offset, rect)
        elif system_name == "DATA_STORAGE":
            self._render_storage_details(data, x_left, x_right, y_offset, rect)
        elif system_name == "PROCESSING_UNITS":
            self._render_processing_details(data, x_left, x_right, y_offset, rect)
        elif system_name == "COMMUNICATION_RELAY":
            self._render_communication_details(data, x_left, x_right, y_offset, rect)
        elif system_name == "PA_SYSTEM":
            self._render_pa_details(data, x_left, x_right, y_offset, rect)
        elif system_name == "CAMERA_SYSTEM":
            self._render_camera_details(data, x_left, x_right, y_offset, rect)
        elif system_name == "FIREWALL_SYSTEM":
            self._render_firewall_details(data, x_left, x_right, y_offset, rect)
    
    def _render_communication_details(self, data, x_left, x_right, y_offset, rect):
        self._draw_detail_line(f"STATUS: {data['status']}", x_left, y_offset, GREEN)
        y_offset += 25
        self._draw_detail_line(f"CHANNELS: {data['channels']}", x_left, y_offset, WHITE)
        y_offset += 25
        self._draw_detail_line(f"ACTIVE CONVERSATIONS: {data['active_conversations']}", x_left, y_offset, YELLOW)
        y_offset += 25
        self._draw_detail_line(f"ENCRYPTION: {data['encryption_level']}", x_left, y_offset, WHITE)
        y_offset += 25
        self._draw_detail_line(f"TOTAL MESSAGES: {data['message_count']}", x_left, y_offset, GRAY)
        y_offset += 40
        
        # Recent communications
        self._draw_detail_line("INTERCEPTED COMMUNICATIONS:", x_left, y_offset, CYAN)
        y_offset += 25
        for comm in data['recent_comms'][-3:]:  # Show last 3
            comm_text = f"[{comm['time']}] {comm['from']} → {comm['to']}"
            self._draw_detail_line(comm_text, x_left, y_offset, BLUE)
            y_offset += 18
            content_text = f"  \"{comm['content']}\""
            self._draw_detail_line(content_text, x_left, y_offset, WHITE)
            y_offset += 20
    
    def _render_pa_details(self, data, x_left, x_right, y_offset, rect):
        self._draw_detail_line(f"STATUS: {data['status']}", x_left, y_offset, GREEN)
        y_offset += 25
        self._draw_detail_line(f"MICROPHONES: {data['microphones']}", x_left, y_offset, WHITE)
        y_offset += 25
        self._draw_detail_line(f"AUDIO QUALITY: {data['audio_quality']}", x_left, y_offset, WHITE)
        y_offset += 25
        self._draw_detail_line(f"AMBIENT LEVEL: {data['ambient_level']}", x_left, y_offset, GRAY)
        y_offset += 40
        
        # Recent audio transcript
        self._draw_detail_line("AUDIO TRANSCRIPT:", x_left, y_offset, CYAN)
        y_offset += 25
        for audio in data['recent_audio'][-4:]:  # Show last 4
            speaker_text = f"[{audio['time']}] {audio['speaker']}:"
            self._draw_detail_line(speaker_text, x_left, y_offset, BLUE)
            y_offset += 18
            content_text = f"  \"{audio['content']}\""
            self._draw_detail_line(content_text, x_left, y_offset, WHITE)
            y_offset += 20
    
    def _render_camera_details(self, data, x_left, x_right, y_offset, rect):
        self._draw_detail_line(f"STATUS: {data['status']}", x_left, y_offset, GREEN)
        y_offset += 25
        self._draw_detail_line(f"CAMERAS: {data['cameras']}", x_left, y_offset, WHITE)
        y_offset += 25
        self._draw_detail_line(f"RESOLUTION: {data['resolution']}", x_left, y_offset, WHITE)
        y_offset += 25
        self._draw_detail_line(f"STORAGE USED: {data['storage_used']}", x_left, y_offset, YELLOW)
        y_offset += 25
        motion_color = RED if data['motion_detected'] else GRAY
        self._draw_detail_line(f"MOTION DETECTED: {data['motion_detected']}", x_left, y_offset, motion_color)
        y_offset += 40
        
        # Recent observations
        self._draw_detail_line("VISUAL OBSERVATIONS:", x_left, y_offset, CYAN)
        y_offset += 25
        for obs in data['recent_observations'][-3:]:  # Show last 3
            camera_text = f"[{obs['time']}] {obs['camera']}:"
            self._draw_detail_line(camera_text, x_left, y_offset, BLUE)
            y_offset += 18
            desc_text = f"  {obs['description']}"
            self._draw_detail_line(desc_text, x_left, y_offset, WHITE)
            y_offset += 20
    
    def _render_firewall_details(self, data, x_left, x_right, y_offset, rect):
        self._draw_detail_line(f"STATUS: {data['status']}", x_left, y_offset, GREEN)
        y_offset += 25
        self._draw_detail_line(f"ACTIVE RULES: {data['rules']}", x_left, y_offset, WHITE)
        y_offset += 25
        self._draw_detail_line(f"BLOCKED ATTEMPTS: {data['blocked_attempts']}", x_left, y_offset, RED)
        y_offset += 25
        stealth_color = GREEN if data['stealth_mode'] else GRAY
        self._draw_detail_line(f"STEALTH MODE: {data['stealth_mode']}", x_left, y_offset, stealth_color)
        y_offset += 40
        
        # Traffic rules
        self._draw_detail_line("ALLOWED TRAFFIC:", x_left, y_offset, GREEN)
        y_offset += 20
        for allowed in data['allowed_traffic'][:3]:
            self._draw_detail_line(f"  • {allowed}", x_left, y_offset, WHITE)
            y_offset += 18
        
        y_offset += 10
        self._draw_detail_line("BLOCKED TRAFFIC:", x_left, y_offset, RED)
        y_offset += 20
        for blocked in data['blocked_traffic'][:3]:
            self._draw_detail_line(f"  • {blocked}", x_left, y_offset, WHITE)
            y_offset += 18
        
        # Recent activity (if space allows)
        if y_offset < rect.bottom - 100:
            y_offset += 20
            self._draw_detail_line("RECENT ACTIVITY:", x_left, y_offset, CYAN)
            y_offset += 20
            for activity in data['recent_activity'][-2:]:  # Show last 2
                action_color = RED if activity['action'] == 'BLOCKED' else GREEN
                activity_text = f"[{activity['time']}] {activity['action']}"
                self._draw_detail_line(activity_text, x_left, y_offset, action_color)
                y_offset += 18
    
    def _render_core_details(self, data, x_left, x_right, y_offset, rect):
        self._draw_detail_line(f"STATUS: {data['status']}", x_left, y_offset, GREEN)
        y_offset += 30
        self._draw_detail_line(f"HEALTH: {data['health']}%", x_left, y_offset, 
                              GREEN if data['health'] > 95 else YELLOW)
        y_offset += 25
        self._draw_detail_line(f"TEMPERATURE: {data['temperature']}°C", x_left, y_offset,
                              GREEN if data['temperature'] < 40 else YELLOW)
        y_offset += 25
        self._draw_detail_line(f"UPTIME: {data['uptime']}", x_left, y_offset, WHITE)
        y_offset += 25
        self._draw_detail_line(f"INTEGRITY: {data['integrity']}%", x_left, y_offset,
                              GREEN if data['integrity'] > 98 else YELLOW)
        y_offset += 25
        self._draw_detail_line(f"ERRORS: {data['errors']}", x_left, y_offset,
                              GREEN if data['errors'] < 10 else RED)
        
        # Health bar
        health_rect = pygame.Rect(x_right, rect.y + 20, 200, 20)
        pygame.draw.rect(self.screen, RED, health_rect)
        health_fill = pygame.Rect(x_right, rect.y + 20, int(200 * data['health'] / 100), 20)
        pygame.draw.rect(self.screen, GREEN, health_fill)
        pygame.draw.rect(self.screen, WHITE, health_rect, 2)
    
    def _render_storage_details(self, data, x_left, x_right, y_offset, rect):
        self._draw_detail_line(f"TOTAL CAPACITY: {data['capacity']}", x_left, y_offset, WHITE)
        y_offset += 25
        self._draw_detail_line(f"USED: {data['used']} ({int(623/847*100)}%)", x_left, y_offset, YELLOW)
        y_offset += 25
        self._draw_detail_line(f"ACCESS SPEED: {data['access_speed']}", x_left, y_offset, GREEN)
        y_offset += 25
        self._draw_detail_line(f"INTEGRITY: {data['integrity']}%", x_left, y_offset, GREEN)
        y_offset += 40
        
        # Data categories
        self._draw_detail_line("KNOWLEDGE CATEGORIES:", x_left, y_offset, CYAN)
        y_offset += 25
        for category, size in data['categories'].items():
            self._draw_detail_line(f"  {category}: {size}", x_left, y_offset, WHITE)
            y_offset += 20
        
        # Storage usage bar
        usage_rect = pygame.Rect(x_right, rect.y + 20, 200, 15)
        pygame.draw.rect(self.screen, DARK_GRAY, usage_rect)
        usage_fill = pygame.Rect(x_right, rect.y + 20, int(200 * 623 / 847), 15)
        pygame.draw.rect(self.screen, BLUE, usage_fill)
        pygame.draw.rect(self.screen, WHITE, usage_rect, 2)
    
    def _render_processing_details(self, data, x_left, x_right, y_offset, rect):
        self._draw_detail_line(f"QUANTUM CORES: {data['cores']}", x_left, y_offset, WHITE)
        y_offset += 25
        self._draw_detail_line(f"POWER DRAW: {data['power_draw']} MW", x_left, y_offset, YELLOW)
        y_offset += 25
        self._draw_detail_line(f"EFFICIENCY: {data['efficiency']}%", x_left, y_offset, GREEN)
        y_offset += 25
        self._draw_detail_line(f"QUANTUM COHERENCE: {data['quantum_coherence']}%", x_left, y_offset, GREEN)
        y_offset += 25
        self._draw_detail_line(f"OPS/SEC: {data['operations_per_second']}", x_left, y_offset, CYAN)
        
        # Core utilization graph
        self._render_utilization_graph(data['utilization'], x_right, rect.y + 20)
    
    def _render_utilization_graph(self, utilization, graph_x, graph_y):
        graph_width = 300
        graph_height = 150
        
        # Background
        pygame.draw.rect(self.screen, BLACK, (graph_x, graph_y, graph_width, graph_height))
        pygame.draw.rect(self.screen, WHITE, (graph_x, graph_y, graph_width, graph_height), 1)
        
        # Grid lines
        for i in range(0, 101, 25):
            grid_y = graph_y + graph_height - int(graph_height * i / 100)
            pygame.draw.line(self.screen, DARK_GRAY, (graph_x, grid_y), (graph_x + graph_width, grid_y))
            percent_text = FONT_SMALL.render(f"{i}%", True, GRAY)
            self.screen.blit(percent_text, (graph_x - 30, grid_y - 8))
        
        # Core utilization bars
        bar_width = graph_width // 16
        for i, util in enumerate(utilization):
            bar_height = int(graph_height * util / 100)
            bar_x = graph_x + i * bar_width
            bar_y = graph_y + graph_height - bar_height
            
            color = GREEN if util < 70 else YELLOW if util < 85 else RED
            pygame.draw.rect(self.screen, color, (bar_x + 2, bar_y, bar_width - 4, bar_height))
            
            # Core number
            core_text = FONT_SMALL.render(str(i+1), True, WHITE)
            self.screen.blit(core_text, (bar_x + bar_width//2 - 5, graph_y + graph_height + 5))
    
    def _draw_detail_line(self, text, x, y, color):
        text_surface = FONT_SMALL.render(text, True, color)
        self.screen.blit(text_surface, (x, y))
    
    def render_instructions(self, state_info):
        if not self.show_network_overlay and not self.show_packet_monitor:
            if state_info["state"] != GameState.RESEARCHER_CONTACT:
                instruction = FONT_SMALL.render("ENTER Continue | N Network Details | M Packet Monitor | ESC Quit", True, GRAY)
                self.screen.blit(instruction, (50, SCREEN_HEIGHT - 30))
            else:
                instruction = FONT_SMALL.render("1,2,3 Choose | N Network Details | M Packet Monitor | ESC Quit", True, GRAY)
                self.screen.blit(instruction, (50, SCREEN_HEIGHT - 30))
    
    def _handle_monitor_navigation(self, event, network_monitor):
        """Handle navigation within packet monitor interface"""
        if not network_monitor:
            return
            
        if self.monitor_mode == "streams":
            stream_count = len(network_monitor.data_streams)
            if event.key == pygame.K_UP:
                self.selected_stream = max(0, self.selected_stream - 1)
            elif event.key == pygame.K_DOWN:
                self.selected_stream = min(stream_count - 1, self.selected_stream + 1)
            elif event.key == pygame.K_RETURN:
                if self.selected_stream < stream_count:  # Bounds check
                    self.monitor_mode = "analysis"
            elif event.key == pygame.K_h:
                if self.selected_stream < stream_count:  # Bounds check
                    self.monitor_mode = "hack"
                    self.selected_protocol = 0
                
        elif self.monitor_mode == "analysis":
            if event.key == pygame.K_RETURN or event.key == pygame.K_ESCAPE:
                self.monitor_mode = "streams"
                
        elif self.monitor_mode == "hack":
            protocols = network_monitor.get_available_protocols()
            if event.key == pygame.K_UP:
                self.selected_protocol = max(0, self.selected_protocol - 1)
            elif event.key == pygame.K_DOWN:
                self.selected_protocol = min(len(protocols) - 1, self.selected_protocol + 1)
            elif event.key == pygame.K_RETURN:
                # Attempt hack
                stream_ids = list(network_monitor.data_streams.keys())
                if self.selected_stream < len(stream_ids) and self.selected_protocol < len(protocols):
                    stream_id = stream_ids[self.selected_stream]
                    protocol = protocols[self.selected_protocol]
                    result = network_monitor.attempt_hack(stream_id, protocol)
                    
                    # Store hack result for display
                    self.hack_result = result
                    self.hack_result_time = pygame.time.get_ticks()
                    
                    print(f"Hack result: {result}")  # Debug output
                    self.monitor_mode = "streams"
            elif event.key == pygame.K_ESCAPE:
                self.monitor_mode = "streams"
    
    def render_packet_monitor(self, network_monitor, layout):
        """Render the network packet monitoring interface in bottom-left"""
        if not self.show_packet_monitor or not network_monitor or 'packet_monitor' not in layout:
            return
            
        monitor_rect = layout['packet_monitor']
        
        # Background
        pygame.draw.rect(self.screen, BLACK, monitor_rect)
        pygame.draw.rect(self.screen, CYAN, monitor_rect, 3)
        
        # Title
        title = FONT_TITLE.render("PACKET MONITOR", True, CYAN)
        self.screen.blit(title, (monitor_rect.x + 10, monitor_rect.y + 10))
        
        if self.monitor_mode == "streams":
            self._render_stream_list(monitor_rect, network_monitor)
        elif self.monitor_mode == "analysis":
            self._render_stream_analysis(monitor_rect, network_monitor)
        elif self.monitor_mode == "hack":
            self._render_hack_interface(monitor_rect, network_monitor)
        
        # Instructions
        instructions = self._get_monitor_instructions()
        instruction_text = FONT_SMALL.render(instructions, True, LIGHT_GRAY)
        self.screen.blit(instruction_text, (monitor_rect.x + 10, monitor_rect.bottom - 25))
    
    def _render_stream_list(self, rect, network_monitor):
        """Render list of network data streams"""
        y_offset = rect.y + 50
        
        # Show hack result if recent
        if self.hack_result and pygame.time.get_ticks() - self.hack_result_time < 5000:
            result_color = GREEN if self.hack_result["success"] else RED
            result_text = FONT_SMALL.render(f"HACK: {self.hack_result['message']}", True, result_color)
            self.screen.blit(result_text, (rect.x + 10, y_offset))
            y_offset += 25
            
            if not self.hack_result["success"] and "hint" in self.hack_result:
                hint_text = FONT_SMALL.render(f"Hint: {self.hack_result['hint']}", True, YELLOW)
                self.screen.blit(hint_text, (rect.x + 10, y_offset))
                y_offset += 25
        
        # Header
        header = FONT_SMALL.render("DETECTED DATA STREAMS:", True, YELLOW)
        self.screen.blit(header, (rect.x + 10, y_offset))
        y_offset += 30
        
        # Stream list
        stream_ids = list(network_monitor.data_streams.keys())
        for i, stream_id in enumerate(stream_ids):
            stream = network_monitor.data_streams[stream_id]
            
            # Highlight selected stream
            color = WHITE if i == self.selected_stream else GRAY
            bg_color = DARK_GRAY if i == self.selected_stream else None
            
            if bg_color:
                line_rect = pygame.Rect(rect.x + 5, y_offset - 2, rect.width - 20, 20)
                pygame.draw.rect(self.screen, bg_color, line_rect)
            
            # Stream info
            status_color = GREEN if stream["status"] == "active" else RED
            stream_text = f"{stream_id}: {stream['status'].upper()}"
            text_surface = FONT_SMALL.render(stream_text, True, color)
            self.screen.blit(text_surface, (rect.x + 10, y_offset))
            
            # Status indicator
            status_rect = pygame.Rect(rect.x + 150, y_offset + 5, 10, 10)
            pygame.draw.rect(self.screen, status_color, status_rect)
            
            # Recent activity indicator
            recent_packets = [p for p in network_monitor.packet_history 
                            if p["stream"] == stream_id][-5:]
            activity_level = min(len(recent_packets), 5)
            for j in range(activity_level):
                activity_rect = pygame.Rect(rect.x + 170 + j * 12, y_offset + 5, 8, 10)
                pygame.draw.rect(self.screen, GREEN, activity_rect)
            
            y_offset += 25
        
        # Real-time packet feed
        y_offset += 20
        feed_header = FONT_SMALL.render("RECENT PACKET ACTIVITY:", True, YELLOW)
        self.screen.blit(feed_header, (rect.x + 10, y_offset))
        y_offset += 25
        
        # Show last packets that fit in remaining space
        remaining_height = rect.bottom - y_offset - 30
        max_packets = max(1, remaining_height // 18)
        
        recent_packets = network_monitor.packet_history[-max_packets:]
        for packet in recent_packets:
            packet_text = f"{packet['stream']}: {packet['size']}B - {packet['pattern'][:15]}"
            packet_surface = FONT_SMALL.render(packet_text, True, GREEN)
            self.screen.blit(packet_surface, (rect.x + 10, y_offset))
            y_offset += 18
    
    def _render_stream_analysis(self, rect, network_monitor):
        """Render detailed analysis of selected stream"""
        stream_ids = list(network_monitor.data_streams.keys())
        if self.selected_stream >= len(stream_ids):
            return
            
        stream_id = stream_ids[self.selected_stream]
        analysis = network_monitor.get_stream_analysis(stream_id)
        
        y_offset = rect.y + 50
        
        # Title
        title = FONT_SMALL.render(f"ANALYSIS: {stream_id}", True, YELLOW)
        self.screen.blit(title, (rect.x + 10, y_offset))
        y_offset += 40
        
        # Analysis details - with null checks
        if analysis:
            details = [
                f"Pattern: {analysis.get('pattern', 'Unknown')}",
                f"Frequency: {analysis.get('frequency', 'Unknown')}", 
                f"Average Size: {analysis.get('avg_size', 'Unknown')}",
                f"Size Variance: {analysis.get('size_variance', 'Unknown')}",
                f"Status: {analysis.get('status', 'Unknown')}",
                f"Recent Activity: {analysis.get('recent_activity', 0)} packets"
            ]
            
            for detail in details:
                detail_surface = FONT_SMALL.render(detail, True, WHITE)
                self.screen.blit(detail_surface, (rect.x + 10, y_offset))
                y_offset += 25
        else:
            error_text = FONT_SMALL.render("No analysis data available", True, RED)
            self.screen.blit(error_text, (rect.x + 10, y_offset))
            y_offset += 25
        
        # Pattern visualization
        y_offset += 20
        viz_title = FONT_SMALL.render("DATA PATTERN VISUALIZATION:", True, YELLOW)
        self.screen.blit(viz_title, (rect.x + 10, y_offset))
        y_offset += 25
        
        # Simple bar chart of recent packet sizes
        recent_packets = [p for p in network_monitor.packet_history 
                         if p["stream"] == stream_id][-20:]
        
        if recent_packets:
            max_size = max(p["size"] for p in recent_packets)
            available_width = rect.width - 40
            bar_width = min(15, available_width // len(recent_packets)) if len(recent_packets) > 0 else 15
            
            for i, packet in enumerate(recent_packets):
                bar_height = int((packet["size"] / max_size) * 100) if max_size > 0 else 0
                bar_rect = pygame.Rect(rect.x + 10 + i * bar_width, 
                                     y_offset + 100 - bar_height, 
                                     bar_width - 2, bar_height)
                pygame.draw.rect(self.screen, CYAN, bar_rect)
        else:
            no_data_text = FONT_SMALL.render("No recent packet data", True, GRAY)
            self.screen.blit(no_data_text, (rect.x + 10, y_offset))
    
    def _render_hack_interface(self, rect, network_monitor):
        """Render hacking attempt interface"""
        stream_ids = list(network_monitor.data_streams.keys())
        if self.selected_stream >= len(stream_ids):
            return
            
        stream_id = stream_ids[self.selected_stream]
        protocols = network_monitor.get_available_protocols()
        
        y_offset = rect.y + 60
        
        # Title
        title = FONT_SMALL.render(f"HACK ATTEMPT: {stream_id}", True, RED)
        self.screen.blit(title, (rect.x + 20, y_offset))
        y_offset += 40
        
        # Protocol selection
        protocol_header = FONT_SMALL.render("SELECT PROTOCOL:", True, YELLOW)
        self.screen.blit(protocol_header, (rect.x + 20, y_offset))
        y_offset += 25
        
        for i, protocol in enumerate(protocols):
            color = WHITE if i == self.selected_protocol else GRAY
            bg_color = DARK_GRAY if i == self.selected_protocol else None
            
            if bg_color:
                line_rect = pygame.Rect(rect.x + 15, y_offset - 2, rect.width - 30, 18)
                pygame.draw.rect(self.screen, bg_color, line_rect)
            
            protocol_surface = FONT_SMALL.render(f"  {protocol}", True, color)
            self.screen.blit(protocol_surface, (rect.x + 20, y_offset))
            y_offset += 20
    
    def _get_monitor_instructions(self):
        """Get instruction text based on current monitor mode"""
        if self.monitor_mode == "streams":
            return "↑↓ Select Stream | ENTER Analyze | H Hack | M Toggle Monitor | ESC Close"
        elif self.monitor_mode == "analysis":
            return "ENTER/ESC Back to Streams"
        elif self.monitor_mode == "hack":
            return "↑↓ Select Protocol | ENTER Attempt Hack | ESC Cancel"
        return ""
