import sys
import subprocess
import importlib

# Required packages
REQUIRED_PACKAGES = {
    'pillow': 'PIL',  # For image processing if needed in future
}

def install_package(package_name, import_name=None):
    """Install a package using pip"""
    if import_name is None:
        import_name = package_name
    
    try:
        print(f"Installing {package_name}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", package_name])
        print(f"✓ {package_name} installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Failed to install {package_name}: {e}")
        return False

def check_and_install_dependencies():
    """Check if all required packages are installed, install if missing"""
    missing_packages = []
    
    print("Checking dependencies...")
    
    for pip_name, import_name in REQUIRED_PACKAGES.items():
        try:
            importlib.import_module(import_name)
            print(f"✓ {pip_name} is installed")
        except ImportError:
            print(f"✗ {pip_name} is missing")
            missing_packages.append((pip_name, import_name))
    
    if missing_packages:
        print(f"\nInstalling {len(missing_packages)} missing packages...")
        success_count = 0
        
        for pip_name, import_name in missing_packages:
            if install_package(pip_name, import_name):
                success_count += 1
        
        if success_count == len(missing_packages):
            print("\n✓ All dependencies installed successfully!")
            return True
        else:
            print(f"\n⚠ Some packages failed to install. {success_count}/{len(missing_packages)} installed.")
            return False
    else:
        print("\n✓ All dependencies are already installed!")
        return True

def ensure_dependencies():
    """Ensure all dependencies are available"""
    try:
        # Standard library imports (should always be available)
        import os
        import threading
        import hashlib
        import struct
        import tkinter as tk
        from tkinter import ttk, filedialog, messagebox
        
        # Check and install external dependencies
        if not check_and_install_dependencies():
            print("Some dependencies could not be installed automatically.")
            print("Please install them manually: pip install pillow")
            return False
            
        return True
        
    except ImportError as e:
        print(f"Import error: {e}")
        print("Please install the required packages manually: pip install pillow")
        return False