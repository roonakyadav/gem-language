"""
Demo of derived expressions in Gem language.
"""

from lexer.lexer import tokenize
from parser.parser import parse
from runtime.interpreter import run_contract
from contracts.contract import Contract


def demo_derived_expressions():
    """Demonstrate derived expressions feature."""
    
    # Gem contract with derived expressions
    gem_code = '''
    contract UserAccessControl {
        intent: Control user access based on subscription status and age
        inputs: userId, subscription, age, role
        derived:
            isAdult = age >= 18,
            isActive = subscription == "active",
            isAdmin = role == "admin"
        guarantees:
            isAdult == true,
            isActive == true
        constraints:
            userId in [0, -1]  # userId should NOT be 0 or -1
    }
    '''
    
    print("=== Derived Expressions Demo ===")
    print("Gem Contract:")
    print(gem_code)
    print()
    
    # Parse the contract
    tokens = tokenize(gem_code)
    ast = parse(tokens)
    
    # Create Contract object
    contract = Contract(
        name=ast['name'],
        intent=ast['intent'],
        inputs=ast['inputs'],
        derived=ast['derived'],
        guarantees=ast['guarantees'],
        constraints=ast['constraints']
    )
    
    print(f"Contract parsed successfully!")
    print(f"Name: {contract.name}")
    print(f"Intent: {contract.intent}")
    print(f"Inputs: {contract.inputs}")
    print(f"Derived expressions: {len(contract.derived)}")
    for derived in contract.derived:
        print(f"  - {derived}")
    print(f"Guarantees: {len(contract.guarantees)}")
    print(f"Constraints: {len(contract.constraints)}")
    print()
    
    # Test cases
    test_cases = [
        {
            "name": "Valid adult user with active subscription",
            "context": {
                "userId": 123,
                "subscription": "active",
                "age": 25,
                "role": "user"
            },
            "expected": "PASS"
        },
        {
            "name": "Minor user with active subscription",
            "context": {
                "userId": 789,
                "subscription": "active",
                "age": 15,
                "role": "user"
            },
            "expected": "FAIL"
        },
        {
            "name": "Adult user with inactive subscription",
            "context": {
                "userId": 456,
                "subscription": "inactive",
                "age": 25,
                "role": "user"
            },
            "expected": "FAIL"
        },
        {
            "name": "Invalid userId (0)",
            "context": {
                "userId": 0,
                "subscription": "active",
                "age": 25,
                "role": "user"
            },
            "expected": "FAIL"
        }
    ]
    
    print("=== Test Results ===")
    for i, test_case in enumerate(test_cases, 1):
        print(f"Test {i}: {test_case['name']}")
        print(f"Context: {test_case['context']}")
        
        result = run_contract(contract, test_case['context'])
        
        status = "✅ PASS" if result['success'] else "❌ FAIL"
        print(f"Result: {status}")
        
        if result['violations']:
            print("Violations:")
            for violation in result['violations']:
                print(f"  - {violation}")
        
        print(f"Expected: {test_case['expected']}")
        print("-" * 50)
    
    print("\n=== Summary ===")
    print("Derived expressions allow you to:")
    print("1. Define computed values that can be reused in guarantees/constraints")
    print("2. Create complex business logic in a declarative way")
    print("3. Reference other derived expressions (top-down evaluation)")
    print("4. Keep contracts clean and readable")


if __name__ == "__main__":
    demo_derived_expressions()