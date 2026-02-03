#!/usr/bin/env python3
"""
Comprehensive test suite for Gem parser and runtime functionality.
Tests all the fixed features including multi-word intent, rule parsing, 
and rule evaluation with identifier resolution.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from lexer.lexer import tokenize
from parser.parser import parse
from contracts.contract import Contract, Rule
from runtime.interpreter import run_contract

def test_multi_word_intent():
    """Test that multi-word intent parsing works correctly."""
    print("=== Testing Multi-Word Intent ===")
    
    contract_text = """
    contract VerifyUser {
        intent: Verify that a user has an active subscription
        inputs: userId
        guarantees: subscription == active
        constraints: password in context
    }
    """
    
    tokens = tokenize(contract_text)
    ast = parse(tokens)
    
    expected_intent = "Verify that a user has an active subscription"
    actual_intent = ast['intent']
    
    print(f"Expected intent: '{expected_intent}'")
    print(f"Actual intent:   '{actual_intent}'")
    
    assert actual_intent == expected_intent, f"Intent mismatch: expected '{expected_intent}', got '{actual_intent}'"
    print("✅ Multi-word intent parsing works correctly!\n")

def test_rule_parsing_expressions():
    """Test that rule parsing handles all specified expression forms."""
    print("=== Testing Rule Expression Parsing ===")
    
    # Test different expression forms
    test_cases = [
        {
            "name": "field == value",
            "expression": "subscription == active",
            "expected_left": "subscription",
            "expected_operator": "==",
            "expected_right": "active"
        },
        {
            "name": "field in list",
            "expression": "status in [active, pending]",
            "expected_left": "status",
            "expected_operator": "in",
            "expected_right": ["active", "pending"]
        },
        {
            "name": "field in context",
            "expression": "password in context",
            "expected_left": "password",
            "expected_operator": "in",
            "expected_right": "context"
        }
    ]
    
    for test_case in test_cases:
        print(f"Testing: {test_case['name']}")
        print(f"  Expression: {test_case['expression']}")
        
        # Create a minimal contract with just this rule
        contract_text = f"""
        contract Test {{
            intent: Test contract
            inputs: test
            guarantees: {test_case['expression']}
            constraints: dummy == value
        }}
        """
        
        tokens = tokenize(contract_text)
        ast = parse(tokens)
        
        # Get the first guarantee rule
        rule = ast['guarantees'][0]
        
        print(f"  Parsed - Left: '{rule.left}', Operator: '{rule.operator}', Right: {rule.right}")
        
        # Verify the parsed components
        assert rule.left == test_case['expected_left'], f"Left operand mismatch"
        assert rule.operator == test_case['expected_operator'], f"Operator mismatch"
        if isinstance(test_case['expected_right'], list):
            assert rule.right == test_case['expected_right'], f"Right operand list mismatch"
        else:
            assert rule.right == test_case['expected_right'], f"Right operand mismatch"
        
        print("  ✅ Expression parsed correctly!\n")

def test_rule_evaluation_string():
    """Test Rule.evaluate() with string values."""
    print("=== Testing Rule Evaluation with Strings ===")
    
    # Test string equality
    rule = Rule("subscription", "==", "active")
    context = {"subscription": "active"}
    
    result = rule.evaluate(context)
    print(f"subscription == active with context {context} -> {result}")
    assert result == True, "String equality should return True"
    
    # Test string inequality
    rule = Rule("subscription", "!=", "active")
    context = {"subscription": "inactive"}
    
    result = rule.evaluate(context)
    print(f"subscription != active with context {context} -> {result}")
    assert result == True, "String inequality should return True"
    
    print("✅ String evaluation works correctly!\n")

def test_rule_evaluation_list():
    """Test Rule.evaluate() with list values."""
    print("=== Testing Rule Evaluation with Lists ===")
    
    # Test 'in' with list
    rule = Rule("status", "in", ["active", "pending"])
    context = {"status": "active"}
    
    result = rule.evaluate(context)
    print(f"status in ['active', 'pending'] with context {context} -> {result}")
    assert result == True, "'in' with list should return True"
    
    # Test 'not in' with list
    rule = Rule("status", "not in", ["active", "pending"])
    context = {"status": "inactive"}
    
    result = rule.evaluate(context)
    print(f"status not in ['active', 'pending'] with context {context} -> {result}")
    assert result == True, "'not in' with list should return True"
    
    print("✅ List evaluation works correctly!\n")

def test_rule_evaluation_identifier_resolution():
    """Test Rule.evaluate() with identifier resolution."""
    print("=== Testing Rule Evaluation with Identifier Resolution ===")
    
    # Test resolving right operand from context
    rule = Rule("subscription", "==", "status_value")
    context = {
        "subscription": "active",
        "status_value": "active"
    }
    
    result = rule.evaluate(context)
    print(f"subscription == status_value with context {context} -> {result}")
    assert result == True, "Identifier resolution should work"
    
    # Test 'in' with context as identifier
    rule = Rule("password", "in", "user_data")
    context = {
        "password": "mypass",
        "user_data": ["mypass", "otherpass"]
    }
    
    result = rule.evaluate(context)
    print(f"password in user_data with context {context} -> {result}")
    assert result == True, "Identifier resolution with 'in' should work"
    
    print("✅ Identifier resolution works correctly!\n")

def test_missing_key_handling():
    """Test that Rule.evaluate() handles missing keys gracefully."""
    print("=== Testing Missing Key Handling ===")
    
    # Test missing left operand
    rule = Rule("missing_field", "==", "value")
    context = {"other_field": "value"}
    
    result = rule.evaluate(context)
    print(f"missing_field == value with context {context} -> {result}")
    assert result == False, "Missing left operand should return False"
    
    # Test comparison with missing resolved value
    rule = Rule("field", ">", "missing_value")
    context = {
        "field": 10,
        "other_value": 5
    }
    
    result = rule.evaluate(context)
    print(f"field > missing_value with context {context} -> {result}")
    assert result == False, "Comparison with missing resolved value should return False"
    
    print("✅ Missing key handling works correctly!\n")

def test_end_to_end_example():
    """Test the complete example from the requirements."""
    print("=== Testing Complete Example ===")
    
    # Define the contract from the requirements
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
    
    print(f"Contract created: {contract.name}")
    print(f"Intent: {contract.intent}")
    print(f"Inputs: {contract.inputs}")
    print(f"Guarantees: {len(contract.guarantees)} rules")
    print(f"Constraints: {len(contract.constraints)} rules")
    
    # Test successful validation
    # For constraints, we want conditions that should NOT be true
    # So "password in banned_list" should be False to pass validation
    valid_context = {
        "userId": 123,
        "subscription": "active",
        "password": "mypass",
        "banned_list": ["hacked_pass", "old_pass"]
    }
    
    result = run_contract(contract, valid_context)
    print(f"\nValid context {valid_context}")
    print(f"Validation result: {'PASS' if result['success'] else 'FAIL'}")
    
    if result['success']:
        print("✅ Valid context passes validation!")
    else:
        print("❌ Valid context should pass validation!")
        assert False, "Valid context should pass validation"
    
    # Test failing validation (guarantee fails)
    invalid_context = {
        "userId": 123,
        "subscription": "inactive",  # This should fail the guarantee
        "password": "mypass",
        "banned_list": ["hacked_pass", "old_pass"]
    }
    
    result = run_contract(contract, invalid_context)
    print(f"\nInvalid context {invalid_context}")
    print(f"Validation result: {'PASS' if result['success'] else 'FAIL'}")
    
    if not result['success']:
        print("✅ Invalid context fails validation as expected!")
    else:
        print("❌ Invalid context should fail validation!")
        assert False, "Invalid context should fail validation"
    
    # Test constraint violation
    constraint_violation_context = {
        "userId": 123,
        "subscription": "active",
        "password": "hacked_pass",  # This is in banned_list, violating the constraint
        "banned_list": ["hacked_pass", "old_pass", "mypass"]  # Now mypass is also banned
    }
    
    result = run_contract(contract, constraint_violation_context)
    print(f"\nConstraint violation context {constraint_violation_context}")
    print(f"Validation result: {'PASS' if result['success'] else 'FAIL'}")
    
    if not result['success']:
        print("✅ Constraint violation context fails validation as expected!")
    else:
        print("❌ Constraint violation context should fail validation!")
        assert False, "Constraint violation context should fail validation"
    
    print("✅ Complete example works correctly!\n")

def test_execution_block():
    """Test execution block parsing and validation."""
    print("=== Testing Execution Block ===")
    
    # Define execution block
    execution_text = """
    execution CheckSub satisfies VerifyUser {
        return {
            subscription: active
        }
    }
    """
    
    tokens = tokenize(execution_text)
    ast = parse(tokens)
    
    print(f"Execution name: {ast['name']}")
    print(f"Satisfies contract: {ast['contract_name']}")
    print(f"Return body: {ast['body']}")
    
    assert ast['name'] == "CheckSub", "Execution name should be 'CheckSub'"
    assert ast['contract_name'] == "VerifyUser", "Should satisfy 'VerifyUser' contract"
    assert ast['body'] == {"subscription": "active"}, "Return body should match"
    
    print("✅ Execution block parsing works correctly!\n")

def main():
    """Run all tests."""
    print("🧪 Running Gem Parser and Runtime Tests\n")
    
    try:
        test_multi_word_intent()
        test_rule_parsing_expressions()
        test_rule_evaluation_string()
        test_rule_evaluation_list()
        test_rule_evaluation_identifier_resolution()
        test_missing_key_handling()
        test_end_to_end_example()
        test_execution_block()
        
        print("🎉 All tests passed! Gem parser and runtime are working correctly.")
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)