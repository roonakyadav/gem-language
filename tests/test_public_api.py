"""
Test cases for the Gem public API.
"""

import pytest
from gem import (
    validate_contract_file,
    validate_contract_source,
    run_execution,
    ValidationResult,
    ExecutionResult,
    StructuredError,
    ValidationErrorType
)


def test_validate_contract_file_valid():
    """Test that a valid contract file returns success."""
    result = validate_contract_file("tests/test_valid_contract.gem")
    
    assert isinstance(result, ValidationResult)
    assert result.success == True
    assert result.contracts_validated == 1
    assert len(result.errors) == 0


def test_validate_contract_file_invalid():
    """Test that an invalid contract file returns structured errors."""
    result = validate_contract_file("tests/test_invalid_contract.gem")
    
    assert isinstance(result, ValidationResult)
    assert result.success == False
    assert result.contracts_validated == 2
    assert len(result.errors) >= 2
    
    # Check error structure
    for error in result.errors:
        assert isinstance(error, StructuredError)
        assert error.contract_name in ["InvalidContract", "AnotherInvalid"]
        assert error.error_type in [ValidationErrorType.VALIDATION_ERROR, ValidationErrorType.SEMANTIC_ERROR]
        assert isinstance(error.location, str)
        assert isinstance(error.message, str)
        assert len(error.message) > 0


def test_validate_contract_file_nonexistent():
    """Test that nonexistent file returns appropriate error."""
    result = validate_contract_file("nonexistent.gem")
    
    assert isinstance(result, ValidationResult)
    assert result.success == False
    assert result.contracts_validated == 0
    assert len(result.errors) == 1
    assert result.errors[0].error_type == ValidationErrorType.SYNTAX_ERROR
    assert "not found" in result.errors[0].message


def test_validate_contract_file_empty():
    """Test that empty file returns appropriate error."""
    result = validate_contract_file("tests/test_empty.gem")
    
    assert isinstance(result, ValidationResult)
    assert result.success == False
    assert result.contracts_validated == 0
    assert len(result.errors) == 1
    assert result.errors[0].error_type == ValidationErrorType.SYNTAX_ERROR
    assert "empty" in result.errors[0].message


def test_validate_contract_source_valid():
    """Test that valid contract source returns success."""
    source = '''
    contract TestContract {
      intent: "Test valid contract"
      inputs: userId, subscription
      derived:
        isActive = subscription == "active"
      guarantees:
        isActive == true
      constraints:
        userId in [0, -1]
    }
    '''
    
    result = validate_contract_source(source)
    
    assert isinstance(result, ValidationResult)
    assert result.success == True
    assert result.contracts_validated == 1
    assert len(result.errors) == 0


def test_validate_contract_source_invalid():
    """Test that invalid contract source returns structured errors."""
    source = '''
    contract InvalidContract {
      intent: "Test invalid contract"
      inputs: userId  # subscription is missing
      derived:
        isActive = subscription == "active"  # subscription not in inputs
      guarantees:
        isActive == true
    }
    '''
    
    result = validate_contract_source(source)
    
    assert isinstance(result, ValidationResult)
    assert result.success == False
    assert result.contracts_validated == 1
    assert len(result.errors) >= 1
    
    # Check that error contains relevant information
    error_messages = [error.message for error in result.errors]
    assert any("subscription" in msg for msg in error_messages)


def test_validate_contract_source_empty():
    """Test that empty source returns appropriate error."""
    result = validate_contract_source("")
    
    assert isinstance(result, ValidationResult)
    assert result.success == False
    assert result.contracts_validated == 0
    assert len(result.errors) == 1
    assert result.errors[0].error_type == ValidationErrorType.SYNTAX_ERROR
    assert "empty" in result.errors[0].message


def test_validate_contract_source_no_contracts():
    """Test that source without contracts returns appropriate error."""
    source = "# Just a comment\n# Another comment"
    
    result = validate_contract_source(source)
    
    assert isinstance(result, ValidationResult)
    assert result.success == False
    assert result.contracts_validated == 0
    assert len(result.errors) == 1
    assert result.errors[0].error_type == ValidationErrorType.SEMANTIC_ERROR
    assert "No contracts found" in result.errors[0].message


def test_run_execution_valid():
    """Test that valid execution returns success."""
    contract_source = '''
    contract UserAccess {
      intent: "Control user access"
      inputs: userId, role
      guarantees:
        role in ["admin", "user"]
      constraints:
        userId in [0, -1]
    }
    '''
    
    execution_source = '''
    execution TestUser satisfies UserAccess {
      return {
        userId: 123,
        role: "admin"
      }
    }
    '''
    
    result = run_execution(contract_source, execution_source)
    
    assert isinstance(result, ExecutionResult)
    assert result.success == True
    assert result.contract_name == "UserAccess"
    assert len(result.guarantees_passed) >= 0
    assert len(result.constraints_passed) >= 0
    assert len(result.violations) == 0


def test_run_execution_invalid():
    """Test that invalid execution returns violations."""
    contract_source = '''
    contract UserAccess {
      intent: "Control user access"
      inputs: userId, role
      guarantees:
        role in ["admin", "user"]
      constraints:
        userId in [0, -1]
    }
    '''
    
    execution_source = '''
    execution TestUser satisfies UserAccess {
      return {
        userId: 123,
        role: "invalid_role"  # This should violate the guarantee
      }
    }
    '''
    
    result = run_execution(contract_source, execution_source)
    
    assert isinstance(result, ExecutionResult)
    assert result.success == False
    assert result.contract_name == "UserAccess"
    assert len(result.guarantees_failed) >= 1
    assert len(result.violations) >= 1
    
    # Check that violations contain relevant information
    assert any("role" in violation for violation in result.violations)


def test_run_execution_contract_mismatch():
    """Test that execution with wrong contract name returns error."""
    contract_source = '''
    contract UserAccess {
      intent: "Control user access"
      inputs: userId
      guarantees:
        userId > 0
    }
    '''
    
    execution_source = '''
    execution TestUser satisfies WrongContract {  # Wrong contract name
      return {
        userId: 123
      }
    }
    '''
    
    result = run_execution(contract_source, execution_source)
    
    assert isinstance(result, ExecutionResult)
    assert result.success == False
    assert len(result.violations) >= 1
    assert any("references contract" in violation for violation in result.violations)


def test_run_execution_invalid_sources():
    """Test that invalid contract or execution sources return appropriate errors."""
    # Invalid contract source
    result = run_execution("invalid contract source", "execution Test {}")
    assert isinstance(result, ExecutionResult)
    assert result.success == False
    assert len(result.violations) >= 1
    
    # Invalid execution source
    result = run_execution("contract Test { inputs: x }", "invalid execution source")
    assert isinstance(result, ExecutionResult)
    assert result.success == False
    assert len(result.violations) >= 1


def test_validation_result_string_representation():
    """Test that ValidationResult has proper string representation."""
    # Valid result
    valid_result = ValidationResult(
        success=True,
        contracts_validated=2,
        errors=[],
        warnings=[]
    )
    assert "Validated 2 contract(s)" in str(valid_result)
    
    # Invalid result
    error = StructuredError(
        contract_name="TestContract",
        error_type=ValidationErrorType.VALIDATION_ERROR,
        location="TestLocation",
        message="Test error message"
    )
    invalid_result = ValidationResult(
        success=False,
        contracts_validated=1,
        errors=[error],
        warnings=[]
    )
    assert "Validation failed" in str(invalid_result)
    assert "Test error message" in str(invalid_result)


def test_execution_result_string_representation():
    """Test that ExecutionResult has proper string representation."""
    # Success result
    success_result = ExecutionResult(
        success=True,
        contract_name="TestContract",
        guarantees_passed=[],
        guarantees_failed=[],
        constraints_passed=[],
        constraints_violated=[],
        violations=[],
        details={}
    )
    assert "satisfies contract" in str(success_result)
    
    # Failure result
    failure_result = ExecutionResult(
        success=False,
        contract_name="TestContract",
        guarantees_passed=[],
        guarantees_failed=[],
        constraints_passed=[],
        constraints_violated=[],
        violations=["Test violation"],
        details={}
    )
    assert "violates contract" in str(failure_result)


def test_structured_error_string_representation():
    """Test that StructuredError has proper string representation."""
    error = StructuredError(
        contract_name="TestContract",
        error_type=ValidationErrorType.VALIDATION_ERROR,
        location="TestLocation",
        message="Test error message"
    )
    error_str = str(error)
    assert "TestContract" in error_str
    assert "TestLocation" in error_str
    assert "Test error message" in error_str


def test_multiple_contracts_validation():
    """Test validation of file with multiple contracts."""
    result = validate_contract_file("tests/test_multiple_contracts.gem")
    
    assert isinstance(result, ValidationResult)
    assert result.success == True
    assert result.contracts_validated == 2
    assert len(result.errors) == 0
    assert len(result.warnings) == 0


def test_mixed_valid_invalid_contracts():
    """Test validation of file with mixed valid and invalid contracts."""
    # Create test file with mixed contracts
    import tempfile
    import os
    
    mixed_content = '''
    contract ValidContract {
      intent: "Valid contract"
      inputs: userId
      guarantees:
        userId > 0
    }

    contract InvalidContract {
      intent: "Invalid contract"
      inputs: userId, userId  # Duplicate input
      guarantees:
        userId > 0
    }
    '''
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.gem', delete=False) as f:
        f.write(mixed_content)
        temp_file = f.name
    
    try:
        result = validate_contract_file(temp_file)
        
        assert isinstance(result, ValidationResult)
        assert result.success == False  # Overall failure due to invalid contract
        assert result.contracts_validated == 2
        assert len(result.errors) >= 1
        
        # Check that we have errors for the invalid contract
        invalid_contract_errors = [error for error in result.errors if error.contract_name == "InvalidContract"]
        assert len(invalid_contract_errors) >= 1
        
    finally:
        os.unlink(temp_file)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])