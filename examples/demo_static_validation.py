"""
Demo of static contract validation in Gem language.
"""

from contracts.contract import Contract, Rule, DerivedExpression
from contracts.validator import validate_contract


def demo_static_validation():
    """Demonstrate static contract validation features."""
    
    print("=== Static Contract Validation Demo ===")
    print()
    
    # Example 1: Valid contract
    print("1. Valid Contract Example:")
    valid_contract = Contract(
        name="UserAccessControl",
        intent="Control user access based on subscription status",
        inputs=["userId", "subscription", "age"],
        derived=[
            DerivedExpression("isAdult", Rule("age", ">=", 18)),
            DerivedExpression("isActive", Rule("subscription", "==", "active"))
        ],
        guarantees=[
            Rule("isAdult", "==", True),
            Rule("isActive", "==", True)
        ],
        constraints=[
            Rule("userId", "in", [0, -1])  # userId should NOT be 0 or -1
        ]
    )
    
    result = validate_contract(valid_contract)
    print(f"Contract: {valid_contract.name}")
    print(f"Valid: {result['success']}")
    if result['errors']:
        print("Errors:")
        for error in result['errors']:
            print(f"  - {error}")
    if result['warnings']:
        print("Warnings:")
        for warning in result['warnings']:
            print(f"  - {warning}")
    print()
    
    # Example 2: Contract with unknown symbol
    print("2. Contract with Unknown Symbol:")
    invalid_contract1 = Contract(
        name="InvalidContract1",
        intent="Test unknown symbol",
        inputs=["userId"],  # subscription is missing
        derived=[
            DerivedExpression("isActive", Rule("subscription", "==", "active"))  # subscription not in inputs
        ],
        guarantees=[Rule("isActive", "==", True)]
    )
    
    result = validate_contract(invalid_contract1)
    print(f"Contract: {invalid_contract1.name}")
    print(f"Valid: {result['success']}")
    if result['errors']:
        print("Errors:")
        for error in result['errors']:
            print(f"  - {error}")
    print()
    
    # Example 3: Contract with circular dependencies
    print("3. Contract with Circular Dependencies:")
    invalid_contract2 = Contract(
        name="InvalidContract2",
        intent="Test circular dependencies",
        inputs=["value1", "value2"],
        derived=[
            DerivedExpression("derived1", Rule("derived2", "==", True)),  # derived1 depends on derived2
            DerivedExpression("derived2", Rule("derived1", "==", True))   # derived2 depends on derived1
        ],
        guarantees=[Rule("derived1", "==", True)]
    )
    
    result = validate_contract(invalid_contract2)
    print(f"Contract: {invalid_contract2.name}")
    print(f"Valid: {result['success']}")
    if result['errors']:
        print("Errors:")
        for error in result['errors']:
            print(f"  - {error}")
    print()
    
    # Example 4: Contract with invalid operator
    print("4. Contract with Invalid Operator:")
    invalid_contract3 = Contract(
        name="InvalidContract3",
        intent="Test invalid operator",
        inputs=["userId"],
        guarantees=[
            Rule("userId", "invalid_operator", 0)  # Invalid operator
        ]
    )
    
    result = validate_contract(invalid_contract3)
    print(f"Contract: {invalid_contract3.name}")
    print(f"Valid: {result['success']}")
    if result['errors']:
        print("Errors:")
        for error in result['errors']:
            print(f"  - {error}")
    print()
    
    # Example 5: Contract with duplicate names
    print("5. Contract with Duplicate Names:")
    invalid_contract4 = Contract(
        name="InvalidContract4",
        intent="Test duplicate names",
        inputs=["userId", "userId"],  # Duplicate input
        derived=[
            DerivedExpression("testVar", Rule("userId", ">", 0)),
            DerivedExpression("testVar", Rule("userId", "<", 1000))  # Duplicate derived name
        ],
        guarantees=[Rule("testVar", "==", True)]
    )
    
    result = validate_contract(invalid_contract4)
    print(f"Contract: {invalid_contract4.name}")
    print(f"Valid: {result['success']}")
    if result['errors']:
        print("Errors:")
        for error in result['errors']:
            print(f"  - {error}")
    print()
    
    print("=== Summary ===")
    print("Static validation catches:")
    print("1. Unknown symbol references")
    print("2. Circular dependencies in derived expressions")
    print("3. Invalid operators in rules")
    print("4. Duplicate names (inputs, derived expressions)")
    print("5. Empty operands in rules")
    print("6. Missing contract name")
    print("7. Structural issues before execution")
    print()
    print("Benefits:")
    print("- Fail fast with clear error messages")
    print("- Prevent runtime errors")
    print("- Improve contract reliability")
    print("- Enable better tooling support")


if __name__ == "__main__":
    demo_static_validation()