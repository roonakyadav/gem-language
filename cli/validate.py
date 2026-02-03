"""
CLI validation command for Gem contracts.
"""

import sys
from gem import validate_contract_file as gem_validate_contract_file
from colorama import init, Fore, Style


def validate_file(file_path):
    """
    Validate a Gem contract file using the public API.
    
    Args:
        file_path (str): Path to the .gem file
        
    Returns:
        int: Exit code (0 for success, 1 for validation errors)
    """
    # Initialize colorama
    init(autoreset=True)
    
    # Check if file has .gem extension
    if not file_path.endswith('.gem'):
        print(Fore.YELLOW + f"Warning: File '{file_path}' does not have .gem extension")
    
    # Use the public API for validation
    result = gem_validate_contract_file(file_path)
    
    # Display results
    print(f"\nValidating {result.contracts_validated} contract(s) from '{file_path}':")
    print("=" * 50)
    
    if result.success:
        print(Fore.GREEN + f"✓ All contracts are valid")
        if result.warnings:
            print(Fore.YELLOW + "Warnings:")
            for warning in result.warnings:
                print(f"  - {warning}")
    else:
        # Group errors by contract for better display
        contract_errors = {}
        for error in result.errors:
            if error.contract_name not in contract_errors:
                contract_errors[error.contract_name] = []
            contract_errors[error.contract_name].append(error)
        
        for contract_name, errors in contract_errors.items():
            print(Fore.RED + f"✗ Contract '{contract_name}' is invalid")
            print("  Errors:")
            for error in errors:
                print(f"    - {error.message}")
            print()
        
        if result.warnings:
            print(Fore.YELLOW + "Warnings:")
            for warning in result.warnings:
                print(f"  - {warning}")
    
    # Summary
    if result.success:
        print(f"\nSummary: {result.contracts_validated}/{result.contracts_validated} contracts are valid")
    else:
        valid_count = result.contracts_validated - len(set(error.contract_name for error in result.errors))
        print(f"\nSummary: {valid_count}/{result.contracts_validated} contracts are valid")
    
    return 0 if result.success else 1


def main():
    """Main entry point for the validate command."""
    if len(sys.argv) != 2:
        print("Usage: gem validate <file.gem>")
        print("Validate a Gem contract file without execution.")
        return 1
    
    file_path = sys.argv[1]
    return validate_file(file_path)


if __name__ == "__main__":
    sys.exit(main())