#!/usr/bin/env python3
"""
Test script to verify multi-word intent parsing functionality.
"""

import sys
import os

# Add the current directory to Python path so we can import the modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from lexer.lexer import tokenize
from parser.parser import parse

def test_multi_word_intent():
    """Test that multi-word intent is parsed correctly."""
    print("Testing multi-word intent parsing...")
    
    # Test contract with multi-word intent
    test_contract = """
contract TestContract {
 intent: Verify that a user has an active subscription and sufficient balance
 inputs: userId, subscriptionId
 guarantees: userStatus == 'active', balance > 0
 constraints: subscriptionStatus == 'expired', userId == null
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
        print("=" * 50)
        
        # Verify the intent was parsed correctly
        expected_intent = "Verify that a user has an active subscription and sufficient balance"
        if ast['intent'] == expected_intent:
            print("✅ SUCCESS: Multi-word intent parsed correctly!")
            print(f"   Expected: '{expected_intent}'")
            print(f"   Got:      '{ast['intent']}'")
            return True
        else:
            print("❌ FAILED: Multi-word intent parsing failed!")
            print(f"   Expected: '{expected_intent}'")
            print(f"   Got:      '{ast['intent']}'")
            return False
            
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False

if __name__ == "__main__":
    success = test_multi_word_intent()
    if success:
        print("\n🎉 All tests passed!")
        sys.exit(0)
    else:
        print("\n💥 Some tests failed!")
        sys.exit(1)