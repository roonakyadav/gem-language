"""
Runtime interpreter for the Gem programming language.
Executes contract-based programs.
"""

from contracts.contract import Contract, Execution


class Interpreter:
    def __init__(self):
        pass

    def execute(self, ast):
        """
        Execute the given AST (Abstract Syntax Tree).
        For now, this is a placeholder that just prints the AST.
        """
        print("Executing contract:")
        print(f"Name: {ast.get('name', 'N/A')}")
        print(f"Intent: {ast.get('intent', 'N/A')}")
        print(f"Inputs: {ast.get('inputs', [])}")
        print(f"Guarantees: {ast.get('guarantees', [])}")
        print(f"Constraints: {ast.get('constraints', [])}")
        
        # In a real interpreter, this would evaluate the contract logic
        return "Execution completed"


def run_contract(contract, context):
    """
    Execute and validate a contract against a given context.
    
    Args:
        contract: A Contract object with name, inputs, guarantees (Rules), and constraints (Rules)
        context: A dictionary representing the execution context (e.g., {'orderId': 123, 'userId': 999})
    
    Returns:
        A result dictionary with success/failure status and violation details
    """
    violations = []
    passed_guarantees = []
    failed_guarantees = []
    passed_constraints = []
    violated_constraints = []
    
    # Validate inputs: all inputs listed in the contract must exist in context
    for input_name in contract.inputs:
        if input_name not in context:
            violations.append(f"Missing required input '{input_name}' in execution context")
    
    # Evaluate derived expressions first
    derived_context = context.copy()  # Start with original context
    
    # Check for circular dependencies and duplicate names
    derived_names = [derived.name for derived in contract.derived]
    
    # Check for duplicate names
    if len(derived_names) != len(set(derived_names)):
        duplicates = [name for name in derived_names if derived_names.count(name) > 1]
        violations.append(f"Duplicate derived expression names: {set(duplicates)}")
        # Return early if there are duplicates
        return {
            'success': False,
            'violations': violations,
            'passed_guarantees': [],
            'failed_guarantees': [],
            'passed_constraints': [],
            'violated_constraints': []
        }
    
    # Evaluate derived expressions in order (no recursion allowed)
    for derived in contract.derived:
        try:
            # Evaluate the derived expression using current context (including previously evaluated derived values)
            derived_value = derived.evaluate(derived_context)
            # Add the result to the context for subsequent expressions and guarantees/constraints
            derived_context[derived.name] = derived_value
        except KeyError as e:
            error_msg = f"Error evaluating derived expression '{derived.name}': Key {e} not found in context"
            violations.append(error_msg)
            # Continue with other derived expressions but mark failure
        except Exception as e:
            error_msg = f"Error evaluating derived expression '{derived.name}': {str(e)}"
            violations.append(error_msg)
            # Continue with other derived expressions but mark failure
    
    # Validate guarantees: each guarantee Rule should evaluate to True in the context
    for i, guarantee in enumerate(contract.guarantees):
        if hasattr(guarantee, 'evaluate'):  # Check if it's a Rule object
            try:
                result = guarantee.evaluate(derived_context)
                if result:
                    passed_guarantees.append(f"Guarantee '{guarantee}' PASSED")
                else:
                    failed_guarantees.append(f"Guarantee '{guarantee}' FAILED")
                    violations.append(f"Guarantee '{guarantee}' not satisfied in execution context")
            except KeyError as e:
                error_msg = f"Error evaluating guarantee '{guarantee}': Key {e} not found in context"
                failed_guarantees.append(error_msg)
                violations.append(error_msg)
            except Exception as e:
                error_msg = f"Error evaluating guarantee '{guarantee}': {str(e)}"
                failed_guarantees.append(error_msg)
                violations.append(error_msg)
        else:
            # Backward compatibility: if it's still a string, use old logic
            guarantee_found = False
            for key, value in context.items():
                if guarantee == key or str(guarantee) == str(value):
                    guarantee_found = True
                    passed_guarantees.append(f"Guarantee '{guarantee}' PASSED")
                    break
            if not guarantee_found:
                failed_guarantees.append(f"Guarantee '{guarantee}' FAILED")
                violations.append(f"Guarantee '{guarantee}' not satisfied in execution context")
    
    # Validate constraints: each constraint Rule should evaluate to False in the context (not be satisfied)
    for i, constraint in enumerate(contract.constraints):
        if hasattr(constraint, 'evaluate'):  # Check if it's a Rule object
            try:
                result = constraint.evaluate(derived_context)
                if result:  # If constraint evaluates to True, it's violated
                    violated_constraints.append(f"Constraint '{constraint}' VIOLATED (should not be satisfied)")
                    violations.append(f"Constraint '{constraint}' violated in execution context")
                else:
                    passed_constraints.append(f"Constraint '{constraint}' PASSED (correctly not satisfied)")
            except KeyError as e:
                error_msg = f"Error evaluating constraint '{constraint}': Key {e} not found in context"
                violated_constraints.append(error_msg)
                violations.append(error_msg)
            except Exception as e:
                error_msg = f"Error evaluating constraint '{constraint}': {str(e)}"
                violated_constraints.append(error_msg)
                violations.append(error_msg)
        else:
            # Backward compatibility: if it's still a string, use old logic
            constraint_found = False
            for key, value in context.items():
                if constraint == key or str(constraint) == str(value):
                    constraint_found = True
                    violated_constraints.append(f"Constraint '{constraint}' VIOLATED (found in context)")
                    violations.append(f"Constraint '{constraint}' violated in execution context")
                    break  # Stop checking once violation is found
            if not constraint_found:
                passed_constraints.append(f"Constraint '{constraint}' PASSED (not found in context)")
    
    # Return result with detailed information
    result = {
        'success': len(violations) == 0,
        'violations': violations,
        'passed_guarantees': passed_guarantees,
        'failed_guarantees': failed_guarantees,
        'passed_constraints': passed_constraints,
        'violated_constraints': violated_constraints
    }
    
    return result


def run_execution(exec, contracts_storage=None):
    """
    Execute an execution block against its referenced contract to see if it satisfies the contract.
    
    Args:
        exec: An Execution object with name, contract_name, and body
        contracts_storage: Optional dictionary of stored contracts (name -> Contract object)
                         If None, will only validate basic structure
    
    Returns:
        A result dictionary indicating whether the execution satisfies the contract and details of any violations
    """
    # Check if we have access to contract storage
    if contracts_storage is None:
        contracts_storage = {}
    
    # Check if the referenced contract exists
    if exec.contract_name not in contracts_storage:
        return {
            'success': False,
            'violations': [f"Referenced contract '{exec.contract_name}' not found in storage"],
            'passed_guarantees': [],
            'failed_guarantees': [],
            'passed_constraints': [],
            'violated_constraints': [f"Missing contract: '{exec.contract_name}' does not exist"],
            'execution_name': exec.name,
            'contract_name': exec.contract_name,
            'context_used': exec.body
        }
    
    # Get the referenced contract
    contract = contracts_storage[exec.contract_name]
    
    # Run the execution's return data through the contract validation
    context = exec.body
    validation_result = run_contract(contract, context)
    
    # Prepare the result
    result = {
        'success': validation_result['success'],
        'execution_name': exec.name,
        'contract_name': contract.name,
        'context_used': context,
        'violations': validation_result['violations'],
        'passed_guarantees': validation_result['passed_guarantees'],
        'failed_guarantees': validation_result['failed_guarantees'],
        'passed_constraints': validation_result['passed_constraints'],
        'violated_constraints': validation_result['violated_constraints']
    }
    
    return result


def run(ast):
    """
    Convenience function to run an AST.
    """
    interpreter = Interpreter()
    return interpreter.execute(ast)