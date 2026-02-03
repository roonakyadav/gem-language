"""
Test cases for the gem validate CLI command.
"""

import pytest
import subprocess
import sys
import os
from pathlib import Path


def run_cli_validation(file_path):
    """Run the gem validate CLI command and return (exit_code, stdout, stderr)."""
    cmd = [sys.executable, "-m", "cli.validate", file_path]
    result = subprocess.run(cmd, capture_output=True, text=True, cwd="/home/roonakyadav_/Gem")
    return result.returncode, result.stdout, result.stderr


def test_valid_contract_file():
    """Test that a valid contract file passes validation."""
    exit_code, stdout, stderr = run_cli_validation("tests/test_valid_contract.gem")
    
    # Should exit with code 0 (success)
    assert exit_code == 0
    
    # Should contain success message
    assert "✓ All contracts are valid" in stdout
    
    # Should not contain error messages
    assert "✗ Contract" not in stdout


def test_invalid_contract_file():
    """Test that an invalid contract file fails validation."""
    exit_code, stdout, stderr = run_cli_validation("tests/test_invalid_contract.gem")
    
    # Should exit with code 1 (failure)
    assert exit_code == 1
    
    # Should contain error messages
    assert "✗ Contract 'InvalidContract' is invalid" in stdout
    assert "✗ Contract 'AnotherInvalid' is invalid" in stdout
    
    # Should show specific error details
    assert "Unknown symbol 'subscription'" in stdout
    assert "Duplicate input names" in stdout


def test_multiple_contracts_file():
    """Test that a file with multiple contracts validates all contracts."""
    exit_code, stdout, stderr = run_cli_validation("tests/test_multiple_contracts.gem")
    
    # Should exit with code 0 (success - all contracts are valid)
    assert exit_code == 0
    
    # Should show validation for both contracts
    assert "✓ All contracts are valid" in stdout
    
    # Should show summary
    assert "Summary: 2/2 contracts are valid" in stdout


def test_nonexistent_file():
    """Test that nonexistent file returns appropriate error."""
    exit_code, stdout, stderr = run_cli_validation("nonexistent.gem")
    
    # Should exit with code 1 (failure)
    assert exit_code == 1
    
    # Should contain error message
    assert "not found" in stdout


def test_empty_file():
    """Test that empty file returns appropriate error."""
    # Create empty test file
    empty_file = Path("tests/test_empty.gem")
    empty_file.write_text("")
    
    try:
        exit_code, stdout, stderr = run_cli_validation("tests/test_empty.gem")
        
        # Should exit with code 1 (failure)
        assert exit_code == 1
        
        # Should contain error message
        assert "empty" in stdout
    finally:
        # Clean up
        empty_file.unlink()


def test_file_without_gem_extension():
    """Test that file without .gem extension works but shows warning."""
    # Create test file without .gem extension
    test_file = Path("/home/roonakyadav_/Gem/test_without_extension")
    test_file.write_text('''
contract TestContract {
  intent: Test contract
  inputs: userId
  guarantees:
    userId > 0
}
''')
    
    try:
        exit_code, stdout, stderr = run_cli_validation("test_without_extension")
        
        # Should exit with code 0 (success)
        assert exit_code == 0
        
        # Should show warning about missing extension
        assert "Warning: File 'test_without_extension' does not have .gem extension" in stdout
        
        # Should still validate successfully
        assert "✓ All contracts are valid" in stdout
    finally:
        # Clean up
        test_file.unlink()


def test_no_contracts_in_file():
    """Test that file without contracts returns appropriate error."""
    # Create file with no contracts
    no_contract_file = Path("tests/test_no_contracts.gem")
    no_contract_file.write_text("# Just a comment\n# Another comment")
    
    try:
        exit_code, stdout, stderr = run_cli_validation("tests/test_no_contracts.gem")
        
        # Should exit with code 1 (failure)
        assert exit_code == 1
        
        # Should contain error message
        assert "No contracts found" in stdout
    finally:
        # Clean up
        no_contract_file.unlink()


def test_mixed_valid_invalid_contracts():
    """Test file with both valid and invalid contracts."""
    # Create test file with mixed contracts
    mixed_file = Path("tests/test_mixed.gem")
    mixed_file.write_text('''
contract ValidContract {
  intent: Valid contract
  inputs: userId
  guarantees:
    userId > 0
}

contract InvalidContract {
  intent: Invalid contract
  inputs: userId, userId  # Duplicate input
  guarantees:
    userId > 0
}
''')
    
    try:
        exit_code, stdout, stderr = run_cli_validation("tests/test_mixed.gem")
        
        # Should exit with code 1 (failure - at least one contract is invalid)
        assert exit_code == 1
        
        # Should show both valid and invalid contracts
        assert "✗ Contract 'InvalidContract' is invalid" in stdout
        
        # Should show duplicate input error
        assert "Duplicate input names" in stdout
        
        # Should show summary with partial success
        assert "Summary: 1/2 contracts are valid" in stdout
    finally:
        # Clean up
        mixed_file.unlink()


def test_cli_help_message():
    """Test that CLI shows help message with incorrect usage."""
    # Run without arguments
    cmd = [sys.executable, "-m", "cli.validate"]
    result = subprocess.run(cmd, capture_output=True, text=True, cwd="/home/roonakyadav_/Gem")
    
    # Should exit with code 1
    assert result.returncode == 1
    
    # Should show usage message
    assert "Usage: gem validate <file.gem>" in result.stdout
    assert "Validate a Gem contract file without execution." in result.stdout


if __name__ == "__main__":
    pytest.main([__file__, "-v"])