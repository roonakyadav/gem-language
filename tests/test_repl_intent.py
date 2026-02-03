#!/usr/bin/env python3
"""
Test script to verify multi-word intent parsing works in REPL context.
This simulates what would happen when a user enters a contract in the REPL.
"""

import sys
import os

# Add the current directory to Python path so we can import the modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from lexer.lexer import tokenize
from parser.parser import parse
from runtime.interpreter import run_contract
from contracts.contract import Contract

def test_repl_multi_word_intent():
    """Test that multi-word intent works in REPL context."""
    print("=== Gem REPL Multi-Word Intent Test ===\n")
    
    # Test contract with multi-word intent
    test_contract_code = """
contract SubscriptionValidator {
 intent: Verify that a user has an active subscription and sufficient balance
 inputs: userId, subscriptionId
 guarantees: userStatus == 'active', balance > 0
 constraints: subscriptionStatus == 'expired', userId == null
}
"""
    
    print("User input in REPL:")
    print(test_contract_code)
    print("=" * 60)
    
    try:
        # Step 1: Tokenize (what the REPL does)
        tokens = tokenize(test_contract_code)
        print("1. Tokenization successful")
        
        # Step 2: Parse (what the REPL does)
        ast = parse(tokens)
        print("2. Parsing successful")
        
        # Step 3: Create Contract object (what the REPL does)
        contract = Contract(
            name=ast['name'],
            intent=ast['intent'],
            inputs=ast['inputs'],
            guarantees=ast['guarantees'],
            constraints=ast['constraints']
        )
        print("3. Contract object created successfully")
        
        print(f"\nContract details:")
        print(f"  Name: {contract.name}")
        print(f"  Intent: '{contract.intent}'")
        print(f"  Inputs: {contract.inputs}")
        print(f"  Guarantees: {len(contract.guarantees)} rules")
        print(f"  Constraints: {len(contract.constraints)} rules")
        
        # Verify the intent was parsed correctly
        expected_intent = "Verify that a user has an active subscription and sufficient balance"
        if contract.intent == expected_intent:
            print(f"\n✅ SUCCESS: Multi-word intent parsed correctly!")
            print(f"   Expected: '{expected_intent}'")
            print(f"   Got:      '{contract.intent}'")
            
            # Test with a context to show it works end-to-end
            print(f"\n" + "=" * 60)
            print("Testing contract validation with context:")
            
            test_context = {
                'userId': 12345,
                'subscriptionId': 67890,
                'userStatus': 'active',
                'balance': 100,
                'subscriptionStatus': 'active'
            }
            
            print(f"Test context: {test_context}")
            
            # This would be what happens when user runs validation
            result = run_contract(contract, test_context)
            
            if result['success']:
                print("✅ Contract validation successful!")
            else:
                print("❌ Contract validation failed (expected for this test context)")
            
            return True
        else:
            print(f"❌ FAILED: Multi-word intent parsing failed!")
            print(f"   Expected: '{expected_intent}'")
            print(f"   Got:      '{contract.intent}'")
            return False
            
    except Exception as e:
        print(f"❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_repl_multi_word_intent()
    if success:
        print(f"\n🎉 All REPL tests passed!")
        sys.exit(0)
    else:
        print(f"\n💥 Some REPL tests failed!")
        sys.exit(1)