"""
Demo of the Gem public API.
"""

from gem import (
    validate_contract_file,
    validate_contract_source,
    run_execution,
    ValidationResult,
    ExecutionResult
)


def demo_public_api():
    """Demonstrate the Gem public API usage."""
    
    print("=== Gem Public API Demo ===")
    print()
    
    # Example 1: Validate contract file
    print("1. Validating Contract File:")
    print("   validate_contract_file('test_valid_contract.gem')")
    result = validate_contract_file("test_valid_contract.gem")
    print(f"   Result: {result}")
    print(f"   Success: {result.success}")
    print(f"   Contracts validated: {result.contracts_validated}")
    print(f"   Errors: {len(result.errors)}")
    print()
    
    # Example 2: Validate contract source
    print("2. Validating Contract Source:")
    source = '''
    contract UserAccessControl {
      intent: "Control user access based on role"
      inputs: userId, role, department
      derived:
        isAdmin = role == "admin",
        isManager = role == "manager"
      guarantees:
        isAdmin == true or isManager == true
      constraints:
        userId in [0, -1]
    }
    '''
    print("   validate_contract_source(contract_source)")
    result = validate_contract_source(source)
    print(f"   Result: {result}")
    print(f"   Success: {result.success}")
    print(f"   Contracts validated: {result.contracts_validated}")
    print()
    
    # Example 3: Validate invalid contract source
    print("3. Validating Invalid Contract Source:")
    invalid_source = '''
    contract InvalidContract {
      intent: "Test invalid contract"
      inputs: userId  # subscription is missing
      derived:
        isActive = subscription == "active"  # subscription not in inputs
      guarantees:
        isActive == true
    }
    '''
    print("   validate_contract_source(invalid_source)")
    result = validate_contract_source(invalid_source)
    print(f"   Result: {result}")
    print(f"   Success: {result.success}")
    print("   Errors:")
    for error in result.errors:
        print(f"     - {error}")
    print()
    
    # Example 4: Run execution against contract
    print("4. Running Execution Against Contract:")
    contract_source = '''
    contract UserValidation {
      intent: "Validate user access"
      inputs: userId, role, age
      derived:
        isAdult = age >= 18,
        hasValidRole = role in ["admin", "user", "manager"]
      guarantees:
        isAdult == true,
        hasValidRole == true
      constraints:
        userId in [0, -1]
    }
    '''
    
    execution_source = '''
    execution TestUser satisfies UserValidation {
      return {
        userId: 123,
        role: "admin",
        age: 25
      }
    }
    '''
    
    print("   run_execution(contract_source, execution_source)")
    result = run_execution(contract_source, execution_source)
    print(f"   Result: {result}")
    print(f"   Success: {result.success}")
    print(f"   Contract name: {result.contract_name}")
    print(f"   Guarantees passed: {len(result.guarantees_passed)}")
    print(f"   Constraints passed: {len(result.constraints_passed)}")
    print()
    
    # Example 5: Run invalid execution
    print("5. Running Invalid Execution:")
    invalid_execution = '''
    execution InvalidUser satisfies UserValidation {
      return {
        userId: 123,
        role: "invalid_role",  # This violates the guarantee
        age: 15  # This violates the isAdult derived expression
      }
    }
    '''
    
    print("   run_execution(contract_source, invalid_execution)")
    result = run_execution(contract_source, invalid_execution)
    print(f"   Result: {result}")
    print(f"   Success: {result.success}")
    print("   Violations:")
    for violation in result.violations:
        print(f"     - {violation}")
    print()
    
    print("=== Summary ===")
    print("The Gem public API provides:")
    print("1. validate_contract_file() - Validate contracts from files")
    print("2. validate_contract_source() - Validate contracts from source strings")
    print("3. run_execution() - Run executions against contracts")
    print()
    print("All functions return structured results with:")
    print("- Success status")
    print("- Detailed error information")
    print("- No printing or colors (pure data)")
    print("- Backward compatibility guaranteed")


if __name__ == "__main__":
    demo_public_api()