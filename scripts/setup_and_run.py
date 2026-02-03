#!/usr/bin/env python3
"""
Setup and run script for the Gem programming language.
Automatically creates virtual environment, installs dependencies, and starts the REPL.
"""

import os
import sys
import subprocess
import platform
from pathlib import Path


def print_status(message):
    """Print status message with consistent formatting."""
    print(f"[Gem Setup] {message}")


def check_venv_exists():
    """Check if virtual environment exists."""
    venv_path = Path("venv")
    return venv_path.exists() and venv_path.is_dir()


def create_virtual_environment():
    """Create virtual environment."""
    print_status("Creating virtual environment...")
    try:
        subprocess.run([sys.executable, "-m", "venv", "venv"], check=True)
        print_status("Virtual environment created successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print_status(f"Failed to create virtual environment: {e}")
        return False


def get_python_executable():
    """Get the path to the virtual environment's Python executable."""
    if platform.system() == "Windows":
        return Path("venv/Scripts/python.exe")
    else:
        return Path("venv/bin/python")


def activate_virtual_environment():
    """Set up the environment to use the virtual environment."""
    python_exe = get_python_executable()
    
    if not python_exe.exists():
        print_status(f"Virtual environment Python executable not found: {python_exe}")
        return False, None
    
    # Add the virtual environment's bin directory to PATH
    venv_bin = python_exe.parent
    os.environ["PATH"] = str(venv_bin) + os.pathsep + os.environ["PATH"]
    
    # Set the VIRTUAL_ENV environment variable
    os.environ["VIRTUAL_ENV"] = str(Path("venv").absolute())
    
    print_status("Environment configured to use virtual environment!")
    return True, str(python_exe)


def install_dependencies(python_exe):
    """Install dependencies using the virtual environment's Python."""
    if not Path("requirements.txt").exists():
        print_status("requirements.txt not found!")
        return False
    
    print_status("Installing dependencies...")
    try:
        # Use the virtual environment's Python to install colorama
        subprocess.run([python_exe, "-m", "pip", "install", "colorama"], check=True)
        print_status("Dependencies installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print_status(f"Failed to install dependencies: {e}")
        return False


def run_repl(python_exe):
    """Run the Gem REPL using the virtual environment's Python."""
    print_status("Starting Gem REPL...")
    print_status("========================================")
    
    try:
        subprocess.run([python_exe, "main.py"], check=True)
        return True
    except subprocess.CalledProcessError as e:
        print_status(f"Failed to run REPL: {e}")
        return False


def main():
    """Main setup and run function."""
    print_status("Starting Gem setup and run process...")
    print_status(f"Platform: {platform.system()}")
    print_status(f"Python version: {sys.version}")
    
    # Step 1: Check if virtual environment exists
    if not check_venv_exists():
        print_status("Virtual environment not found.")
        if not create_virtual_environment():
            print_status("Setup failed!")
            return False
    else:
        print_status("Virtual environment already exists.")
    
    # Step 2: Configure environment to use virtual environment
    success, python_exe = activate_virtual_environment()
    if not success:
        print_status("Setup failed!")
        return False
    
    # Step 3: Install dependencies
    if not install_dependencies(python_exe):
        print_status("Setup failed!")
        return False
    
    # Step 4: Run the REPL
    return run_repl(python_exe)


if __name__ == "__main__":
    success = main()
    if success:
        print_status("Gem REPL exited successfully!")
    else:
        print_status("Something went wrong during setup or execution!")
        sys.exit(1)