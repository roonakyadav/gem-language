#!/usr/bin/env python3
"""
Test script to verify the 'in' operator fix.
"""

import sys
import os

# Add the current directory to Python path so we can import the modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from lexer.lexer import tokenize
from parser.parser import parse

def test_in_operator():
    """Test that the 'in' operator works correctly."""
    print("Testing 'in' operator parsing...")
    
    # Test contract with 'in' operator in constraints
    test_contract = """
contract VerifyUser {
 intent: Verify that a user has an active subscription
 inputs: userId
 guarantees: subscription == active
 constraints: password in context
}
"""
    
    print("Input contract:")
    print(test_contract)
    print("=" * 50)
    
    try:
        # Tokenize the contract
        tokens = tokenize(test_contract)
        print("Tokens:")
        for token in tokens:
            if token.type != 'EOF':
                print(f"  {token}")
        print("=" * 50)
        
        # Parse the tokens
        ast = parse(tokens)
        print("Parsed AST:")
        print(f"  Type: {ast['type']}")
        print(f"  Name: {ast['name']}")
        print(f"  Intent: '{ast['intent']}'")
        print(f"  Inputs: {ast['inputs']}")
        print(f"  Guarantees: {len(ast['guarantees'])} rules")
        print(f"  Constraints: {len(ast['constraints'])} rules")
        
        # Check the constraint
        if ast['constraints']:
            constraint = ast['constraints'][0]
            print(f"  First constraint: {constraint}")
            if constraint.operator == 'in':
                print("✅ SUCCESS: 'in' operator parsed correctly!")
                return True
            else:
                print(f"❌ FAILED: Expected 'in' operator, got '{constraint.operator}'")
                return False
        else:
            print("❌ FAILED: No constraints found!")
            return False
            
    except Exception as e:
        print(f"❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_in_operator()
    if success:
        print("\n🎉 'in' operator test passed!")
        sys.exit(0)
    else:
        print("\n💥 'in' operator test failed!")
        sys.exit(1)