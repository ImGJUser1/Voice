# main.py - Hi Jamme 2.0 Pro Final Version
import sys
import os
import logging
import tkinter as tk
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Setup logging
os.makedirs('data/logs', exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('data/logs/hijamme.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

def show_splash_screen():
    """Show a welcome splash screen"""
    splash = tk.Tk()
    splash.title("Hi Jamme Pro")
    splash.geometry("400x200")
    splash.configure(bg='#000000')
    splash.overrideredirect(True)  # Remove window decorations
    
    # Center the window
    splash.update_idletasks()
    x = (splash.winfo_screenwidth() // 2) - (400 // 2)
    y = (splash.winfo_screenheight() // 2) - (200 // 2)
    splash.geometry(f"400x200+{x}+{y}")
    
    # Splash content
    tk.Label(
        splash, 
        text="🚀 Hi Jamme Pro", 
        font=("Segoe UI", 20, "bold"), 
        fg="#00ff88", 
        bg="#000000"
    ).pack(pady=20)
    
    tk.Label(
        splash, 
        text="Your Personal AI Assistant", 
        font=("Segoe UI", 12), 
        fg="#00ff88", 
        bg="#000000"
    ).pack(pady=5)
    
    tk.Label(
        splash, 
        text="Initializing...", 
        font=("Segoe UI", 10), 
        fg="#cccccc", 
        bg="#000000"
    ).pack(pady=20)
    
    progress = tk.Label(
        splash, 
        text="▰▰▰▰▰▰▰▰▰▰", 
        font=("Segoe UI", 12), 
        fg="#00ff88", 
        bg="#000000"
    )
    progress.pack()
    
    splash.update()
    return splash

def safe_destroy_splash(splash):
    """Safely destroy splash screen, ignoring TclError"""
    if splash:
        try:
            splash.destroy()
        except tk.TclError:
            pass  # Window already destroyed or invalid state

def main():
    """Main entry point for Hi Jamme Pro"""
    splash = None
    try:
        # Show splash screen
        splash = show_splash_screen()
        
        # Ensure data directories exist
        from utils.config import ConfigManager
        ConfigManager.ensure_directories()
        
        print("┌────────────────────────────────────────┐")
        print("│           🚀 Hi Jamme 2.0 Pro          │")
        print("│      Your Personal AI Assistant        │")
        print("└────────────────────────────────────────┘")
        print("📁 Project structure verified")
        print("🔧 Initializing systems...")
        
        # Import and start the assistant
        from core.assistant import HiJammePro
        
        safe_destroy_splash(splash)
        splash = None  # Clear reference
        
        print("🎯 Starting assistant...")
        app = HiJammePro()
        print("✅ Assistant initialized successfully!")
        print("\n💡 Tip: You can personalize my name during setup!")
        print("   I can be Chitti, Jarvis, Friday, or any name you choose!")
        print("\n" + "="*50)
        
        app.run()
        
    except KeyboardInterrupt:
        safe_destroy_splash(splash)
        print("\n👋 Shutting down Hi Jamme Pro...")
        print("Thank you for using Hi Jamme Pro! 👋")
        sys.exit(0)
        
    except ImportError as e:
        safe_destroy_splash(splash)
        print(f"❌ Import Error: {e}")
        print("💡 Make sure all dependencies are installed:")
        print("   pip install -r requirements.txt")
        logging.exception("Import error:")
        sys.exit(1)
        
    except Exception as e:
        safe_destroy_splash(splash)
        print(f"❌ Failed to start Hi Jamme Pro: {e}")
        print("🔧 Check the logs at data/logs/hijamme.log for details")
        logging.exception("Startup error:")
        
        # Show error dialog if GUI is available
        try:
            root = tk.Tk()
            root.withdraw()  # Hide main window
            from tkinter import messagebox
            messagebox.showerror(
                "Startup Error", 
                f"Failed to start Hi Jamme Pro:\n\n{str(e)}\n\n"
                "Check data/logs/hijamme.log for details."
            )
            root.destroy()
        except:
            pass
            
        sys.exit(1)

if __name__ == "__main__":
    main()