#!/usr/bin/env python3
"""
Test script to verify execution validation logic fixes.
"""

import sys
import os
import json

# Add the current directory to Python path so we can import the modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from lexer.lexer import tokenize
from parser.parser import parse
from contracts.contract import Contract, Execution
from runtime.interpreter import run_execution, run_contract

def test_execution_validation():
    """Test that execution validation works correctly with contract references."""
    print("=== Testing Execution Validation ===")
    
    # Create test contracts
    contracts_storage = {}
    
    # Define a contract
    contract_text = """
    contract UserValidation {
        intent: Validate user credentials
        inputs: userId, password
        guarantees: status == active, login_count > 0
        constraints: password in banned_passwords
    }
    """
    
    tokens = tokenize(contract_text)
    contract_ast = parse(tokens)
    contract = Contract(
        name=contract_ast['name'],
        intent=contract_ast['intent'],
        inputs=contract_ast['inputs'],
        guarantees=contract_ast['guarantees'],
        constraints=contract_ast['constraints']
    )
    contracts_storage[contract.name] = contract
    print(f"Created contract: {contract.name}")
    
    # Test 1: Valid execution that satisfies the contract
    print("\n--- Test 1: Valid Execution ---")
    execution_text = """
    execution ValidLogin satisfies UserValidation {
        return {
            userId: 123,
            password: "mypass",
            status: active,
            login_count: 5,
            banned_passwords: ["weakpass", "badpass"]
        }
    }
    """
    
    tokens = tokenize(execution_text)
    execution_ast = parse(tokens)
    execution = Execution(
        name=execution_ast['name'],
        contract_name=execution_ast['contract_name'],
        body=execution_ast['body']
    )
    
    result = run_execution(execution, contracts_storage)
    print(f"Execution: {execution.name}")
    print(f"Referenced contract: {execution.contract_name}")
    print(f"Result: {'SUCCESS' if result['success'] else 'FAILURE'}")
    print(f"Violations: {result['violations']}")
    
    assert result['success'] == True, "Valid execution should pass validation"
    assert result['contract_name'] == 'UserValidation', "Should reference correct contract"
    print("✅ Valid execution test passed!")
    
    # Test 2: Invalid execution that violates contract guarantees
    print("\n--- Test 2: Invalid Execution (Violates Guarantees) ---")
    execution_text2 = """
    execution InvalidLogin satisfies UserValidation {
        return {
            userId: 123,
            password: "mypass",
            status: inactive,  # This violates the guarantee
            login_count: 0,    # This also violates the guarantee
            banned_passwords: ["weakpass", "badpass"]
        }
    }
    """
    
    tokens = tokenize(execution_text2)
    execution_ast2 = parse(tokens)
    execution2 = Execution(
        name=execution_ast2['name'],
        contract_name=execution_ast2['contract_name'],
        body=execution_ast2['body']
    )
    
    result2 = run_execution(execution2, contracts_storage)
    print(f"Execution: {execution2.name}")
    print(f"Result: {'SUCCESS' if result2['success'] else 'FAILURE'}")
    print(f"Violations count: {len(result2['violations'])}")
    
    assert result2['success'] == False, "Invalid execution should fail validation"
    assert len(result2['failed_guarantees']) == 2, "Should have 2 failed guarantees"
    print("✅ Invalid execution test passed!")
    
    # Test 3: Execution referencing non-existent contract
    print("\n--- Test 3: Missing Contract Reference ---")
    execution_text3 = """
    execution BadReference satisfies NonExistentContract {
        return {
            some: data
        }
    }
    """
    
    tokens = tokenize(execution_text3)
    execution_ast3 = parse(tokens)
    execution3 = Execution(
        name=execution_ast3['name'],
        contract_name=execution_ast3['contract_name'],
        body=execution_ast3['body']
    )
    
    result3 = run_execution(execution3, contracts_storage)
    print(f"Execution: {execution3.name}")
    print(f"Referenced contract: {execution3.contract_name}")
    print(f"Result: {'SUCCESS' if result3['success'] else 'FAILURE'}")
    print(f"Error message: {result3['violations'][0] if result3['violations'] else 'No violations'}")
    
    assert result3['success'] == False, "Execution with missing contract should fail"
    assert "not found in storage" in result3['violations'][0], "Should show contract not found error"
    print("✅ Missing contract test passed!")
    
    # Test 4: Execution with constraint violation
    print("\n--- Test 4: Constraint Violation ---")
    execution_text4 = """
    execution ConstraintViolation satisfies UserValidation {
        return {
            userId: 123,
            password: "weakpass",  # This is in banned_passwords, violating constraint
            status: active,
            login_count: 5,
            banned_passwords: ["weakpass", "badpass"]
        }
    }
    """
    
    tokens = tokenize(execution_text4)
    execution_ast4 = parse(tokens)
    execution4 = Execution(
        name=execution_ast4['name'],
        contract_name=execution_ast4['contract_name'],
        body=execution_ast4['body']
    )
    
    result4 = run_execution(execution4, contracts_storage)
    print(f"Execution: {execution4.name}")
    print(f"Result: {'SUCCESS' if result4['success'] else 'FAILURE'}")
    print(f"Constraint violations: {len(result4['violated_constraints'])}")
    
    assert result4['success'] == False, "Execution violating constraints should fail"
    assert len(result4['violated_constraints']) == 1, "Should have 1 violated constraint"
    print("✅ Constraint violation test passed!")
    
    # Test 5: Execution validation without contract storage (edge case)
    print("\n--- Test 5: No Contract Storage ---")
    result5 = run_execution(execution, None)  # Pass None instead of contracts_storage
    print(f"Execution: {execution.name}")
    print(f"Result: {'SUCCESS' if result5['success'] else 'FAILURE'}")
    print(f"Error: {result5['violations'][0] if result5['violations'] else 'No error'}")
    
    assert result5['success'] == False, "Execution without storage should fail"
    assert "not found in storage" in result5['violations'][0], "Should show storage error"
    print("✅ No storage test passed!")
    
    print("\n🎉 All execution validation tests passed!")
    return True

def test_execution_vs_contract_distinction():
    """Test that Execution objects are properly distinguished from Contract objects."""
    print("\n=== Testing Execution vs Contract Distinction ===")
    
    # Create an Execution object
    execution = Execution("TestExec", "TestContract", {"key": "value"})
    
    # Verify Execution object properties
    print(f"Execution name: {execution.name}")
    print(f"Execution contract_name: {execution.contract_name}")
    print(f"Execution has intent attribute: {hasattr(execution, 'intent')}")
    
    # Verify it does NOT have intent (which would be incorrect)
    assert not hasattr(execution, 'intent'), "Execution should not have intent attribute"
    assert hasattr(execution, 'contract_name'), "Execution should have contract_name attribute"
    
    # Create a Contract object for comparison
    contract = Contract("TestContract", "Test intent", ["input1"], [], [])
    
    # Verify Contract object properties
    print(f"Contract name: {contract.name}")
    print(f"Contract intent: {contract.intent}")
    print(f"Contract has contract_name attribute: {hasattr(contract, 'contract_name')}")
    
    # Verify they are properly distinguished
    assert hasattr(contract, 'intent'), "Contract should have intent attribute"
    assert not hasattr(contract, 'contract_name'), "Contract should not have contract_name attribute"
    
    print("✅ Execution vs Contract distinction test passed!")
    return True

def main():
    """Run all execution validation tests."""
    print("🧪 Testing Execution Validation Fixes\n")
    
    try:
        test_execution_validation()
        test_execution_vs_contract_distinction()
        
        print("\n🎉 All execution validation fixes verified!")
        print("\nSummary of implemented fixes:")
        print("✅ run_execution() now finds contracts by contract_name from storage")
        print("✅ Clear error messages for missing referenced contracts")
        print("✅ Proper distinction between Execution and Contract objects")
        print("✅ Execution validation works without requiring explicit contract parameter")
        print("✅ Edge case handling for missing contract storage")
        return True
        
    except Exception as e:
        print(f"❌ Execution validation test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)