#!/usr/bin/env python3
"""
End-to-end test for the complete Gem language pipeline.
Tests the full workflow from parsing to runtime validation with serialization.
"""

import sys
import os
import json

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from lexer.lexer import tokenize
from parser.parser import parse
from contracts.contract import Contract, Execution, Rule
from runtime.interpreter import run_contract, run_execution


def test_contract_parsing():
    """Test 1: Define and parse a contract with correct structure."""
    print("=== Test 1: Contract Parsing ===")
    
    contract_text = """
    contract VerifyUser {
        intent: Verify that a user has an active subscription
        inputs: userId
        guarantees: subscription == active
        constraints: password in banned_list
    }
    """
    
    # Parse the contract
    tokens = tokenize(contract_text)
    ast = parse(tokens)
    
    # Create Contract object
    contract = Contract(
        name=ast['name'],
        intent=ast['intent'],
        inputs=ast['inputs'],
        guarantees=ast['guarantees'],
        constraints=ast['constraints']
    )
    
    # Verify contract structure
    print(f"Contract name: {contract.name}")
    print(f"Intent: {contract.intent}")
    print(f"Inputs: {contract.inputs}")
    print(f"Number of guarantees: {len(contract.guarantees)}")
    print(f"Number of constraints: {len(contract.constraints)}")
    
    # Assertions
    assert contract.name == "VerifyUser", f"Expected name 'VerifyUser', got '{contract.name}'"
    assert contract.intent == "Verify that a user has an active subscription", f"Intent mismatch"
    assert contract.inputs == ["userId"], f"Expected inputs ['userId'], got {contract.inputs}"
    assert len(contract.guarantees) == 1, f"Expected 1 guarantee, got {len(contract.guarantees)}"
    assert len(contract.constraints) == 1, f"Expected 1 constraint, got {len(contract.constraints)}"
    
    # Verify guarantee structure
    guarantee = contract.guarantees[0]
    assert isinstance(guarantee, Rule), "Guarantee should be a Rule object"
    assert guarantee.left == "subscription", f"Expected left 'subscription', got '{guarantee.left}'"
    assert guarantee.operator == "==", f"Expected operator '==', got '{guarantee.operator}'"
    assert guarantee.right == "active", f"Expected right 'active', got '{guarantee.right}'"
    
    # Verify constraint structure
    constraint = contract.constraints[0]
    assert isinstance(constraint, Rule), "Constraint should be a Rule object"
    assert constraint.left == "password", f"Expected left 'password', got '{constraint.left}'"
    assert constraint.operator == "in", f"Expected operator 'in', got '{constraint.operator}'"
    assert constraint.right == "banned_list", f"Expected right 'banned_list', got '{constraint.right}'"
    
    print("✅ Contract parsing test passed!\n")
    return contract


def test_execution_parsing():
    """Test 2: Define and parse a matching execution block."""
    print("=== Test 2: Execution Parsing ===")
    
    execution_text = """
    execution CheckSub satisfies VerifyUser {
        return {
            userId: "123",
            subscription: active
        }
    }
    """
    
    # Parse the execution
    tokens = tokenize(execution_text)
    ast = parse(tokens)
    
    # Create Execution object
    execution = Execution(
        name=ast['name'],
        contract_name=ast['contract_name'],
        body=ast['body']
    )
    
    # Verify execution structure
    print(f"Execution name: {execution.name}")
    print(f"Satisfies contract: {execution.contract_name}")
    print(f"Return body: {execution.body}")
    
    # Assertions
    assert execution.name == "CheckSub", f"Expected name 'CheckSub', got '{execution.name}'"
    assert execution.contract_name == "VerifyUser", f"Expected contract 'VerifyUser', got '{execution.contract_name}'"
    # Note: Parser converts numbers to strings, so we expect "123" not 123
    assert execution.body == {"userId": "123", "subscription": "active"}, f"Body mismatch - got {execution.body}"
    
    print("✅ Execution parsing test passed!\n")
    return execution


def test_validation_passing_context():
    """Test 3: Run validation with a passing context."""
    print("=== Test 3: Validation with Passing Context ===")
    
    # Create the contract
    contract_text = """
    contract VerifyUser {
        intent: Verify that a user has an active subscription
        inputs: userId
        guarantees: subscription == active
        constraints: password in banned_list
    }
    """
    
    tokens = tokenize(contract_text)
    ast = parse(tokens)
    contract = Contract(
        name=ast['name'],
        intent=ast['intent'],
        inputs=ast['inputs'],
        guarantees=ast['guarantees'],
        constraints=ast['constraints']
    )
    
    # Passing context
    passing_context = {
        "userId": 123,
        "subscription": "active"
    }
    
    print(f"Context: {passing_context}")
    
    # Run validation
    result = run_contract(contract, passing_context)
    
    print(f"Validation result: {'SUCCESS' if result['success'] else 'FAILURE'}")
    print(f"Violations: {result['violations']}")
    print(f"Passed guarantees: {len(result['passed_guarantees'])}")
    print(f"Failed guarantees: {len(result['failed_guarantees'])}")
    print(f"Passed constraints: {len(result['passed_constraints'])}")
    print(f"Violated constraints: {len(result['violated_constraints'])}")
    
    # Assertions
    assert result['success'] == True, "Passing context should validate successfully"
    assert len(result['passed_guarantees']) == 1, "Should have 1 passed guarantee"
    assert len(result['failed_guarantees']) == 0, "Should have 0 failed guarantees"
    assert len(result['passed_constraints']) == 1, "Should have 1 passed constraint"
    assert len(result['violated_constraints']) == 0, "Should have 0 violated constraints"
    assert len(result['violations']) == 0, "Should have 0 violations"
    
    print("✅ Validation with passing context test passed!\n")


def test_validation_failing_context():
    """Test 4: Run validation with a failing context."""
    print("=== Test 4: Validation with Failing Context ===")
    
    # Create the contract
    contract_text = """
    contract VerifyUser {
        intent: Verify that a user has an active subscription
        inputs: userId
        guarantees: subscription == active
        constraints: password in banned_list
    }
    """
    
    tokens = tokenize(contract_text)
    ast = parse(tokens)
    contract = Contract(
        name=ast['name'],
        intent=ast['intent'],
        inputs=ast['inputs'],
        guarantees=ast['guarantees'],
        constraints=ast['constraints']
    )
    
    # Failing context - both guarantee fails and constraint violated
    failing_context = {
        "userId": 123,
        "subscription": "inactive",  # This fails the guarantee
        "password": "1234",          # This violates the constraint
        "banned_list": ["1234"]      # password is in banned_list
    }
    
    print(f"Failing context: {failing_context}")
    
    # Run validation
    result = run_contract(contract, failing_context)
    
    print(f"Validation result: {'SUCCESS' if result['success'] else 'FAILURE'}")
    print(f"Violations: {result['violations']}")
    print(f"Passed guarantees: {len(result['passed_guarantees'])}")
    print(f"Failed guarantees: {len(result['failed_guarantees'])}")
    print(f"Passed constraints: {len(result['passed_constraints'])}")
    print(f"Violated constraints: {len(result['violated_constraints'])}")
    
    # Print detailed violation information
    if result['failed_guarantees']:
        print("Failed guarantees:")
        for guarantee in result['failed_guarantees']:
            print(f"  ✗ {guarantee}")
    
    if result['violated_constraints']:
        print("Violated constraints:")
        for constraint in result['violated_constraints']:
            print(f"  ✗ {constraint}")
    
    # Assertions
    assert result['success'] == False, "Failing context should not validate successfully"
    assert len(result['failed_guarantees']) == 1, "Should have 1 failed guarantee"
    assert len(result['violated_constraints']) == 1, "Should have 1 violated constraint"
    assert len(result['violations']) == 2, "Should have 2 total violations"
    
    # Verify the specific failures
    failed_guarantee_msg = result['failed_guarantees'][0]
    violated_constraint_msg = result['violated_constraints'][0]
    
    assert "subscription == active" in failed_guarantee_msg, "Should mention the failed guarantee"
    assert "password in banned_list" in violated_constraint_msg, "Should mention the violated constraint"
    
    print("✅ Validation with failing context test passed!\n")


def test_execution_validation():
    """Test execution validation with both passing and failing cases."""
    print("=== Test 5: Execution Validation ===")
    
    # Storage for contracts
    contracts_storage = {}
    
    # Create and store the contract
    contract_text = """
    contract VerifyUser {
        intent: Verify that a user has an active subscription
        inputs: userId
        guarantees: subscription == active
        constraints: password in banned_list
    }
    """
    
    tokens = tokenize(contract_text)
    ast = parse(tokens)
    contract = Contract(
        name=ast['name'],
        intent=ast['intent'],
        inputs=ast['inputs'],
        guarantees=ast['guarantees'],
        constraints=ast['constraints']
    )
    contracts_storage[contract.name] = contract
    
    # Test 5a: Valid execution
    print("--- Test 5a: Valid Execution ---")
    valid_execution_text = """
    execution ValidCheck satisfies VerifyUser {
        return {
            userId: "123",
            subscription: active,
            password: mypass,
            banned_list: ["hacked", "badpass"]
        }
    }
    """
    
    tokens = tokenize(valid_execution_text)
    ast = parse(tokens)
    valid_execution = Execution(
        name=ast['name'],
        contract_name=ast['contract_name'],
        body=ast['body']
    )
    
    result = run_execution(valid_execution, contracts_storage)
    
    print(f"Execution: {valid_execution.name}")
    print(f"Result: {'SUCCESS' if result['success'] else 'FAILURE'}")
    print(f"Violations: {result['violations']}")
    
    assert result['success'] == True, "Valid execution should pass"
    assert result['contract_name'] == "VerifyUser", "Should reference correct contract"
    assert len(result['violations']) == 0, "Should have no violations"
    print("✅ Valid execution test passed!")
    
    # Test 5b: Invalid execution
    print("\n--- Test 5b: Invalid Execution ---")
    invalid_execution_text = """
    execution InvalidCheck satisfies VerifyUser {
        return {
            userId: "123",
            subscription: inactive,  # Fails guarantee
            password: "1234",         # Violates constraint
            banned_list: ["1234"]
        }
    }
    """
    
    tokens = tokenize(invalid_execution_text)
    ast = parse(tokens)
    invalid_execution = Execution(
        name=ast['name'],
        contract_name=ast['contract_name'],
        body=ast['body']
    )
    
    result = run_execution(invalid_execution, contracts_storage)
    
    print(f"Execution: {invalid_execution.name}")
    print(f"Result: {'SUCCESS' if result['success'] else 'FAILURE'}")
    print(f"Violations: {result['violations']}")
    
    assert result['success'] == False, "Invalid execution should fail"
    assert len(result['violations']) == 2, "Should have 2 violations"
    print("✅ Invalid execution test passed!")
    
    print("✅ Execution validation tests passed!\n")


def test_serialization():
    """Test 6: Assert full serialization capabilities."""
    print("=== Test 6: Serialization ===")
    
    # Test 6a: Contract serialization
    print("--- Test 6a: Contract Serialization ---")
    
    contract_text = """
    contract VerifyUser {
        intent: Verify that a user has an active subscription
        inputs: userId
        guarantees: subscription == active
        constraints: password in banned_list
    }
    """
    
    tokens = tokenize(contract_text)
    ast = parse(tokens)
    contract = Contract(
        name=ast['name'],
        intent=ast['intent'],
        inputs=ast['inputs'],
        guarantees=ast['guarantees'],
        constraints=ast['constraints']
    )
    
    # Test to_dict method
    contract_dict = contract.to_dict()
    print(f"Contract dictionary keys: {contract_dict.keys()}")
    
    # Verify structure
    expected_keys = {"name", "intent", "inputs", "derived", "guarantees", "constraints"}
    assert set(contract_dict.keys()) == expected_keys, f"Expected keys {expected_keys}"
    assert contract_dict["name"] == "VerifyUser"
    assert len(contract_dict["guarantees"]) == 1
    assert len(contract_dict["constraints"]) == 1
    
    # Verify Rule serialization within contract
    guarantee_dict = contract_dict["guarantees"][0]
    constraint_dict = contract_dict["constraints"][0]
    
    assert isinstance(guarantee_dict, dict), "Guarantee should be serialized to dict"
    assert isinstance(constraint_dict, dict), "Constraint should be serialized to dict"
    assert guarantee_dict["left"] == "subscription"
    assert constraint_dict["operator"] == "in"
    
    print("✅ Contract serialization test passed!")
    
    # Test 6b: Execution serialization
    print("\n--- Test 6b: Execution Serialization ---")
    
    execution_text = """
    execution CheckSub satisfies VerifyUser {
        return {
            userId: "123",
            subscription: active
        }
    }
    """
    
    tokens = tokenize(execution_text)
    ast = parse(tokens)
    execution = Execution(
        name=ast['name'],
        contract_name=ast['contract_name'],
        body=ast['body']
    )
    
    # Test to_dict method
    execution_dict = execution.to_dict()
    print(f"Execution dictionary: {execution_dict}")
    
    # Verify structure
    expected_exec_keys = {"name", "contract_name", "body"}
    assert set(execution_dict.keys()) == expected_exec_keys
    assert execution_dict["name"] == "CheckSub"
    assert execution_dict["contract_name"] == "VerifyUser"
    # Note: Parser converts numbers to strings, so we expect "123" not 123
    assert execution_dict["body"] == {"userId": "123", "subscription": "active"}
    
    print("✅ Execution serialization test passed!")
    
    # Test 6c: Full JSON serialization
    print("\n--- Test 6c: Full JSON Serialization ---")
    
    # Convert to JSON
    json_output = json.dumps(contract_dict, indent=2)
    print("JSON serialization successful!")
    
    # Verify it can be parsed back
    reparsed = json.loads(json_output)
    assert reparsed['name'] == 'VerifyUser'
    assert len(reparsed['guarantees']) == 1
    assert len(reparsed['constraints']) == 1
    
    # Test execution JSON serialization
    execution_json = json.dumps(execution_dict, indent=2)
    reparsed_exec = json.loads(execution_json)
    assert reparsed_exec['name'] == 'CheckSub'
    assert reparsed_exec['contract_name'] == 'VerifyUser'
    
    print("✅ Full JSON serialization test passed!")
    print("✅ All serialization tests passed!\n")


def test_end_to_end_workflow():
    """Test the complete end-to-end workflow."""
    print("=== Test 7: Complete End-to-End Workflow ===")
    
    # Step 1: Parse contract
    contract_text = """
    contract VerifyUser {
        intent: Verify that a user has an active subscription
        inputs: userId
        guarantees: subscription == active
        constraints: password in banned_list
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
    
    # Step 2: Parse execution
    execution_text = """
    execution CheckSub satisfies VerifyUser {
        return {
            userId: "123",
            subscription: active,
            password: mypass,
            banned_list: ["hacked_pass"]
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
    
    # Step 3: Store contract
    contracts_storage = {contract.name: contract}
    
    # Step 4: Run execution validation
    result = run_execution(execution, contracts_storage)
    
    print(f"Complete workflow result: {'SUCCESS' if result['success'] else 'FAILURE'}")
    
    # Assertions
    assert result['success'] == True, "Complete workflow should succeed"
    assert result['execution_name'] == "CheckSub"
    assert result['contract_name'] == "VerifyUser"
    assert len(result['violations']) == 0
    
    print("✅ Complete end-to-end workflow test passed!\n")


def main():
    """Run all end-to-end tests."""
    print("🧪 Running Gem End-to-End Tests\n")
    print("=" * 50)
    
    try:
        # Run all test functions
        test_contract_parsing()
        test_execution_parsing()
        test_validation_passing_context()
        test_validation_failing_context()
        test_execution_validation()
        test_serialization()
        test_end_to_end_workflow()
        
        print("=" * 50)
        print("🎉 ALL END-TO-END TESTS PASSED!")
        print("\nSummary of tested functionality:")
        print("✅ Contract parsing with correct structure")
        print("✅ Execution parsing with correct structure")
        print("✅ Validation with passing context")
        print("✅ Validation with failing context (both guarantee failure and constraint violation)")
        print("✅ Execution validation (pass/fail cases)")
        print("✅ Contract serialization to_dict()")
        print("✅ Execution serialization to_dict()")
        print("✅ Full JSON serialization")
        print("✅ Complete end-to-end workflow")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)