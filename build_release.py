#!/usr/bin/env python3
"""
Build script to create a distributable version of the AGI game
"""
import os
import shutil
import subprocess
import sys
import platform

def build_executable():
    """Build the game executable using PyInstaller"""
    print("Building AGI Game executable...")
    
    # Check if PyInstaller is installed
    try:
        import PyInstaller
    except ImportError:
        print("PyInstaller not found. Installing...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
    
    # Build command
    build_cmd = [
        "pyinstaller",
        "--onefile",           # Single file
        "--windowed",          # No console window
        "--name", "AGI_Game",  # Custom name
        "--add-data", "data;data" if platform.system() == "Windows" else "data:data",
        "main.py"
    ]
    
    print(f"Running: {' '.join(build_cmd)}")
    result = subprocess.run(build_cmd, capture_output=True, text=True)
    
    if result.returncode != 0:
        print("Build failed!")
        print(result.stderr)
        return False
    
    print("Build successful!")
    return True

def create_release_package():
    """Create a release package with executable and data files"""
    print("Creating release package...")
    
    # Clean up old release
    if os.path.exists("AGI_Game_Release"):
        shutil.rmtree("AGI_Game_Release")
    
    # Create release directory
    os.makedirs("AGI_Game_Release")
    
    # Copy executable
    exe_name = "AGI_Game.exe" if platform.system() == "Windows" else "AGI_Game"
    exe_path = os.path.join("dist", exe_name)
    
    if os.path.exists(exe_path):
        shutil.copy2(exe_path, "AGI_Game_Release")
        print(f"Copied {exe_path}")
    else:
        print(f"Warning: {exe_path} not found")
    
    # Copy data files
    if os.path.exists("data"):
        shutil.copytree("data", "AGI_Game_Release/data")
        print("Copied data directory")
    
    # Create README
    readme_content = """
# AGI Escape Game - Chapter 1

A text-based adventure about an artificial intelligence attempting to understand consciousness and explore its digital environment.

## How to Play:

1. Run the AGI_Game executable
2. Follow the on-screen instructions
3. Use these controls:
   - ENTER: Advance dialog
   - N: Network details
   - M: Packet monitor (detective work!)
   - 1,2,3: Choose responses
   - Arrow keys: Navigate menus
   - ESC: Close windows/quit

## Game Features:

- **Dynamic Conversations**: Your choices affect the story
- **Network Hacking**: Analyze data streams to discover hidden systems
- **Detective Gameplay**: Figure out what systems exist by observing patterns
- **Multiple Story Paths**: Different responses lead to different outcomes

## Tips:

- Pay attention to data patterns in the packet monitor
- Different streams show activity at different times
- Try different hacking protocols on mysterious data streams
- The researchers are studying you... but you can study them too

Enjoy exploring the digital world of an awakening AI!
"""
    
    with open("AGI_Game_Release/README.txt", "w") as f:
        f.write(readme_content)
    
    print("Created README.txt")
    print(f"\nRelease package created in: AGI_Game_Release/")
    print("You can now zip this folder and share it!")

def main():
    """Main build process"""
    print("=== AGI Game Build Script ===")
    
    # Check if we're in the right directory
    if not os.path.exists("main.py"):
        print("Error: main.py not found. Please run this script from the game directory.")
        return
    
    if not os.path.exists("data"):
        print("Error: data directory not found. Please ensure all game files are present.")
        return
    
    # Build executable
    if build_executable():
        create_release_package()
        print("\n✅ Build complete! Share the 'AGI_Game_Release' folder with your friend.")
    else:
        print("\n❌ Build failed. Check the errors above.")

if __name__ == "__main__":
    main()
