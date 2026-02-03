"""
Demo of the gem validate CLI command.
"""

import subprocess
import sys


def demo_cli_validation():
    """Demonstrate the gem validate CLI command."""
    
    print("=== Gem CLI Validation Demo ===")
    print()
    
    # Example 1: Valid contract
    print("1. Valid Contract File:")
    print("$ gem validate test_valid_contract.gem")
    result = subprocess.run([sys.executable, "-m", "cli.validate", "test_valid_contract.gem"], 
                          capture_output=True, text=True, cwd="/home/roonakyadav_/Gem")
    print(result.stdout)
    print(f"Exit code: {result.returncode}")
    print()
    
    # Example 2: Invalid contract
    print("2. Invalid Contract File:")
    print("$ gem validate test_invalid_contract.gem")
    result = subprocess.run([sys.executable, "-m", "cli.validate", "test_invalid_contract.gem"], 
                          capture_output=True, text=True, cwd="/home/roonakyadav_/Gem")
    print(result.stdout)
    print(f"Exit code: {result.returncode}")
    print()
    
    # Example 3: Multiple contracts
    print("3. Multiple Contracts File:")
    print("$ gem validate test_multiple_contracts.gem")
    result = subprocess.run([sys.executable, "-m", "cli.validate", "test_multiple_contracts.gem"], 
                          capture_output=True, text=True, cwd="/home/roonakyadav_/Gem")
    print(result.stdout)
    print(f"Exit code: {result.returncode}")
    print()
    
    # Example 4: Help message
    print("4. Help Message:")
    print("$ gem validate")
    result = subprocess.run([sys.executable, "-m", "cli.validate"], 
                          capture_output=True, text=True, cwd="/home/roonakyadav_/Gem")
    print(result.stdout)
    print()
    
    print("=== Summary ===")
    print("The gem validate command:")
    print("- Loads contract files")
    print("- Parses all contracts inside")
    print("- Runs static validation on each contract")
    print("- Shows clear, human-readable output")
    print("- Returns appropriate exit codes (0 for success, 1 for failure)")
    print("- Groups errors by contract")
    print("- No stack traces or Python exceptions leak to user")


if __name__ == "__main__":
    demo_cli_validation()