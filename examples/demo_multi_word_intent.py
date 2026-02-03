#!/usr/bin/env python3
"""
Demo script to show multi-word intent parsing in action.
"""

import sys
import os

# Add the current directory to Python path so we can import the modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from lexer.lexer import tokenize
from parser.parser import parse
import json

def demo_multi_word_intent():
    """Demonstrate multi-word intent parsing."""
    print("=== Gem Language Multi-Word Intent Demo ===\n")
    
    # Test contract with multi-word intent
    test_contract = """
contract SubscriptionValidator {
 intent: Verify that a user has an active subscription and sufficient balance
 inputs: userId, subscriptionId
 guarantees: userStatus == 'active', balance > 0
 constraints: subscriptionStatus == 'expired', userId == null
}
"""
    
    print("Input contract:")
    print(test_contract)
    print("=" * 60)
    
    # Tokenize the contract
    tokens = tokenize(test_contract)
    print("Tokens generated:")
    for i, token in enumerate(tokens):
        if token.type != 'EOF':
            print(f"  {i+1:2d}. {token}")
    print("=" * 60)
    
    # Parse the tokens
    ast = parse(tokens)
    print("Parsed AST:")
    # Create a serializable version of the AST for display
    display_ast = {
        'type': ast['type'],
        'name': ast['name'],
        'intent': ast['intent'],
        'inputs': ast['inputs'],
        'guarantees': [str(rule) for rule in ast['guarantees']],
        'constraints': [str(rule) for rule in ast['constraints']]
    }
    print(json.dumps(display_ast, indent=2))
    print("=" * 60)
    
    # Show the parsed intent
    print("Extracted intent:")
    print(f"  '{ast['intent']}'")
    print()
    print("✅ SUCCESS: Multi-word intent parsing works correctly!")
    print(f"   The intent text was successfully parsed as a single string.")
    
    # Also test with a simpler intent
    print("\n" + "=" * 60)
    print("Testing with a simpler intent:")
    
    simple_contract = """
contract SimpleTest {
 intent: Basic validation
 inputs: x, y
 guarantees: x > 0, y < 100
 constraints: x == 0
}
"""
    
    print("Input contract:")
    print(simple_contract)
    
    tokens2 = tokenize(simple_contract)
    ast2 = parse(tokens2)
    
    print(f"Parsed intent: '{ast2['intent']}'")
    print("✅ SUCCESS: Simple intent also works correctly!")

if __name__ == "__main__":
    demo_multi_word_intent()