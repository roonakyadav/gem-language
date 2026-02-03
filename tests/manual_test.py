#!/usr/bin/env python3
"""
Manual test script to verify the complete workflow works correctly.
"""

from lexer.lexer import tokenize
from parser.parser import parse
from contracts.contract import Contract, Execution
from runtime.interpreter import run_execution

def test_complete_workflow():
    """Test the complete workflow: define contract -> define execution -> run execution"""
    print("🧪 Testing Complete Workflow")
    print("=" * 50)
    
    # Storage for contracts and executions
    contracts_storage = {}
    executions_storage = {}
    
    # Step 1: Define a contract
    print("\n1️⃣  Defining contract...")
    contract_text = '''
contract TestContract {
    intent: Test contract for validation
    inputs: x, y
    guarantees: x > 0, y < 10
    constraints: x in forbidden_values
}
'''
    
    tokens = tokenize(contract_text)
    contract_ast = parse(tokens)
    contract = Contract(
        name=contract_ast['name'],
        intent=contract_ast['intent'],
        inputs=contract_ast['inputs'],
        guarantees=contract_ast['guarantees'],
        constraints=contract_ast['constraints']
    )
    contracts_storage[contract.name] = contract
    print(f"✅ Contract '{contract.name}' defined with intent: '{contract.intent}'")
    
    # Step 2: Define an execution that satisfies the contract
    print("\n2️⃣  Defining valid execution...")
    execution_text1 = '''
execution ValidExec satisfies TestContract {
    return {
        x: 5,
        y: 8,  # This satisfies y < 10
        forbidden_values: [10, 20, 30]
    }
}
'''
    
    tokens = tokenize(execution_text1)
    execution_ast1 = parse(tokens)
    execution1 = Execution(
        name=execution_ast1['name'],
        contract_name=execution_ast1['contract_name'],
        body=execution_ast1['body']
    )
    executions_storage[execution1.name] = execution1
    print(f"✅ Execution '{execution1.name}' defined for contract '{execution1.contract_name}'")
    
    # Step 3: Define an execution that violates the contract
    print("\n3️⃣  Defining invalid execution...")
    execution_text2 = '''
execution InvalidExec satisfies TestContract {
    return {
        x: 5,
        y: 15,  # This violates y < 10
        forbidden_values: [10, 20, 30]
    }
}
'''
    
    tokens = tokenize(execution_text2)
    execution_ast2 = parse(tokens)
    execution2 = Execution(
        name=execution_ast2['name'],
        contract_name=execution_ast2['contract_name'],
        body=execution_ast2['body']
    )
    executions_storage[execution2.name] = execution2
    print(f"✅ Execution '{execution2.name}' defined for contract '{execution2.contract_name}'")
    
    # Step 4: Run the valid execution
    print("\n4️⃣  Running valid execution...")
    result1 = run_execution(execution1, contracts_storage)
    print(f"Result: {'SUCCESS' if result1['success'] else 'FAILURE'}")
    print(f"Contract: {result1['contract_name']}")
    if result1['success']:
        print("✅ Valid execution PASSED as expected")
    else:
        print("❌ Valid execution FAILED unexpectedly")
        print("Violations:", result1['violations'])
    
    # Step 5: Run the invalid execution
    print("\n5️⃣  Running invalid execution...")
    result2 = run_execution(execution2, contracts_storage)
    print(f"Result: {'SUCCESS' if result2['success'] else 'FAILURE'}")
    print(f"Contract: {result2['contract_name']}")
    if not result2['success']:
        print("✅ Invalid execution FAILED as expected")
        print("Violations:")
        for violation in result2['violations']:
            print(f"  - {violation}")
    else:
        print("❌ Invalid execution PASSED unexpectedly")
    
    # Step 6: Test with missing contract reference
    print("\n6️⃣  Testing missing contract reference...")
    execution3 = Execution("BadExec", "NonExistentContract", {"test": "data"})
    result3 = run_execution(execution3, contracts_storage)
    print(f"Result: {'SUCCESS' if result3['success'] else 'FAILURE'}")
    if not result3['success']:
        print("✅ Missing contract error handled correctly")
        print(f"Error: {result3['violations'][0]}")
    else:
        print("❌ Missing contract should have failed")
    
    # Summary
    print("\n" + "=" * 50)
    print("🎯 Test Results:")
    print(f"  Valid execution: {'✅ PASS' if result1['success'] else '❌ FAIL'}")
    print(f"  Invalid execution: {'✅ PASS' if not result2['success'] else '❌ FAIL'}")
    print(f"  Missing contract: {'✅ PASS' if not result3['success'] else '❌ FAIL'}")
    
    if result1['success'] and not result2['success'] and not result3['success']:
        print("\n🎉 All tests PASSED! The intent fix is working correctly.")
        return True
    else:
        print("\n❌ Some tests FAILED!")
        return False

if __name__ == "__main__":
    success = test_complete_workflow()
    exit(0 if success else 1)