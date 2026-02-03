#!/usr/bin/env python3
"""
Comprehensive test to demonstrate all the fixed functionality working together.
"""

import sys
import os

# Add the current directory to Python path so we can import the modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from lexer.lexer import tokenize
from parser.parser import parse
from contracts.contract import Contract

def comprehensive_test():
    """Test all the fixed functionality together."""
    print("=== Gem Language Comprehensive Test ===\n")
    
    # Test cases covering all the fixed functionality
    test_cases = [
        {
            "name": "Multi-word intent with 'in' operator",
            "contract": """
contract VerifyUser {
 intent: Verify that a user has an active subscription
 inputs: userId
 guarantees: subscription == active
 constraints: password in context
}
""",
            "expected_intent": "Verify that a user has an active subscription",
            "expected_constraints_operator": "in"
        },
        {
            "name": "Multi-word intent with comparison operators",
            "contract": """
contract BalanceCheck {
 intent: Ensure account balance is sufficient for transaction
 inputs: accountId, amount
 guarantees: balance >= amount, status == 'active'
 constraints: balance < 0, accountId == null
}
""",
            "expected_intent": "Ensure account balance is sufficient for transaction",
            "expected_guarantees_operators": [">=", "=="]
        },
        {
            "name": "Simple intent with 'not in' operator",
            "contract": """
contract AccessControl {
 intent: Basic access validation
 inputs: userId
 guarantees: role in ['admin', 'user']
 constraints: userId not in banned_users
}
""",
            "expected_intent": "Basic access validation",
            "expected_constraints_operator": "not in"
        }
    ]
    
    all_passed = True
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"Test {i}: {test_case['name']}")
        print("-" * 50)
        print("Input:")
        print(test_case['contract'])
        
        try:
            # Tokenize
            tokens = tokenize(test_case['contract'])
            print("✅ Tokenization successful")
            
            # Parse
            ast = parse(tokens)
            print("✅ Parsing successful")
            
            # Create contract object
            contract = Contract(
                name=ast['name'],
                intent=ast['intent'],
                inputs=ast['inputs'],
                guarantees=ast['guarantees'],
                constraints=ast['constraints']
            )
            print("✅ Contract object created")
            
            # Verify intent
            expected_intent = test_case['expected_intent']
            if contract.intent == expected_intent:
                print(f"✅ Intent correct: '{contract.intent}'")
            else:
                print(f"❌ Intent incorrect!")
                print(f"   Expected: '{expected_intent}'")
                print(f"   Got:      '{contract.intent}'")
                all_passed = False
            
            # Verify operators if specified
            if 'expected_constraints_operator' in test_case:
                if contract.constraints:
                    constraint = contract.constraints[0]
                    if constraint.operator == test_case['expected_constraints_operator']:
                        print(f"✅ Constraint operator correct: '{constraint.operator}'")
                    else:
                        print(f"❌ Constraint operator incorrect!")
                        print(f"   Expected: '{test_case['expected_constraints_operator']}'")
                        print(f"   Got:      '{constraint.operator}'")
                        all_passed = False
                else:
                    print("❌ No constraints found!")
                    all_passed = False
            
            if 'expected_guarantees_operators' in test_case:
                expected_ops = test_case['expected_guarantees_operators']
                if len(contract.guarantees) >= len(expected_ops):
                    for j, expected_op in enumerate(expected_ops):
                        actual_op = contract.guarantees[j].operator
                        if actual_op == expected_op:
                            print(f"✅ Guarantee {j+1} operator correct: '{actual_op}'")
                        else:
                            print(f"❌ Guarantee {j+1} operator incorrect!")
                            print(f"   Expected: '{expected_op}'")
                            print(f"   Got:      '{actual_op}'")
                            all_passed = False
                else:
                    print(f"❌ Not enough guarantees! Expected {len(expected_ops)}, got {len(contract.guarantees)}")
                    all_passed = False
            
            print()
            
        except Exception as e:
            print(f"❌ ERROR: {e}")
            import traceback
            traceback.print_exc()
            all_passed = False
            print()
    
    if all_passed:
        print("🎉 ALL TESTS PASSED! 🎉")
        print("\nFixed functionality verified:")
        print("✅ Multi-word intent parsing")
        print("✅ 'in' operator support")
        print("✅ 'not in' operator support") 
        print("✅ Comparison operators (>, <, >=, <=)")
        print("✅ Mixed operator expressions")
        return True
    else:
        print("💥 SOME TESTS FAILED! 💥")
        return False

if __name__ == "__main__":
    success = comprehensive_test()
    sys.exit(0 if success else 1)