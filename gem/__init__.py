"""
Gem Contract Engine - Public API
================================

This is the official public API for the Gem contract engine.
External users should only import from this module.

Example usage:
    from gem import validate_contract_file, validate_contract_source, run_execution
    
    # Validate a contract file
    result = validate_contract_file("contracts/user_access.gem")
    if result.success:
        print(f"Validated {result.contracts_validated} contracts")
    
    # Validate contract source directly
    source = '''
    contract Test {
      intent: "Test contract"
      inputs: userId
      guarantees:
        userId > 0
    }
    '''
    result = validate_contract_source(source)
    
    # Run execution against contract
    contract_source = "..."  # Contract definition
    execution_source = "..."  # Execution definition
    result = run_execution(contract_source, execution_source)

For internal implementation details, see the individual modules in:
- lexer/
- parser/
- contracts/
- runtime/
- cli/

These are considered private implementation details and may change.
"""

from .api import (
    validate_contract_file,
    validate_contract_source,
    run_execution,
    ValidationResult,
    ExecutionResult,
    StructuredError,
    ValidationErrorType
)

# Public API exports
__all__ = [
    'validate_contract_file',
    'validate_contract_source',
    'run_execution',
    'ValidationResult',
    'ExecutionResult',
    'StructuredError',
    'ValidationErrorType'
]

__version__ = "1.0.0"