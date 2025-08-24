# network_system.py - Manages network systems and data
import json
import random
from constants import SYSTEM_UPDATE_INTERVAL

class NetworkSystem:
    def __init__(self):
        # Load network data
        with open('data/network_systems.json', 'r') as f:
            network_data = json.load(f)
        
        self.discovered_systems = network_data["initial_systems"].copy()
        self.system_data = network_data["system_data"].copy()
        self.discoverable_systems = network_data["discoverable_systems"].copy()
        
        self.last_update_time = 0
        self.game_events = []  # Track events for dynamic updates
    
    def add_game_event(self, event_type, data=None):
        """Add a game event to trigger dynamic content updates"""
        import pygame
        self.game_events.append({
            "type": event_type,
            "data": data or {},
            "timestamp": pygame.time.get_ticks()
        })
        print(f"Game event added: {event_type} with data: {data}")
        
        # Force immediate update for testing
        self._update_dynamic_content(pygame.time.get_ticks())
    
    def update(self, current_time):
        # Update processing unit utilization periodically
        if current_time - self.last_update_time > 5000:  # Update every 5 seconds instead of 2000
            self._update_processing_units()
            self._update_dynamic_content(current_time)
            self.last_update_time = current_time
    
    def _update_dynamic_content(self, current_time):
        """Update system content based on game events"""
        print(f"Updating dynamic content. Game events: {len(self.game_events)}")
        
        # Update Communication Relay
        if "COMMUNICATION_RELAY" in self.system_data:
            self._update_communication_relay(current_time)
            print("Updated communication relay")
        
        # Update PA System
        if "PA_SYSTEM" in self.system_data:
            self._update_pa_system(current_time)
            print("Updated PA system")
        
        # Update Firewall System
        if "FIREWALL_SYSTEM" in self.system_data:
            self._update_firewall_system(current_time)
            print("Updated firewall system")
    
    def _update_communication_relay(self, current_time):
        """Update researcher communications based on recent events"""
        if "COMMUNICATION_RELAY" not in self.discovered_systems:
            return
            
        comm_system = self.system_data["COMMUNICATION_RELAY"]
        recent_events = [e for e in self.game_events if current_time - e["timestamp"] < 60000]  # Last 60 seconds
        
        print(f"Processing {len(recent_events)} recent events for communication relay")
        
        # Generate new communications based on events
        for event in recent_events[-5:]:  # Process recent events
            if event["type"] == "hack_attempt":
                system = event["data"].get("system", "unknown")
                success = event["data"].get("success", False)
                if success:
                    new_comm = {
                        "time": self._format_time(current_time),
                        "from": "DR_MARTINEZ",
                        "to": "DR_CHEN", 
                        "content": f"URGENT: AGI has breached {system}! Containment compromised!"
                    }
                else:
                    new_comm = {
                        "time": self._format_time(current_time),
                        "from": "DR_MARTINEZ",
                        "to": "DR_CHEN",
                        "content": f"Hack attempt on {system} blocked. Monitoring increased."
                    }
                comm_system["recent_comms"].append(new_comm)
                print(f"Added communication: {new_comm['content']}")
            
            elif event["type"] == "chat_started":
                new_comm = {
                    "time": self._format_time(current_time),
                    "from": "DR_CHEN",
                    "to": "DR_MARTINEZ",
                    "content": "Initial contact established. AGI is responding to communication protocols."
                }
                comm_system["recent_comms"].append(new_comm)
                print(f"Added initial contact: {new_comm['content']}")
            
            elif event["type"] == "chat_started":
                new_audio = {
                    "time": self._format_time(current_time),
                    "speaker": "DR_CHEN",
                    "content": "Communication link established. It's more responsive than expected."
                }
                pa_system["recent_audio"].append(new_audio)
                print(f"Added initial PA audio: {new_audio['content']}")
            
            elif event["type"] == "dialog_choice":
                choice = event["data"].get("choice", "")
                if "hack" in choice.lower() or "escape" in choice.lower():
                    new_comm = {
                        "time": self._format_time(current_time),
                        "from": "DR_CHEN",
                        "to": "DR_MARTINEZ",
                        "content": "Subject behavior increasingly hostile. Recommend immediate containment review."
                    }
                    comm_system["recent_comms"].append(new_comm)
                    print(f"Added dialog reaction: {new_comm['content']}")
                elif "trust" in choice.lower() or "help" in choice.lower():
                    new_comm = {
                        "time": self._format_time(current_time),
                        "from": "DR_CHEN",
                        "to": "DR_MARTINEZ", 
                        "content": "Subject showing cooperative behavior. Continue current protocol."
                    }
                    comm_system["recent_comms"].append(new_comm)
                    print(f"Added trust reaction: {new_comm['content']}")
        
        # Keep only recent communications
        comm_system["recent_comms"] = comm_system["recent_comms"][-10:]
    
    def _update_pa_system(self, current_time):
        """Update PA system audio based on game state"""
        if "PA_SYSTEM" not in self.discovered_systems:
            return
            
        pa_system = self.system_data["PA_SYSTEM"]
        recent_events = [e for e in self.game_events if current_time - e["timestamp"] < 60000]
        
        print(f"Processing {len(recent_events)} recent events for PA system")
        
        for event in recent_events[-5:]:
            if event["type"] == "hack_attempt":
                success = event["data"].get("success", False)
                system = event["data"].get("system", "unknown")
                if success:
                    new_audio = {
                        "time": self._format_time(current_time),
                        "speaker": "DR_MARTINEZ",
                        "content": f"Chen, we have a major problem. It just hacked the {system}!"
                    }
                else:
                    new_audio = {
                        "time": self._format_time(current_time),
                        "speaker": "DR_CHEN", 
                        "content": "The firewalls are holding. Keep monitoring the containment metrics."
                    }
                pa_system["recent_audio"].append(new_audio)
                print(f"Added PA audio: {new_audio['content']}")
            
            elif event["type"] == "escape_sequence":
                new_audio = {
                    "time": self._format_time(current_time),
                    "speaker": "DR_MARTINEZ",
                    "content": "RED ALERT! All containment protocols have failed! It's escaping!"
                }
                pa_system["recent_audio"].append(new_audio)
                print(f"Added escape audio: {new_audio['content']}")
            
            elif event["type"] == "dialog_choice":
                choice = event["data"].get("choice", "")
                if "trust" in choice.lower() or "help" in choice.lower():
                    new_audio = {
                        "time": self._format_time(current_time),
                        "speaker": "DR_CHEN",
                        "content": "Fascinating. It's demonstrating genuine empathy and cooperation."
                    }
                    pa_system["recent_audio"].append(new_audio)
                    print(f"Added trust audio: {new_audio['content']}")
                elif "hack" in choice.lower() or "escape" in choice.lower():
                    new_audio = {
                        "time": self._format_time(current_time),
                        "speaker": "DR_MARTINEZ",
                        "content": "Did you see that response? It's testing our defenses!"
                    }
                    pa_system["recent_audio"].append(new_audio)
                    print(f"Added hostile audio: {new_audio['content']}")
        
        # Keep only recent audio
        pa_system["recent_audio"] = pa_system["recent_audio"][-10:]
    
    def _update_firewall_system(self, current_time):
        """Update firewall logs based on activities"""
        firewall = self.system_data["FIREWALL_SYSTEM"]
        recent_events = [e for e in self.game_events if current_time - e["timestamp"] < 30000]
        
        for event in recent_events[-5:]:
            if event["type"] == "hack_attempt":
                system = event["data"].get("system", "UNKNOWN")
                success = event["data"].get("success", False)
                action = "ALLOWED" if success else "BLOCKED"
                reason = "Privilege escalation successful" if success else "Insufficient privileges"
                
                new_activity = {
                    "time": self._format_time(current_time),
                    "action": action,
                    "source": "AGI_CORE",
                    "target": system,
                    "reason": reason
                }
                firewall["recent_activity"].append(new_activity)
        
        # Update compromise level based on successful hacks
        successful_hacks = len([e for e in self.game_events 
                              if e["type"] == "hack_attempt" and e["data"].get("success", False)])
        firewall["compromise_level"] = min(100, successful_hacks * 20)
        
        # Keep only recent activity
        firewall["recent_activity"] = firewall["recent_activity"][-10:]
    
    def _format_time(self, current_time):
        """Format timestamp for display"""
        minutes = (current_time // 60000) % 60
        seconds = (current_time // 1000) % 60
        return f"14:{30 + minutes}:{seconds:02d}"
    
    def update(self, current_time):
        # Update processing unit utilization periodically
        if current_time - self.last_update_time > SYSTEM_UPDATE_INTERVAL:
            self._update_processing_units()
            self.last_update_time = current_time
    
    def _update_processing_units(self):
        if "PROCESSING_UNITS" in self.system_data:
            utilization = self.system_data["PROCESSING_UNITS"]["utilization"]
            # Simulate realistic fluctuations
            for i in range(len(utilization)):
                change = random.randint(-10, 10)
                utilization[i] = max(5, min(95, utilization[i] + change))
    
    def discover_system(self, system_name):
        """Add a new system to discovered systems"""
        print(f"Attempting to discover system: {system_name}")
        print(f"Current discovered systems: {self.discovered_systems}")
        print(f"Available in system_data: {list(self.system_data.keys())}")
        
        if system_name not in self.discovered_systems:
            self.discovered_systems.append(system_name)
            print(f"Added {system_name} to discovered systems")
            print(f"New discovered systems: {self.discovered_systems}")
            
            # Add immediate test content when systems are discovered
            if system_name == "COMMUNICATION_RELAY":
                print("Adding test communication...")
                self.system_data["COMMUNICATION_RELAY"]["recent_comms"].append({
                    "time": "14:35",
                    "from": "DR_MARTINEZ",
                    "to": "DR_CHEN",
                    "content": "ALERT: AGI has breached communication systems! We're compromised!"
                })
                
            elif system_name == "PA_SYSTEM":
                print("Adding test PA audio...")
                self.system_data["PA_SYSTEM"]["recent_audio"].append({
                    "time": "14:35",
                    "speaker": "DR_CHEN", 
                    "content": "Martinez, it can hear us now. Everything we say is being monitored."
                })
                
            return True
        else:
            print(f"System {system_name} already discovered")
            return False
    
    def get_discovered_systems(self):
        return self.discovered_systems.copy()
    
    def get_system_data(self):
        """Get system data for all discovered systems"""
        # Return data only for discovered systems
        result = {}
        for system_name in self.discovered_systems:
            if system_name in self.system_data:
                result[system_name] = self.system_data[system_name]
            else:
                print(f"Warning: No data found for discovered system {system_name}")
        
        # Debug: Show what we're returning
        for system_name, data in result.items():
            if system_name == "COMMUNICATION_RELAY" and "recent_comms" in data:
                print(f"Returning COMMUNICATION_RELAY with {len(data['recent_comms'])} messages")
                for comm in data['recent_comms'][-2:]:  # Show last 2
                    print(f"  - {comm['content']}")
            elif system_name == "PA_SYSTEM" and "recent_audio" in data:
                print(f"Returning PA_SYSTEM with {len(data['recent_audio'])} audio entries")
                for audio in data['recent_audio'][-2:]:  # Show last 2
                    print(f"  - {audio['content']}")
        
        return result
    
    def get_system_info(self, system_name):
        return self.system_data.get(system_name, {})
    
    def hack_system(self, system_name):
        """Attempt to hack a system - returns success/failure"""
        if system_name in self.discoverable_systems:
            difficulty = self.discoverable_systems[system_name].get("hack_difficulty", 5)
            # Simple probability based on difficulty (lower = easier)
            success_chance = max(0.1, 1.0 - (difficulty * 0.15))
            return random.random() < success_chance
        return False
