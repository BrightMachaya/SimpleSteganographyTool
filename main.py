import sys
import os

# Add current directory to path for module imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from dependencies import ensure_dependencies
from gui import SteganographyApp

def main():
    """Main function with dependency checking"""
    try:
        # Check and install dependencies
        print("=" * 60)
        print("Simple File Steganography Tool")
        print("=" * 60)
        
        if ensure_dependencies():
            print("\nStarting application...")
            print("=" * 60)
            
            # Import tkinter here after dependencies are checked
            import tkinter as tk
            
            # Create and run the application
            root = tk.Tk()
            app = SteganographyApp(root)
            root.mainloop()
        else:
            print("Failed to install dependencies. Please install them manually.")
            input("Press Enter to exit...")
            
    except Exception as e:
        print(f"Application error: {e}")
        input("Press Enter to exit...")

if __name__ == "__main__":
    main()