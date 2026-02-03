#!/usr/bin/env python3
"""
Main entry point for the Gem programming language.
Implements a minimal REPL that reads code, tokenizes it,
parses it, and prints the parsed contract as a Python object or formatted JSON.
"""

import json
from lexer.lexer import tokenize
from parser.parser import parse
from runtime.interpreter import run, run_contract, run_execution
from contracts.contract import Contract, Execution
from colorama import init, Fore, Style

# Initialize colorama
init(autoreset=True)


def display_validation_result(result, contract_name):
    """Display validation results with color coding and detailed breakdown."""
    if result['success']:
        print(Fore.GREEN + f"\n✅ Contract '{contract_name}' is SATISFIED in the given context!")
        
        # Display passed guarantees and constraints
        if result['passed_guarantees']:
            print(Fore.GREEN + f"\nPassed Guarantees ({len(result['passed_guarantees'])}):")
            for guarantee in result['passed_guarantees']:
                print(f"  ✓ {guarantee}")
        
        if result['passed_constraints']:
            print(Fore.GREEN + f"\nPassed Constraints ({len(result['passed_constraints'])}):")
            for constraint in result['passed_constraints']:
                print(f"  ✓ {constraint}")
    else:
        print(Fore.RED + f"\n❌ Contract '{contract_name}' is VIOLATED in the given context!")
        
        # Display failed guarantees
        if result['failed_guarantees']:
            print(Fore.RED + f"\nFailed Guarantees ({len(result['failed_guarantees'])}):")
            for guarantee in result['failed_guarantees']:
                print(f"  ✗ {guarantee}")
        
        # Display violated constraints
        if result['violated_constraints']:
            print(Fore.RED + f"\nViolated Constraints ({len(result['violated_constraints'])}):")
            for constraint in result['violated_constraints']:
                print(f"  ✗ {constraint}")
        
        # Display general violations
        if result['violations']:
            print(Fore.RED + "\nAll Violations:")
            for i, violation in enumerate(result['violations'], 1):
                print(f"  {i}. {violation}")


def main():
    """
    Main function to run the Gem language REPL.
    """
    print("Welcome to the Gem programming language!")
    print("Gem is a language where every program is a contract.")
    print("Each contract defines: intent, inputs, guarantees, and constraints.")
    print("\nExample of a contract with multi-word intent:")
    print("contract SubscriptionValidator {")
    print(" intent: Verify that a user has an active subscription and sufficient balance")
    print(" inputs: userId, subscriptionId")
    print(" guarantees: userStatus == 'active', balance > 0")
    print(" constraints: subscriptionStatus == 'expired', userId == null")
    print("}")
    print("\nEnter contract definitions in the format:")
    print("contract ContractName {")
    print(" intent: <free text>")
    print(" inputs: a, b, c")
    print(" guarantees: guarantee 1, guarantee 2")
    print(" constraints: constraint 1, constraint 2")
    print("}")
    print("Or define execution blocks in the format:")
    print("execution ExecutionName satisfies ContractName {")
    print(" return {")
    print("   key1: value1,")
    print("   key2: value2")
    print(" }")
    print("}")
    print("Available commands:")
    print("- list contracts: Show all defined contracts")
    print("- list executions: Show all defined executions")
    print("- run execution X: Run a specific execution by name")
    print("- exit: Quit the REPL")
    print("Type 'exit' to quit.\n")
    
    # Dictionary to store defined contracts and executions
    contracts = {}
    executions = {}
    
    while True:
        try:
            # Check if the input is a multi-line contract or execution block
            code = input("gem> ")
            
            # Handle commands
            if code.lower().strip() == 'exit':
                print("Goodbye!")
                break
            elif code.lower().strip() == 'list contracts':
                if contracts:
                    print(Fore.CYAN + "Defined Contracts:")
                    for name in contracts.keys():
                        print(f"  - {name}")
                else:
                    print(Fore.YELLOW + "No contracts defined yet.")
                continue
            elif code.lower().strip() == 'list executions':
                if executions:
                    print(Fore.CYAN + "Defined Executions:")
                    for name in executions.keys():
                        execution = executions[name]
                        print(f"  - {name} (satisfies {execution.contract_name})")
                else:
                    print(Fore.YELLOW + "No executions defined yet.")
                continue
            elif code.lower().strip().startswith('run execution '):
                # Parse execution name
                execution_name = code.strip()[14:].strip()  # Remove 'run execution ' prefix
                if execution_name in executions:
                    execution = executions[execution_name]
                    print(Fore.CYAN + f"Running execution '{execution_name}'...")
                    
                    # Run the execution against its referenced contract
                    execution_result = run_execution(execution, contracts)
                    
                    # Print execution result with improved formatting and colors
                    if execution_result['success']:
                        print(Fore.GREEN + f"\n✅ Execution '{execution.name}' SATISFIES contract '{execution_result['contract_name']}'!")
                        
                        # Display passed guarantees and constraints
                        if execution_result['passed_guarantees']:
                            print(Fore.GREEN + f"Passed Guarantees ({len(execution_result['passed_guarantees'])}):")
                            for guarantee in execution_result['passed_guarantees']:
                                print(f"  ✓ {guarantee}")
                        
                        if execution_result['passed_constraints']:
                            print(Fore.GREEN + f"Passed Constraints ({len(execution_result['passed_constraints'])}):")
                            for constraint in execution_result['passed_constraints']:
                                print(f"  ✓ {constraint}")
                    else:
                        print(Fore.RED + f"\n❌ Execution '{execution.name}' DOES NOT Satisfy contract '{execution_result['contract_name']}'!")
                        
                        # Display failed guarantees
                        if execution_result['failed_guarantees']:
                            print(Fore.RED + f"Failed Guarantees ({len(execution_result['failed_guarantees'])}):")
                            for guarantee in execution_result['failed_guarantees']:
                                print(f"  ✗ {guarantee}")
                        
                        # Display violated constraints
                        if execution_result['violated_constraints']:
                            print(Fore.RED + f"Violated Constraints ({len(execution_result['violated_constraints'])}):")
                            for constraint in execution_result['violated_constraints']:
                                print(f"  ✗ {constraint}")
                        
                        # Display general violations
                        if execution_result['violations']:
                            print(Fore.RED + "\nAll Violations:")
                            for i, violation in enumerate(execution_result['violations'], 1):
                                print(f"  {i}. {violation}")
                else:
                    print(Fore.RED + f"Execution '{execution_name}' not found. Use 'list executions' to see available executions.")
                continue
            
            # Check if the input starts a multi-line definition
            if (code.strip().startswith("contract ") or code.strip().startswith("execution ")) and not code.rstrip().endswith("}"):
                # Multi-line input - collect until we get a complete definition (balanced braces)
                print("... ", end="")
                line = input()
                code += "\n" + line
                
                brace_count = 0
                for char in code:
                    if char == '{':
                        brace_count += 1
                    elif char == '}':
                        brace_count -= 1
                
                while brace_count > 0:
                    print("... ", end="")
                    line = input()
                    code += "\n" + line
                    for char in line:
                        if char == '{':
                            brace_count += 1
                        elif char == '}':
                            brace_count -= 1
            
            # Tokenize the input
            tokens = tokenize(code)
            print(f"Tokens: {tokens}")
            
            # Parse the tokens into an AST
            ast = parse(tokens)
            # Create a serializable version of the AST for display
            display_ast = {
                'type': ast['type'],
                'name': ast['name'],
                'intent': ast['intent'],
                'inputs': ast['inputs'],
                'guarantees': [rule.to_dict() if hasattr(rule, 'to_dict') else str(rule) for rule in ast['guarantees']],
                'constraints': [rule.to_dict() if hasattr(rule, 'to_dict') else str(rule) for rule in ast['constraints']]
            }
            print(f"Parsed AST: {json.dumps(display_ast, indent=2)}")
            
            # Process the parsed AST based on its type
            if ast['type'] == 'Contract':
                # Create a Contract object from the parsed AST
                contract = Contract(
                    name=ast['name'],
                    intent=ast['intent'],
                    inputs=ast['inputs'],
                    guarantees=ast['guarantees'],
                    constraints=ast['constraints']
                )
                
                # Store the contract
                contracts[contract.name] = contract
                print(Fore.GREEN + f"Contract '{contract.name}' defined and stored.")
                
                # Ask if user wants to run an execution against this contract
                response = input("Would you like to run an execution against this contract? (y/n): ")
                if response.lower() in ['y', 'yes']:
                    # Prompt user for execution context
                    print("\nEnter execution context as JSON (e.g., {\"orderId\": 123, \"userId\": 999, \"payment\": \"charged\", \"inventory\": \"reduced\"}):")
                    context_input = input("context> ")
                    
                    # Parse the context as JSON
                    try:
                        context = json.loads(context_input)
                    except json.JSONDecodeError:
                        # If JSON parsing fails, try to parse as key=value pairs
                        context = {}
                        if context_input.strip():
                            pairs = context_input.split()
                            for pair in pairs:
                                if '=' in pair:
                                    key, value = pair.split('=', 1)
                                    # Try to convert to int if possible, otherwise keep as string
                                    try:
                                        value = int(value)
                                    except ValueError:
                                        # Try to convert to float if possible
                                        try:
                                            value = float(value)
                                        except ValueError:
                                            # Keep as string, removing quotes if present
                                            value = value.strip('"\'')
                                    context[key] = value
                    
                    # Run contract validation
                    validation_result = run_contract(contract, context)
                    
                    # Print validation result with improved formatting
                    display_validation_result(validation_result, contract.name)
            
            elif ast['type'] == 'Execution':
                # Create an Execution object from the parsed AST
                execution = Execution(
                    name=ast['name'],
                    contract_name=ast['contract_name'],
                    body=ast['body']
                )
                
                # Store the execution
                executions[execution.name] = execution
                print(Fore.GREEN + f"Execution '{execution.name}' defined.")
                
                # Run the execution against its referenced contract
                execution_result = run_execution(execution, contracts)
                
                # Print execution result with improved formatting and colors
                if execution_result['success']:
                    print(Fore.GREEN + f"\n✅ Execution '{execution.name}' SATISFIES contract '{execution_result['contract_name']}'!")
                    
                    # Display passed guarantees and constraints
                    if execution_result['passed_guarantees']:
                        print(Fore.GREEN + f"Passed Guarantees ({len(execution_result['passed_guarantees'])}):")
                        for guarantee in execution_result['passed_guarantees']:
                            print(f"  ✓ {guarantee}")
                    
                    if execution_result['passed_constraints']:
                        print(Fore.GREEN + f"Passed Constraints ({len(execution_result['passed_constraints'])}):")
                        for constraint in execution_result['passed_constraints']:
                            print(f"  ✓ {constraint}")
                else:
                    print(Fore.RED + f"\n❌ Execution '{execution.name}' DOES NOT Satisfy contract '{execution_result['contract_name']}'!")
                    
                    # Display failed guarantees
                    if execution_result['failed_guarantees']:
                        print(Fore.RED + f"Failed Guarantees ({len(execution_result['failed_guarantees'])}):")
                        for guarantee in execution_result['failed_guarantees']:
                            print(f"  ✗ {guarantee}")
                    
                    # Display violated constraints
                    if execution_result['violated_constraints']:
                        print(Fore.RED + f"Violated Constraints ({len(execution_result['violated_constraints'])}):")
                        for constraint in execution_result['violated_constraints']:
                            print(f"  ✗ {constraint}")
                    
                    # Display general violations
                    if execution_result['violations']:
                        print(Fore.RED + "\nAll Violations:")
                        for i, violation in enumerate(execution_result['violations'], 1):
                            print(f"  {i}. {violation}")
            
            print("-" * 50)  # Separator for readability
            
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except EOFError:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(Fore.RED + f"Error: {e}\n")


if __name__ == "__main__":
    main()