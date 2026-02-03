"""
Test cases for static contract validation in Gem language.
"""

import pytest
from contracts.contract import Contract, Rule, DerivedExpression
from contracts.validator import ContractValidator, validate_contract


def test_valid_contract_passes():
    """Test that a valid contract passes static validation."""
    contract = Contract(
        name="ValidContract",
        intent="Test valid contract",
        inputs=["userId", "subscription"],
        derived=[
            DerivedExpression("isActive", Rule("subscription", "==", "active"))
        ],
        guarantees=[
            Rule("isActive", "==", True)
        ],
        constraints=[
            Rule("userId", "in", [0, -1])  # userId should NOT be 0 or -1
        ]
    )
    
    result = validate_contract(contract)
    
    assert result["success"] == True
    assert len(result["errors"]) == 0
    assert len(result["warnings"]) == 0


def test_contract_without_name_fails():
    """Test that a contract without a name fails validation."""
    contract = Contract(
        name="",  # Empty name
        intent="Test contract without name",
        inputs=["userId"],
        guarantees=[Rule("userId", ">", 0)]
    )
    
    result = validate_contract(contract)
    
    assert result["success"] == False
    assert len(result["errors"]) == 1
    assert "Contract must have a name" in result["errors"][0]


def test_duplicate_input_names_fail():
    """Test that duplicate input names are caught."""
    contract = Contract(
        name="TestContract",
        intent="Test duplicate inputs",
        inputs=["userId", "userId", "subscription"],  # Duplicate userId
        guarantees=[Rule("userId", ">", 0)]
    )
    
    result = validate_contract(contract)
    
    assert result["success"] == False
    assert len(result["errors"]) == 1
    assert "Duplicate input names" in result["errors"][0]


def test_duplicate_derived_names_fail():
    """Test that duplicate derived expression names are caught."""
    contract = Contract(
        name="TestContract",
        intent="Test duplicate derived",
        inputs=["userId", "subscription"],
        derived=[
            DerivedExpression("testVar", Rule("userId", ">", 0)),
            DerivedExpression("testVar", Rule("subscription", "==", "active"))  # Duplicate name
        ],
        guarantees=[Rule("testVar", "==", True)]
    )
    
    result = validate_contract(contract)
    
    assert result["success"] == False
    assert len(result["errors"]) == 1
    assert "Duplicate derived expression names" in result["errors"][0]


def test_unknown_symbol_in_derived_expression():
    """Test that unknown symbols in derived expressions are caught."""
    contract = Contract(
        name="TestContract",
        intent="Test unknown symbol",
        inputs=["userId"],  # subscription is missing
        derived=[
            DerivedExpression("isActive", Rule("subscription", "==", "active"))  # subscription not in inputs
        ],
        guarantees=[Rule("isActive", "==", True)]
    )
    
    result = validate_contract(contract)
    
    assert result["success"] == False
    assert len(result["errors"]) >= 1
    assert "Unknown symbol 'subscription'" in result["errors"][0]


def test_unknown_symbol_in_guarantee():
    """Test that unknown symbols in guarantees are caught."""
    contract = Contract(
        name="TestContract",
        intent="Test unknown symbol in guarantee",
        inputs=["userId"],
        guarantees=[
            Rule("isActive", "==", True)  # isActive not defined
        ]
    )
    
    result = validate_contract(contract)
    
    assert result["success"] == False
    assert len(result["errors"]) >= 1
    assert "Unknown symbol 'isActive'" in result["errors"][0]


def test_unknown_symbol_in_constraint():
    """Test that unknown symbols in constraints are caught."""
    contract = Contract(
        name="TestContract",
        intent="Test unknown symbol in constraint",
        inputs=["userId"],
        constraints=[
            Rule("isAdmin", "==", True)  # isAdmin not defined
        ]
    )
    
    result = validate_contract(contract)
    
    assert result["success"] == False
    assert len(result["errors"]) >= 1
    assert "Unknown symbol 'isAdmin'" in result["errors"][0]


def test_circular_derived_dependencies():
    """Test that circular dependencies in derived expressions are caught."""
    contract = Contract(
        name="TestContract",
        intent="Test circular dependencies",
        inputs=["value1", "value2"],
        derived=[
            DerivedExpression("derived1", Rule("derived2", "==", True)),  # derived1 depends on derived2
            DerivedExpression("derived2", Rule("derived1", "==", True))   # derived2 depends on derived1
        ],
        guarantees=[Rule("derived1", "==", True)]
    )
    
    result = validate_contract(contract)
    
    assert result["success"] == False
    assert len(result["errors"]) >= 1
    assert "Circular dependency detected" in result["errors"][0]


def test_forward_reference_in_derived_expressions():
    """Test that forward references in derived expressions are caught."""
    contract = Contract(
        name="TestContract",
        intent="Test forward reference",
        inputs=["value"],
        derived=[
            DerivedExpression("derived1", Rule("derived2", "==", True)),  # derived1 references derived2 (forward reference)
            DerivedExpression("derived2", Rule("value", ">", 0))
        ],
        guarantees=[Rule("derived1", "==", True)]
    )
    
    result = validate_contract(contract)
    
    assert result["success"] == False
    assert len(result["errors"]) >= 1
    assert "Unknown symbol 'derived2'" in result["errors"][0]


def test_invalid_rule_operator():
    """Test that invalid operators in rules are caught."""
    contract = Contract(
        name="TestContract",
        intent="Test invalid operator",
        inputs=["userId"],
        guarantees=[
            Rule("userId", "invalid_operator", 0)  # Invalid operator
        ]
    )
    
    result = validate_contract(contract)
    
    assert result["success"] == False
    assert len(result["errors"]) >= 1
    assert "Unsupported operator 'invalid_operator'" in result["errors"][0]


def test_empty_rule_operands():
    """Test that empty operands in rules are caught."""
    contract = Contract(
        name="TestContract",
        intent="Test empty operands",
        inputs=["userId"],
        guarantees=[
            Rule("", "==", 0),  # Empty left operand
            Rule("userId", "==", None)  # Empty right operand
        ]
    )
    
    result = validate_contract(contract)
    
    assert result["success"] == False
    assert len(result["errors"]) >= 2
    assert "Left operand is empty" in result["errors"][0]
    assert "Right operand is empty" in result["errors"][1]


def test_valid_complex_contract():
    """Test a complex valid contract with multiple derived expressions."""
    contract = Contract(
        name="ComplexUserAccess",
        intent="Control user access based on multiple criteria",
        inputs=["userId", "age", "subscription", "role"],
        derived=[
            DerivedExpression("isAdult", Rule("age", ">=", 18)),
            DerivedExpression("isActive", Rule("subscription", "==", "active")),
            DerivedExpression("isAdmin", Rule("role", "==", "admin"))
        ],
        guarantees=[
            Rule("isAdult", "==", True),
            Rule("isActive", "==", True)
        ],
        constraints=[
            Rule("userId", "in", [0, -1])  # userId should NOT be 0 or -1
        ]
    )
    
    result = validate_contract(contract)
    
    assert result["success"] == True
    assert len(result["errors"]) == 0
    assert len(result["warnings"]) == 0


def test_contract_with_warnings():
    """Test that contracts without intent generate warnings."""
    contract = Contract(
        name="NoIntentContract",
        intent="",  # Empty intent
        inputs=["userId"],
        guarantees=[Rule("userId", ">", 0)]
    )
    
    result = validate_contract(contract)
    
    assert result["success"] == True  # Warnings don't fail validation
    assert len(result["warnings"]) == 1
    assert "no intent specified" in result["warnings"][0]


def test_derived_expression_references_input():
    """Test that derived expressions can reference inputs."""
    contract = Contract(
        name="TestContract",
        intent="Test derived referencing input",
        inputs=["age"],
        derived=[
            DerivedExpression("isAdult", Rule("age", ">=", 18))
        ],
        guarantees=[Rule("isAdult", "==", True)]
    )
    
    result = validate_contract(contract)
    
    assert result["success"] == True
    assert len(result["errors"]) == 0


def test_derived_expression_references_previous_derived():
    """Test that derived expressions can reference previously defined derived expressions."""
    contract = Contract(
        name="TestContract",
        intent="Test derived referencing previous derived",
        inputs=["age", "subscription"],
        derived=[
            DerivedExpression("isAdult", Rule("age", ">=", 18)),
            DerivedExpression("canAccess", Rule("isAdult", "==", True))  # References previous derived
        ],
        guarantees=[Rule("canAccess", "==", True)]
    )
    
    result = validate_contract(contract)
    
    assert result["success"] == True
    assert len(result["errors"]) == 0


def test_invalid_contract_object():
    """Test that invalid contract objects are caught."""
    # Pass a string instead of a Contract object
    result = validate_contract("not a contract")
    
    assert result["success"] == False
    assert len(result["errors"]) == 1
    assert "Invalid contract object type" in result["errors"][0]


def test_empty_guarantee_and_constraint_blocks():
    """Test that empty guarantee and constraint blocks are valid."""
    contract = Contract(
        name="TestContract",
        intent="Test empty blocks",
        inputs=["userId"],
        derived=[],
        guarantees=[],  # Empty guarantees
        constraints=[]  # Empty constraints
    )
    
    result = validate_contract(contract)
    
    # Empty blocks are valid - they just don't impose any requirements
    assert result["success"] == True
    assert len(result["errors"]) == 0


def test_mixed_valid_and_invalid_elements():
    """Test contract with both valid and invalid elements."""
    contract = Contract(
        name="MixedContract",
        intent="Test mixed validation",
        inputs=["userId", "userId"],  # Invalid: duplicate
        derived=[
            DerivedExpression("isActive", Rule("subscription", "==", "active"))  # Invalid: subscription not in inputs
        ],
        guarantees=[
            Rule("isActive", "==", True),
            Rule("unknownVar", "==", True)  # Invalid: unknown symbol
        ],
        constraints=[
            Rule("userId", "invalid_op", 0)  # Invalid: unsupported operator
        ]
    )
    
    result = validate_contract(contract)
    
    assert result["success"] == False
    assert len(result["errors"]) >= 4  # Should catch multiple errors
    
    # Check that all expected error types are present
    error_messages = [str(error) for error in result["errors"]]
    assert any("Duplicate input names" in msg for msg in error_messages)
    assert any("Unknown symbol 'subscription'" in msg for msg in error_messages)
    assert any("Unknown symbol 'unknownVar'" in msg for msg in error_messages)
    assert any("Unsupported operator 'invalid_op'" in msg for msg in error_messages)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])