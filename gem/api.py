"""
Public API for the Gem contract engine.
This is the only module that external users should import from.

The API provides:
- Contract validation from files or source strings
- Execution validation against contracts
- Structured error reporting

All other modules are considered internal implementation details.
"""

from typing import List, Dict, Any
from dataclasses import dataclass
from enum import Enum


class ValidationErrorType(Enum):
    """Types of validation errors."""
    SYNTAX_ERROR = "syntax_error"
    SEMANTIC_ERROR = "semantic_error"
    VALIDATION_ERROR = "validation_error"


@dataclass
class StructuredError:
    """Structured error information."""
    contract_name: str
    error_type: ValidationErrorType
    location: str
    message: str
    
    def __str__(self) -> str:
        return f"{self.contract_name} - {self.location}: {self.message}"


@dataclass
class ValidationResult:
    """Result of contract validation."""
    success: bool
    contracts_validated: int
    errors: List[StructuredError]
    warnings: List[str]  # Simple string warnings for now
    
    def __str__(self) -> str:
        if self.success:
            return f"Validated {self.contracts_validated} contract(s) successfully"
        else:
            error_summary = "\n".join(str(error) for error in self.errors)
            return f"Validation failed for {len(self.errors)} contract(s):\n{error_summary}"


@dataclass
class ExecutionResult:
    """Result of execution validation."""
    success: bool
    contract_name: str
    guarantees_passed: List[str]
    guarantees_failed: List[str]
    constraints_passed: List[str]
    constraints_violated: List[str]
    violations: List[str]
    details: Dict[str, Any]
    
    def __str__(self) -> str:
        if self.success:
            return f"Execution satisfies contract '{self.contract_name}'"
        else:
            return f"Execution violates contract '{self.contract_name}'"


def validate_contract_file(file_path: str) -> ValidationResult:
    """
    Validate a Gem contract file.
    
    Args:
        file_path: Path to the .gem file
        
    Returns:
        ValidationResult containing validation results
        
    Example:
        result = validate_contract_file("contracts/user_access.gem")
        if result.success:
            print(f"Validated {result.contracts_validated} contracts")
        else:
            for error in result.errors:
                print(f"Error in {error.contract_name}: {error.message}")
    """
    # Import internal modules only here to avoid exposing them
    from lexer.lexer import tokenize
    from parser.parser import parse
    from contracts.contract import Contract
    from contracts.validator import validate_contract
    import os
    
    # Check if file exists
    if not os.path.exists(file_path):
        return ValidationResult(
            success=False,
            contracts_validated=0,
            errors=[StructuredError(
                contract_name="",
                error_type=ValidationErrorType.SYNTAX_ERROR,
                location="File System",
                message=f"File '{file_path}' not found"
            )],
            warnings=[]
        )
    
    try:
        # Read the file
        with open(file_path, 'r') as f:
            content = f.read()
        
        if not content.strip():
            return ValidationResult(
                success=False,
                contracts_validated=0,
                errors=[StructuredError(
                    contract_name="",
                    error_type=ValidationErrorType.SYNTAX_ERROR,
                    location="File Content",
                    message="File is empty"
                )],
                warnings=[]
            )
        
        # Tokenize the content
        tokens = tokenize(content)
        
        # Parse contracts from the file
        contracts = []
        current_pos = 0
        
        while current_pos < len(tokens) and tokens[current_pos].type != 'EOF':
            # Skip whitespace and comments
            while current_pos < len(tokens) and tokens[current_pos].type in ['EOF']:
                current_pos += 1
                if current_pos >= len(tokens):
                    break
            
            if current_pos >= len(tokens) or tokens[current_pos].type == 'EOF':
                break
                
            # Check if we have a contract
            if tokens[current_pos].type == 'CONTRACT_KEYWORD':
                # Parse the contract
                contract_tokens = []
                brace_count = 0
                in_contract = False
                
                # Collect tokens until we have a complete contract
                while current_pos < len(tokens):
                    token = tokens[current_pos]
                    contract_tokens.append(token)
                    
                    if token.type == 'LBRACE':
                        brace_count += 1
                        in_contract = True
                    elif token.type == 'RBRACE':
                        brace_count -= 1
                        if in_contract and brace_count == 0:
                            # Complete contract found
                            break
                    
                    current_pos += 1
                
                # Parse the contract
                if contract_tokens:
                    try:
                        parser = parse(contract_tokens)
                        if parser and isinstance(parser, dict) and parser.get('type') == 'Contract':
                            contract = Contract(
                                name=parser['name'],
                                intent=parser['intent'],
                                inputs=parser['inputs'],
                                derived=parser.get('derived', []),
                                guarantees=parser['guarantees'],
                                constraints=parser['constraints']
                            )
                            contracts.append(contract)
                    except Exception as e:
                        return ValidationResult(
                            success=False,
                            contracts_validated=0,
                            errors=[StructuredError(
                                contract_name="",
                                error_type=ValidationErrorType.SYNTAX_ERROR,
                                location="Parser",
                                message=f"Error parsing contract: {str(e)}"
                            )],
                            warnings=[]
                        )
                else:
                    current_pos += 1
            else:
                # Skip non-contract tokens
                current_pos += 1
        
        if not contracts:
            return ValidationResult(
                success=False,
                contracts_validated=0,
                errors=[StructuredError(
                    contract_name="",
                    error_type=ValidationErrorType.SEMANTIC_ERROR,
                    location="File Content",
                    message="No contracts found in file"
                )],
                warnings=[]
            )
        
        # Validate each contract
        all_valid = True
        validation_errors = []
        validation_warnings = []
        
        for contract in contracts:
            result = validate_contract(contract)
            
            if not result['success']:
                all_valid = False
                # Convert validation errors to structured errors
                for error_msg in result['errors']:
                    # Parse error message to extract contract name and location
                    # This is a simplified approach - in a real implementation,
                    # the validator would return structured errors directly
                    if "Contract '" in error_msg and "' - " in error_msg:
                        parts = error_msg.split("' - ", 1)
                        if len(parts) == 2:
                            contract_name = parts[0].split("'")[1]
                            location_and_msg = parts[1]
                            if ": " in location_and_msg:
                                location, message = location_and_msg.split(": ", 1)
                                validation_errors.append(StructuredError(
                                    contract_name=contract_name,
                                    error_type=ValidationErrorType.VALIDATION_ERROR,
                                    location=location,
                                    message=message
                                ))
                            else:
                                validation_errors.append(StructuredError(
                                    contract_name=contract.name,
                                    error_type=ValidationErrorType.VALIDATION_ERROR,
                                    location="Validation",
                                    message=location_and_msg
                                ))
                        else:
                            validation_errors.append(StructuredError(
                                contract_name=contract.name,
                                error_type=ValidationErrorType.VALIDATION_ERROR,
                                location="Validation",
                                message=error_msg
                            ))
                    else:
                        validation_errors.append(StructuredError(
                            contract_name=contract.name,
                            error_type=ValidationErrorType.VALIDATION_ERROR,
                            location="Validation",
                            message=error_msg
                        ))
            
            # Collect warnings
            validation_warnings.extend(result.get('warnings', []))
        
        return ValidationResult(
            success=all_valid,
            contracts_validated=len(contracts),
            errors=validation_errors,
            warnings=validation_warnings
        )
        
    except Exception as e:
        return ValidationResult(
            success=False,
            contracts_validated=0,
            errors=[StructuredError(
                contract_name="",
                error_type=ValidationErrorType.SYNTAX_ERROR,
                location="System",
                message=f"Unexpected error: {str(e)}"
            )],
            warnings=[]
        )


def validate_contract_source(source: str) -> ValidationResult:
    """
    Validate Gem contract source code directly.
    
    Args:
        source: Gem contract source code as string
        
    Returns:
        ValidationResult containing validation results
        
    Example:
        source = '''
        contract UserAccess {
          intent: "Control user access"
          inputs: userId, role
          guarantees:
            role in ["admin", "user"]
        }
        '''
        result = validate_contract_source(source)
        print(result)
    """
    # Import internal modules
    from lexer.lexer import tokenize
    from parser.parser import parse
    from contracts.contract import Contract
    from contracts.validator import validate_contract
    
    if not source.strip():
        return ValidationResult(
            success=False,
            contracts_validated=0,
            errors=[StructuredError(
                contract_name="",
                error_type=ValidationErrorType.SYNTAX_ERROR,
                location="Source",
                message="Source is empty"
            )],
            warnings=[]
        )
    
    try:
        # Tokenize the content
        tokens = tokenize(source)
        
        # Parse contracts from the source
        contracts = []
        current_pos = 0
        
        while current_pos < len(tokens) and tokens[current_pos].type != 'EOF':
            # Skip whitespace and comments
            while current_pos < len(tokens) and tokens[current_pos].type in ['EOF']:
                current_pos += 1
                if current_pos >= len(tokens):
                    break
            
            if current_pos >= len(tokens) or tokens[current_pos].type == 'EOF':
                break
                
            # Check if we have a contract
            if tokens[current_pos].type == 'CONTRACT_KEYWORD':
                # Parse the contract
                contract_tokens = []
                brace_count = 0
                in_contract = False
                
                # Collect tokens until we have a complete contract
                while current_pos < len(tokens):
                    token = tokens[current_pos]
                    contract_tokens.append(token)
                    
                    if token.type == 'LBRACE':
                        brace_count += 1
                        in_contract = True
                    elif token.type == 'RBRACE':
                        brace_count -= 1
                        if in_contract and brace_count == 0:
                            # Complete contract found
                            break
                    
                    current_pos += 1
                
                # Parse the contract
                if contract_tokens:
                    try:
                        parser = parse(contract_tokens)
                        if parser and isinstance(parser, dict) and parser.get('type') == 'Contract':
                            contract = Contract(
                                name=parser['name'],
                                intent=parser['intent'],
                                inputs=parser['inputs'],
                                derived=parser.get('derived', []),
                                guarantees=parser['guarantees'],
                                constraints=parser['constraints']
                            )
                            contracts.append(contract)
                    except Exception as e:
                        return ValidationResult(
                            success=False,
                            contracts_validated=0,
                            errors=[StructuredError(
                                contract_name="",
                                error_type=ValidationErrorType.SYNTAX_ERROR,
                                location="Parser",
                                message=f"Error parsing contract: {str(e)}"
                            )],
                            warnings=[]
                        )
                else:
                    current_pos += 1
            else:
                # Skip non-contract tokens
                current_pos += 1
        
        if not contracts:
            return ValidationResult(
                success=False,
                contracts_validated=0,
                errors=[StructuredError(
                    contract_name="",
                    error_type=ValidationErrorType.SEMANTIC_ERROR,
                    location="Source",
                    message="No contracts found in source"
                )],
                warnings=[]
            )
        
        # Validate each contract
        all_valid = True
        validation_errors = []
        validation_warnings = []
        
        for contract in contracts:
            result = validate_contract(contract)
            
            if not result['success']:
                all_valid = False
                # Convert validation errors to structured errors
                for error_msg in result['errors']:
                    # Parse error message to extract contract name and location
                    if "Contract '" in error_msg and "' - " in error_msg:
                        parts = error_msg.split("' - ", 1)
                        if len(parts) == 2:
                            contract_name = parts[0].split("'")[1]
                            location_and_msg = parts[1]
                            if ": " in location_and_msg:
                                location, message = location_and_msg.split(": ", 1)
                                validation_errors.append(StructuredError(
                                    contract_name=contract_name,
                                    error_type=ValidationErrorType.VALIDATION_ERROR,
                                    location=location,
                                    message=message
                                ))
                            else:
                                validation_errors.append(StructuredError(
                                    contract_name=contract.name,
                                    error_type=ValidationErrorType.VALIDATION_ERROR,
                                    location="Validation",
                                    message=location_and_msg
                                ))
                        else:
                            validation_errors.append(StructuredError(
                                contract_name=contract.name,
                                error_type=ValidationErrorType.VALIDATION_ERROR,
                                location="Validation",
                                message=error_msg
                            ))
                    else:
                        validation_errors.append(StructuredError(
                            contract_name=contract.name,
                            error_type=ValidationErrorType.VALIDATION_ERROR,
                            location="Validation",
                            message=error_msg
                        ))
            
            # Collect warnings
            validation_warnings.extend(result.get('warnings', []))
        
        return ValidationResult(
            success=all_valid,
            contracts_validated=len(contracts),
            errors=validation_errors,
            warnings=validation_warnings
        )
        
    except Exception as e:
        return ValidationResult(
            success=False,
            contracts_validated=0,
            errors=[StructuredError(
                contract_name="",
                error_type=ValidationErrorType.SYNTAX_ERROR,
                location="System",
                message=f"Unexpected error: {str(e)}"
            )],
            warnings=[]
        )


def run_execution(contract_source: str, execution_source: str) -> ExecutionResult:
    """
    Run an execution against a contract and validate the results.
    
    Args:
        contract_source: Gem contract source code
        execution_source: Gem execution source code
        
    Returns:
        ExecutionResult containing validation results
        
    Example:
        contract = '''
        contract UserAccess {
          intent: "Control user access"
          inputs: userId, role
          guarantees:
            role in ["admin", "user"]
        }
        '''
        execution = '''
        execution TestUser satisfies UserAccess {
          return {
            userId: 123,
            role: "admin"
          }
        }
        '''
        result = run_execution(contract, execution)
        if result.success:
            print(f"Execution satisfies contract '{result.contract_name}'")
        else:
            print("Execution violations:")
            for violation in result.violations:
                print(f"  - {violation}")
    """
    # Import internal modules
    from lexer.lexer import tokenize
    from parser.parser import parse
    from contracts.contract import Contract, Execution
    from runtime.interpreter import run_execution as runtime_run_execution
    
    try:
        # Parse contract
        contract_tokens = tokenize(contract_source)
        contract_ast = parse(contract_tokens)
        if not contract_ast or contract_ast.get('type') != 'Contract':
            return ExecutionResult(
                success=False,
                contract_name="",
                guarantees_passed=[],
                guarantees_failed=[],
                constraints_passed=[],
                constraints_violated=[],
                violations=["Invalid contract source"],
                details={}
            )
        
        contract = Contract(
            name=contract_ast['name'],
            intent=contract_ast['intent'],
            inputs=contract_ast['inputs'],
            derived=contract_ast.get('derived', []),
            guarantees=contract_ast['guarantees'],
            constraints=contract_ast['constraints']
        )
        
        # Parse execution
        execution_tokens = tokenize(execution_source)
        execution_ast = parse(execution_tokens)
        if not execution_ast or execution_ast.get('type') != 'Execution':
            return ExecutionResult(
                success=False,
                contract_name=contract.name,
                guarantees_passed=[],
                guarantees_failed=[],
                constraints_passed=[],
                constraints_violated=[],
                violations=["Invalid execution source"],
                details={}
            )
        
        execution = Execution(
            name=execution_ast['name'],
            contract_name=execution_ast['contract_name'],
            body=execution_ast['body']
        )
        
        # Validate that execution references the correct contract
        if execution.contract_name != contract.name:
            return ExecutionResult(
                success=False,
                contract_name=contract.name,
                guarantees_passed=[],
                guarantees_failed=[],
                constraints_passed=[],
                constraints_violated=[],
                violations=[f"Execution references contract '{execution.contract_name}' but contract is named '{contract.name}'"],
                details={}
            )
        
        # Run execution validation
        contracts_storage = {contract.name: contract}
        result = runtime_run_execution(execution, contracts_storage)
        
        return ExecutionResult(
            success=result['success'],
            contract_name=result.get('contract_name', contract.name),
            guarantees_passed=result.get('passed_guarantees', []),
            guarantees_failed=result.get('failed_guarantees', []),
            constraints_passed=result.get('passed_constraints', []),
            constraints_violated=result.get('violated_constraints', []),
            violations=result.get('violations', []),
            details={
                'execution_name': result.get('execution_name', execution.name),
                'context_used': result.get('context_used', execution.body)
            }
        )
        
    except Exception as e:
        return ExecutionResult(
            success=False,
            contract_name="",
            guarantees_passed=[],
            guarantees_failed=[],
            constraints_passed=[],
            constraints_violated=[],
            violations=[f"Error running execution: {str(e)}"],
            details={}
        )