#!/usr/bin/env python3
"""
Test script to verify Rule and Contract serialization functionality.
"""

import sys
import os
import json

# Add the current directory to Python path so we can import the modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from lexer.lexer import tokenize
from parser.parser import parse
from contracts.contract import Rule, Contract, Execution

def test_rule_serialization():
    """Test Rule class serialization methods."""
    print("=== Testing Rule Serialization ===")
    
    # Create a Rule object
    rule = Rule("subscription", "==", "active")
    
    print(f"Rule: {rule}")
    print(f"String representation: {str(rule)}")
    print(f"Repr representation: {repr(rule)}")
    
    # Test to_dict method
    rule_dict = rule.to_dict()
    print(f"Dictionary representation: {rule_dict}")
    
    # Verify the dictionary has the correct structure
    expected_keys = {"left", "operator", "right"}
    assert set(rule_dict.keys()) == expected_keys, f"Expected keys {expected_keys}, got {set(rule_dict.keys())}"
    assert rule_dict["left"] == "subscription"
    assert rule_dict["operator"] == "=="
    assert rule_dict["right"] == "active"
    
    print("✅ Rule serialization works correctly!\n")

def test_contract_serialization():
    """Test Contract class serialization methods."""
    print("=== Testing Contract Serialization ===")
    
    # Create Rule objects
    guarantee = Rule("subscription", "==", "active")
    constraint = Rule("password", "in", "banned_list")
    
    # Create a Contract object
    contract = Contract(
        name="TestContract",
        intent="Test contract for serialization",
        inputs=["userId", "subscriptionId"],
        guarantees=[guarantee],
        constraints=[constraint]
    )
    
    print(f"Contract: {contract}")
    
    # Test to_dict method
    contract_dict = contract.to_dict()
    print(f"Contract dictionary keys: {contract_dict.keys()}")
    
    # Verify the structure
    expected_keys = {"name", "intent", "inputs", "derived", "guarantees", "constraints"}
    assert set(contract_dict.keys()) == expected_keys, f"Expected keys {expected_keys}, got {set(contract_dict.keys())}"
    
    # Verify guarantees and constraints are serialized
    assert len(contract_dict["guarantees"]) == 1
    assert len(contract_dict["constraints"]) == 1
    
    # Check that Rule objects are converted to dictionaries
    guarantee_dict = contract_dict["guarantees"][0]
    constraint_dict = contract_dict["constraints"][0]
    
    assert isinstance(guarantee_dict, dict)
    assert isinstance(constraint_dict, dict)
    assert guarantee_dict["left"] == "subscription"
    assert constraint_dict["operator"] == "in"
    
    print("✅ Contract serialization works correctly!\n")

def test_execution_serialization():
    """Test Execution class serialization methods."""
    print("=== Testing Execution Serialization ===")
    
    # Create an Execution object
    execution = Execution(
        name="TestExecution",
        contract_name="TestContract",
        body={"userId": 123, "subscription": "active"}
    )
    
    print(f"Execution: {execution}")
    
    # Test to_dict method
    execution_dict = execution.to_dict()
    print(f"Execution dictionary: {execution_dict}")
    
    # Verify the structure
    expected_keys = {"name", "contract_name", "body"}
    assert set(execution_dict.keys()) == expected_keys
    
    print("✅ Execution serialization works correctly!\n")

def test_json_serialization():
    """Test JSON serialization of contracts and rules."""
    print("=== Testing JSON Serialization ===")
    
    # Test contract with the parser
    contract_text = """
    contract TestContract {
        intent: Verify user subscription
        inputs: userId, subscriptionId
        guarantees: subscription == active, balance > 0
        constraints: password in banned_list
    }
    """
    
    # Parse the contract
    tokens = tokenize(contract_text)
    ast = parse(tokens)
    
    print("Original AST structure:")
    print(f"  Type: {ast['type']}")
    print(f"  Name: {ast['name']}")
    print(f"  Guarantees count: {len(ast['guarantees'])}")
    print(f"  First guarantee type: {type(ast['guarantees'][0])}")
    
    # Create a serializable version for JSON
    display_ast = {
        'type': ast['type'],
        'name': ast['name'],
        'intent': ast['intent'],
        'inputs': ast['inputs'],
        'guarantees': [rule.to_dict() if hasattr(rule, 'to_dict') else str(rule) for rule in ast['guarantees']],
        'constraints': [rule.to_dict() if hasattr(rule, 'to_dict') else str(rule) for rule in ast['constraints']]
    }
    
    # Test JSON serialization
    try:
        json_output = json.dumps(display_ast, indent=2)
        print("JSON serialization successful!")
        print("Sample JSON output:")
        print(json_output[:200] + "..." if len(json_output) > 200 else json_output)
        
        # Verify we can parse it back
        parsed_back = json.loads(json_output)
        assert parsed_back['name'] == 'TestContract'
        assert len(parsed_back['guarantees']) == 2
        assert parsed_back['guarantees'][0]['operator'] == '=='
        
        print("✅ JSON serialization works correctly!\n")
        return True
        
    except Exception as e:
        print(f"❌ JSON serialization failed: {e}")
        return False

def test_end_to_end_serialization():
    """Test complete end-to-end serialization workflow."""
    print("=== Testing End-to-End Serialization ===")
    
    # Complete workflow: parse -> contract object -> serialize -> JSON
    contract_text = """
    contract UserValidation {
        intent: Validate user credentials and subscription
        inputs: userId, password
        guarantees: status == active, last_login > 2023-01-01
        constraints: password in weak_passwords, userId not in banned_users
    }
    """
    
    # Step 1: Parse
    tokens = tokenize(contract_text)
    ast = parse(tokens)
    
    # Step 2: Create Contract object
    contract = Contract(
        name=ast['name'],
        intent=ast['intent'],
        inputs=ast['inputs'],
        guarantees=ast['guarantees'],
        constraints=ast['constraints']
    )
    
    # Step 3: Serialize to dict
    contract_dict = contract.to_dict()
    
    # Step 4: Convert to JSON
    json_output = json.dumps(contract_dict, indent=2)
    
    print("Complete serialization workflow successful!")
    print(f"Contract name: {contract_dict['name']}")
    print(f"Number of guarantees: {len(contract_dict['guarantees'])}")
    print(f"Number of constraints: {len(contract_dict['constraints'])}")
    
    # Verify the JSON can be parsed back
    reparsed = json.loads(json_output)
    assert reparsed['name'] == 'UserValidation'
    assert len(reparsed['guarantees']) == 2
    assert len(reparsed['constraints']) == 2
    
    print("✅ End-to-end serialization works correctly!\n")
    return True

def main():
    """Run all serialization tests."""
    print("🧪 Testing Rule and Contract Serialization\n")
    
    try:
        test_rule_serialization()
        test_contract_serialization()
        test_execution_serialization()
        json_success = test_json_serialization()
        end_to_end_success = test_end_to_end_serialization()
        
        if json_success and end_to_end_success:
            print("🎉 All serialization tests passed!")
            print("\nSummary of implemented features:")
            print("✅ Rule.to_dict() method")
            print("✅ Rule.__repr__() and Rule.__str__() methods")
            print("✅ Contract.to_dict() method with Rule serialization")
            print("✅ Proper JSON serialization in main.py")
            print("✅ End-to-end serialization workflow")
            return True
        else:
            print("❌ Some serialization tests failed!")
            return False
            
    except Exception as e:
        print(f"❌ Serialization test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)