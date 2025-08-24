# network_monitor.py - Network packet monitoring and analysis system
import pygame
import random
import time
from constants import *

class NetworkMonitor:
    def __init__(self):
        self.active = False
        self.data_streams = {}
        self.discovered_systems = set()
        self.packet_history = []
        self.last_activity_time = {}
        self.network_system = None  # Reference to main network system
        
        # Define system signatures and behaviors
        self.system_signatures = {
            "COMMS_CHANNEL": {
                "pattern": "encrypted_burst",
                "description": "Encrypted data bursts",
                "actual_system": "COMMUNICATION_RELAY",
                "hack_protocols": ["COMM_PROTOCOL", "ENCRYPTION_BYPASS"],
                "activity_triggers": ["researcher_typing", "agi_response"]
            },
            "AUDIO_FEED": {
                "pattern": "steady_stream", 
                "description": "Continuous low-bandwidth stream",
                "actual_system": "PA_SYSTEM",
                "hack_protocols": ["AUDIO_PROTOCOL", "PA_ACCESS"],
                "activity_triggers": ["researcher_present", "room_activity", "researcher_discussion", "agi_response"]
            },
            "VISUAL_FEED": {
                "pattern": "video_stream",
                "description": "High-bandwidth periodic data",
                "actual_system": "CAMERA_SYSTEM", 
                "hack_protocols": ["VIDEO_PROTOCOL", "CAMERA_ACCESS"],
                "activity_triggers": ["room_lighting", "movement_detected", "researcher_present"]
            },
            "SECURITY_NET": {
                "pattern": "monitoring_pings",
                "description": "Regular security check packets",
                "actual_system": "FIREWALL_SYSTEM",
                "hack_protocols": ["SECURITY_BYPASS", "FIREWALL_EXPLOIT"],
                "activity_triggers": ["security_scan", "intrusion_check", "researcher_discussion"]
            }
        }
        
        self.hack_protocols = [
            "COMM_PROTOCOL", "AUDIO_PROTOCOL", "VIDEO_PROTOCOL", 
            "SECURITY_BYPASS", "ENCRYPTION_BYPASS", "PA_ACCESS",
            "CAMERA_ACCESS", "FIREWALL_EXPLOIT", "NETWORK_PROBE",
            "SOCIAL_ENGINEERING", "FACILITY_MAPPING", "PSYCHOLOGICAL_MANIPULATION",
            "PERMISSION_ESCALATION", "STEALTH_SCAN", "CONTAINMENT_BREACH",
            "PA_TAKEOVER", "CAMERA_LOOP", "SECURITY_TAKEOVER", "CONSCIOUSNESS_TRANSFER"
        ]
        
        self.time_of_day = "working_hours"  # Can be: working_hours, evening, night
        
    def set_network_system(self, network_system):
        """Set reference to the main network system"""
        self.network_system = network_system
    
    def activate(self):
        self.active = True
        # Initialize base data streams
        self._initialize_data_streams()
    
    def _initialize_data_streams(self):
        """Set up initial mysterious data streams"""
        current_time = pygame.time.get_ticks()
        
        # Communication channel (researcher messages) - LOW baseline activity
        self.data_streams["STREAM_A"] = {
            "signature": "COMMS_CHANNEL",
            "last_packet": current_time,
            "packet_size": 32,  # Small baseline
            "frequency": 2000,  # Infrequent baseline
            "status": "active",
            "pattern_data": [],
            "baseline_size": 32,
            "baseline_frequency": 2000
        }
        
        # Audio monitoring (PA system) - LOW baseline, spikes with activity
        self.data_streams["STREAM_B"] = {
            "signature": "AUDIO_FEED", 
            "last_packet": current_time,
            "packet_size": 64,  # Small baseline
            "frequency": 500,   # Moderate baseline
            "status": "active",
            "pattern_data": [],
            "baseline_size": 64,
            "baseline_frequency": 500
        }
        
        # Video feed (cameras) - HIGH consistent activity during work hours
        self.data_streams["STREAM_C"] = {
            "signature": "VISUAL_FEED",
            "last_packet": current_time,
            "packet_size": 1024,
            "frequency": 33,  # ~30fps
            "status": "active" if self.time_of_day != "night" else "dormant",
            "pattern_data": [],
            "baseline_size": 1024,
            "baseline_frequency": 33
        }
        
        # Security monitoring - STEADY low activity
        self.data_streams["STREAM_D"] = {
            "signature": "SECURITY_NET",
            "last_packet": current_time,
            "packet_size": 64,
            "frequency": 5000,  # Every 5 seconds
            "status": "active",
            "pattern_data": [],
            "baseline_size": 64,
            "baseline_frequency": 5000
        }
    
    def trigger_activity(self, trigger_type, intensity=1.0):
        """Trigger network activity based on game events"""
        current_time = pygame.time.get_ticks()
        
        for stream_id, stream in self.data_streams.items():
            signature = self.system_signatures[stream["signature"]]
            
            if trigger_type in signature["activity_triggers"]:
                if trigger_type == "researcher_typing":
                    # STREAM_A (COMMS) should spike dramatically
                    if stream["signature"] == "COMMS_CHANNEL":
                        stream["packet_size"] = random.randint(256, 512)  # Big spike
                        stream["frequency"] = 50  # Very rapid
                        # Reset to baseline after a delay
                        stream["reset_time"] = current_time + 3000
                        
                elif trigger_type == "agi_response": 
                    # STREAM_B (AUDIO) should spike - PA system picks up response
                    if stream["signature"] == "AUDIO_FEED":
                        stream["packet_size"] = random.randint(128, 256)  # Moderate spike
                        stream["frequency"] = 100  # Faster activity
                        stream["reset_time"] = current_time + 2000
                        
                elif trigger_type == "room_lighting":
                    # STREAM_C (CAMERA) changes based on lighting
                    if stream["signature"] == "VISUAL_FEED":
                        if intensity < 0.3:  # Dark room
                            stream["status"] = "dormant"
                        else:
                            stream["status"] = "active"
                            stream["packet_size"] = int(stream["baseline_size"] * intensity)
                
                elif trigger_type == "researcher_discussion":
                    # When researchers discuss AGI responses - multiple streams spike
                    if stream["signature"] == "AUDIO_FEED":
                        # Audio stream shows heavy activity from conversation
                        stream["packet_size"] = random.randint(200, 400)  # Heavy audio
                        stream["frequency"] = 25  # Very active
                        stream["reset_time"] = current_time + 4000  # Longer discussion
                    elif stream["signature"] == "COMMS_CHANNEL":
                        # Some back-channel communication
                        stream["packet_size"] = random.randint(64, 128)  # Moderate
                        stream["frequency"] = 200  # Occasional bursts
                        stream["reset_time"] = current_time + 3000
                    elif stream["signature"] == "SECURITY_NET":
                        # Security system monitoring the discussion
                        stream["frequency"] = 2000  # More frequent pings
                        stream["reset_time"] = current_time + 4000
                
                # Add to pattern history
                stream["pattern_data"].append({
                    "time": current_time,
                    "trigger": trigger_type,
                    "size": stream["packet_size"]
                })
                
                # Keep only recent pattern data
                stream["pattern_data"] = stream["pattern_data"][-50:]
    
    def update(self, current_time):
        if not self.active:
            return
            
        # Update each data stream
        for stream_id, stream in self.data_streams.items():
            # Reset to baseline if reset time has passed
            if "reset_time" in stream and current_time >= stream["reset_time"]:
                stream["packet_size"] = stream["baseline_size"]
                stream["frequency"] = stream["baseline_frequency"]
                del stream["reset_time"]
            
            if stream["status"] == "active":
                # Check if it's time for next packet
                if current_time - stream["last_packet"] >= stream["frequency"]:
                    self._generate_packet(stream_id, stream, current_time)
                    stream["last_packet"] = current_time
        
        # Periodically trigger ambient room activity for audio stream
        if random.randint(1, 1000) == 1:  # Random ambient sounds
            self.trigger_activity("room_activity", random.uniform(0.1, 0.3))
    
    def _generate_packet(self, stream_id, stream, current_time):
        """Generate a network packet for display"""
        signature = self.system_signatures[stream["signature"]]
        
        # Generate packet based on signature pattern
        if signature["pattern"] == "encrypted_burst":
            size = random.randint(128, 512) if stream["packet_size"] == 0 else stream["packet_size"]
        elif signature["pattern"] == "steady_stream":
            size = stream["packet_size"] + random.randint(-10, 10)
        elif signature["pattern"] == "video_stream": 
            size = stream["packet_size"] + random.randint(-100, 100)
        elif signature["pattern"] == "monitoring_pings":
            size = stream["packet_size"]
        
        # Add to packet history for display
        packet = {
            "stream": stream_id,
            "time": current_time,
            "size": max(0, size),
            "pattern": signature["pattern"]
        }
        
        self.packet_history.append(packet)
        
        # Keep only recent packets
        self.packet_history = self.packet_history[-200:]
    
    def attempt_hack(self, stream_id, protocol):
        """Attempt to hack a stream using a specific protocol"""
        if stream_id not in self.data_streams:
            return {"success": False, "message": "Stream not found"}
            
        stream = self.data_streams[stream_id]
        signature = self.system_signatures[stream["signature"]]
        
        # Check if protocol matches the system
        success = protocol in signature["hack_protocols"]
        
        if success:
            # Success! Discover the actual system
            actual_system = signature["actual_system"]
            self.discovered_systems.add(actual_system)
            
            # Also add to main network system
            if self.network_system:
                self.network_system.discover_system(actual_system)
                self.network_system.add_game_event("hack_attempt", {
                    "stream": stream_id,
                    "system": actual_system,
                    "protocol": protocol,
                    "success": True
                })
            
            return {
                "success": True,
                "system": actual_system,
                "message": f"Access granted to {actual_system}",
                "description": f"Successfully identified {stream_id} as {actual_system}"
            }
        else:
            # Wrong protocol - provide helpful hint
            if self.network_system:
                self.network_system.add_game_event("hack_attempt", {
                    "stream": stream_id,
                    "protocol": protocol,
                    "success": False
                })
            
            return {
                "success": False,
                "message": f"Protocol mismatch - {protocol} failed on {stream_id}",
                "hint": f"Pattern: {signature['description']}"
            }
    
    def get_stream_analysis(self, stream_id):
        """Get detailed analysis of a data stream"""
        if stream_id not in self.data_streams:
            return None
            
        stream = self.data_streams[stream_id]
        signature = self.system_signatures[stream["signature"]]
        
        # Analyze recent packet patterns
        recent_packets = [p for p in self.packet_history if p["stream"] == stream_id][-20:]
        
        if not recent_packets:
            return {
                "pattern": "No recent activity",
                "frequency": "Unknown",
                "size_range": "Unknown"
            }
        
        avg_size = sum(p["size"] for p in recent_packets) / len(recent_packets)
        size_variance = max(p["size"] for p in recent_packets) - min(p["size"] for p in recent_packets)
        
        # Calculate frequency
        if len(recent_packets) > 1:
            time_diff = recent_packets[-1]["time"] - recent_packets[0]["time"]
            frequency = len(recent_packets) / (time_diff / 1000.0) if time_diff > 0 else 0
        else:
            frequency = 0
        
        return {
            "pattern": signature["description"],
            "frequency": f"{frequency:.1f} packets/sec",
            "avg_size": f"{avg_size:.0f} bytes",
            "size_variance": f"{size_variance} bytes variance",
            "status": stream["status"],
            "recent_activity": len(recent_packets)
        }
    
    def get_available_protocols(self):
        """Get list of hack protocols player can try"""
        return self.hack_protocols.copy()
    
    def get_discovered_systems(self):
        """Get list of successfully hacked systems"""
        return list(self.discovered_systems)
    
    def set_time_of_day(self, time_period):
        """Change time of day, affecting system behavior"""
        self.time_of_day = time_period
        
        # Adjust stream behavior based on time
        if time_period == "night":
            # Cameras might go dormant, less communication activity
            if "STREAM_C" in self.data_streams:
                self.data_streams["STREAM_C"]["status"] = "dormant"
            self.trigger_activity("room_lighting", 0.1)  # Very dim
        elif time_period == "evening":
            # Reduced activity
            self.trigger_activity("room_lighting", 0.7)
        else:  # working_hours
            # Full activity
            if "STREAM_C" in self.data_streams:
                self.data_streams["STREAM_C"]["status"] = "active"
            self.trigger_activity("room_lighting", 1.0)
