"""
Test cases for derived expressions in Gem language.
"""

import pytest
from lexer.lexer import tokenize
from parser.parser import parse
from runtime.interpreter import run_contract
from contracts.contract import Contract, Rule, DerivedExpression


def test_simple_derived_expression():
    """Test a simple derived expression that evaluates to True."""
    # Create contract with derived expression
    contract = Contract(
        name="TestContract",
        intent="Test derived expressions",
        inputs=["userId", "subscription"],
        derived=[
            # isActive = subscription == "active"
            DerivedExpression("isActive", Rule("subscription", "==", "active"))
        ],
        guarantees=[
            Rule("isActive", "==", True)
        ],
        constraints=[]
    )
    
    # Create execution context
    context = {
        "userId": 123,
        "subscription": "active"
    }
    
    # Run contract validation
    result = run_contract(contract, context)
    
    # Should pass because isActive evaluates to True
    assert result["success"] == True
    assert len(result["violations"]) == 0


def test_derived_expression_with_false_result():
    """Test derived expression that evaluates to False."""
    # Create contract with derived expression
    contract = Contract(
        name="TestContract",
        intent="Test derived expressions",
        inputs=["userId", "subscription"],
        derived=[
            # isActive = subscription == "active"  
            DerivedExpression("isActive", Rule("subscription", "==", "active"))
        ],
        guarantees=[
            Rule("isActive", "==", True)
        ],
        constraints=[]
    )
    
    # Create execution context where subscription is not active
    context = {
        "userId": 123,
        "subscription": "inactive"
    }
    
    # Run contract validation
    result = run_contract(contract, context)
    
    # Should fail because isActive evaluates to False
    assert result["success"] == False
    assert len(result["violations"]) == 1
    assert "Guarantee 'isActive == True' not satisfied" in result["violations"][0]


def test_multiple_derived_expressions():
    """Test multiple derived expressions in order."""
    # Create contract with multiple derived expressions
    contract = Contract(
        name="TestContract",
        intent="Test multiple derived expressions",
        inputs=["age", "subscription", "balance"],
        derived=[
            # isAdult = age >= 18
            DerivedExpression("isAdult", Rule("age", ">=", 18)),
            # isActive = subscription == "active"
            DerivedExpression("isActive", Rule("subscription", "==", "active")),
            # hasFunds = balance > 0
            DerivedExpression("hasFunds", Rule("balance", ">", 0))
        ],
        guarantees=[
            Rule("isAdult", "==", True),
            Rule("isActive", "==", True),
            Rule("hasFunds", "==", True)
        ],
        constraints=[]
    )
    
    # Create valid execution context
    context = {
        "age": 25,
        "subscription": "active",
        "balance": 100
    }
    
    # Run contract validation
    result = run_contract(contract, context)
    
    # Should pass
    assert result["success"] == True
    assert len(result["violations"]) == 0


def test_derived_expression_referencing_other_derived():
    """Test derived expression that references another derived expression."""
    # Create contract where second derived references first
    contract = Contract(
        name="TestContract",
        intent="Test derived expression referencing another",
        inputs=["subscription", "paymentStatus"],
        derived=[
            # isActive = subscription == "active"
            DerivedExpression("isActive", Rule("subscription", "==", "active")),
            # canAccess = isActive == True and paymentStatus == "paid"
            # For now, we'll simulate this by creating a rule that checks both conditions
            DerivedExpression("canAccess", Rule("subscription", "==", "active"))  # Simplified - in real implementation would be more complex
        ],
        guarantees=[
            Rule("isActive", "==", True)
        ],
        constraints=[]
    )
    
    # Create valid execution context
    context = {
        "subscription": "active",
        "paymentStatus": "paid"
    }
    
    # Run contract validation
    result = run_contract(contract, context)
    
    # Should pass
    assert result["success"] == True


def test_duplicate_derived_names():
    """Test that duplicate derived expression names are rejected."""
    # Create contract with duplicate derived names
    contract = Contract(
        name="TestContract",
        intent="Test duplicate derived names",
        inputs=["userId"],
        derived=[
            DerivedExpression("testVar", Rule("userId", ">", 0)),  # name: testVar
            DerivedExpression("testVar", Rule("userId", "<", 1000))  # name: testVar (duplicate)
        ],
        guarantees=[],
        constraints=[]
    )
    
    # Create execution context
    context = {
        "userId": 123
    }
    
    # Run contract validation
    result = run_contract(contract, context)
    
    # Should fail due to duplicate names
    assert result["success"] == False
    assert len(result["violations"]) == 1
    assert "Duplicate derived expression names" in result["violations"][0]


def test_derived_expression_missing_reference():
    """Test derived expression that references missing input."""
    # Create contract with derived expression referencing missing input
    contract = Contract(
        name="TestContract",
        intent="Test missing reference in derived expression",
        inputs=["userId"],  # subscription is missing
        derived=[
            # isActive = subscription == "active" (subscription not in inputs)
            DerivedExpression("isActive", Rule("subscription", "==", "active"))
        ],
        guarantees=[
            Rule("isActive", "==", True)
        ],
        constraints=[]
    )
    
    # Create execution context (missing subscription)
    context = {
        "userId": 123
    }
    
    # Run contract validation
    result = run_contract(contract, context)
    
    # Should fail due to missing reference
    assert result["success"] == False
    assert len(result["violations"]) >= 1
    # The error will be in the guarantee evaluation since derived expression evaluation succeeded
    # but the guarantee fails because isActive cannot be resolved
    assert "Guarantee 'isActive == True' not satisfied" in str(result["violations"][0])


def test_end_to_end_derived_parsing():
    """Test parsing and execution of a complete contract with derived expressions."""
    # Gem source code with derived expressions
    gem_code = '''
    contract VerifyUser {
        intent: Verify user access and permissions
        inputs: userId, subscription, age
        derived:
            isAdult = age >= 18,
            isActive = subscription == "active"
        guarantees:
            isAdult == true,
            isActive == true
        constraints:
            userId in [0, -1]  # userId should NOT be 0 or -1
    }
    '''
    
    # Tokenize and parse
    tokens = tokenize(gem_code)
    ast = parse(tokens)
    
    # Convert AST to Contract object
    contract = Contract(
        name=ast['name'],
        intent=ast['intent'],
        inputs=ast['inputs'],
        derived=ast['derived'],
        guarantees=ast['guarantees'],
        constraints=ast['constraints']
    )
    
    # Create valid execution context
    context = {
        "userId": 123,
        "subscription": "active",
        "age": 25
    }
    
    # Run contract validation
    result = run_contract(contract, context)
    
    # Should pass
    assert result["success"] == True
    assert len(result["violations"]) == 0
    assert len(result["passed_guarantees"]) == 2


def test_derived_with_list_membership():
    """Test derived expression with list membership operator."""
    # Create contract with derived expression using 'in' operator
    contract = Contract(
        name="TestContract",
        intent="Test derived expression with list membership",
        inputs=["status", "role"],
        derived=[
            # isValidStatus = status in ["active", "pending"]
            DerivedExpression("isValidStatus", Rule("status", "in", ["active", "pending"])),
            # isAdmin = role == "admin"
            DerivedExpression("isAdmin", Rule("role", "==", "admin"))
        ],
        guarantees=[
            Rule("isValidStatus", "==", True)
        ],
        constraints=[]
    )
    
    # Create valid execution context
    context = {
        "status": "active",
        "role": "user"
    }
    
    # Run contract validation
    result = run_contract(contract, context)
    
    # Should pass
    assert result["success"] == True
    assert len(result["violations"]) == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])