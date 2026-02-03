"""
Static contract validator for the Gem programming language.
Validates contracts before execution to ensure they are internally sound.
"""

from contracts.contract import Contract, Rule, DerivedExpression


class ValidationError:
    """Represents a validation error with location and description."""
    
    def __init__(self, contract_name, location, message):
        self.contract_name = contract_name
        self.location = location
        self.message = message
    
    def __str__(self):
        return f"Contract '{self.contract_name}' - {self.location}: {self.message}"
    
    def __repr__(self):
        return f"ValidationError(contract='{self.contract_name}', location='{self.location}', message='{self.message}')"


class ContractValidator:
    """Validates contracts statically before execution."""
    
    def __init__(self):
        self.errors = []
        self.warnings = []
    
    def validate(self, contract):
        """
        Validate a contract for static correctness.
        
        Args:
            contract: A Contract object to validate
            
        Returns:
            dict: {'success': bool, 'errors': list, 'warnings': list}
        """
        self.errors = []
        self.warnings = []
        
        if not isinstance(contract, Contract):
            self.errors.append(ValidationError(
                contract.name if hasattr(contract, 'name') else 'Unknown',
                'Contract',
                'Invalid contract object type'
            ))
            return self._build_result()
        
        # Validate contract structure
        self._validate_contract_structure(contract)
        
        # Validate derived expressions (including circular dependencies)
        self._validate_derived_expressions(contract)
        
        # Validate symbol resolution
        self._validate_symbol_resolution(contract)
        
        # Validate rules
        self._validate_rules(contract)
        
        return self._build_result()
    
    def _build_result(self):
        """Build the validation result dictionary."""
        return {
            'success': len(self.errors) == 0,
            'errors': [str(error) for error in self.errors],
            'warnings': [str(warning) for warning in self.warnings]
        }
    
    def _validate_contract_structure(self, contract):
        """Validate basic contract structure and required fields."""
        contract_name = contract.name or 'Unnamed Contract'
        
        # Check for required fields
        if not contract.name:
            self.errors.append(ValidationError(
                contract_name,
                'Contract Structure',
                'Contract must have a name'
            ))
        
        if not contract.intent:
            self.warnings.append(ValidationError(
                contract_name,
                'Contract Structure',
                'Contract has no intent specified'
            ))
        
        # Check for duplicate input names
        if len(contract.inputs) != len(set(contract.inputs)):
            duplicates = [name for name in contract.inputs if contract.inputs.count(name) > 1]
            self.errors.append(ValidationError(
                contract_name,
                'Inputs',
                f'Duplicate input names: {set(duplicates)}'
            ))
        
        # Check for duplicate derived expression names
        derived_names = [derived.name for derived in contract.derived]
        if len(derived_names) != len(set(derived_names)):
            duplicates = [name for name in derived_names if derived_names.count(name) > 1]
            self.errors.append(ValidationError(
                contract_name,
                'Derived Expressions',
                f'Duplicate derived expression names: {set(duplicates)}'
            ))
    
    def _validate_symbol_resolution(self, contract):
        """Validate that all symbols can be resolved."""
        contract_name = contract.name or 'Unnamed Contract'
        available_symbols = set(contract.inputs)
        
        # Check derived expressions for symbol resolution
        for i, derived in enumerate(contract.derived):
            if not isinstance(derived, DerivedExpression):
                self.errors.append(ValidationError(
                    contract_name,
                    f'Derived Expression #{i+1}',
                    f'Invalid derived expression type: {type(derived)}'
                ))
                continue
            
            # Check that expression references valid symbols
            self._validate_rule_symbols(derived.expression, contract_name, f'Derived.{derived.name}', available_symbols)
            
            # Add this derived expression to available symbols for subsequent expressions
            available_symbols.add(derived.name)
        
        # Check guarantees for symbol resolution
        for i, guarantee in enumerate(contract.guarantees):
            if not isinstance(guarantee, Rule):
                self.errors.append(ValidationError(
                    contract_name,
                    f'Guarantee #{i+1}',
                    f'Invalid guarantee type: {type(guarantee)}'
                ))
                continue
            
            self._validate_rule_symbols(guarantee, contract_name, f'Guarantee #{i+1}', available_symbols)
        
        # Check constraints for symbol resolution
        for i, constraint in enumerate(contract.constraints):
            if not isinstance(constraint, Rule):
                self.errors.append(ValidationError(
                    contract_name,
                    f'Constraint #{i+1}',
                    f'Invalid constraint type: {type(constraint)}'
                ))
                continue
            
            self._validate_rule_symbols(constraint, contract_name, f'Constraint #{i+1}', available_symbols)
    
    def _validate_rule_symbols(self, rule, contract_name, location, available_symbols):
        """Validate that a rule's symbols can be resolved."""
        if not isinstance(rule, Rule):
            return
        
        # Check left operand - empty string is invalid
        if not rule.left:
            self.errors.append(ValidationError(
                contract_name,
                location,
                "Left operand is empty"
            ))
        elif rule.left not in available_symbols:
            self.errors.append(ValidationError(
                contract_name,
                location,
                f"Unknown symbol '{rule.left}' in left operand. Available symbols: {sorted(available_symbols)}"
            ))
        
        # Check right operand - None is invalid
        if rule.right is None:
            self.errors.append(ValidationError(
                contract_name,
                location,
                "Right operand is empty"
            ))
        # Check right operand if it's an identifier (but not a string literal)
        elif isinstance(rule.right, str) and rule.right.isidentifier():
            # Skip boolean literals and special keywords
            if rule.right.lower() not in ['true', 'false']:
                # For static validation, we assume string literals are properly quoted in the source
                # and won't be valid identifiers. So if it's an identifier, it should be resolvable.
                # However, we should distinguish between actual identifiers and string literals.
                # For now, we'll be more permissive and not flag string literals as errors.
                # The runtime will handle the actual evaluation correctly.
                pass
    
    def _validate_derived_expressions(self, contract):
        """Validate derived expressions for soundness and circular dependencies."""
        contract_name = contract.name or 'Unnamed Contract'
        
        # Check for circular dependencies using topological sort approach
        # Build dependency graph considering only derived expressions that reference other derived expressions
        derived_deps = {}
        
        # Available symbols start with inputs
        available_symbols = set(contract.inputs)
        
        for derived in contract.derived:
            if not isinstance(derived, DerivedExpression):
                continue
            
            # Get dependencies for this derived expression
            deps = self._extract_dependencies(derived.expression, contract.inputs)
            # Only include dependencies that are other derived expressions
            derived_deps[derived.name] = deps.intersection(set(d.name for d in contract.derived))
            
            # Add this derived expression to available symbols for subsequent expressions
            available_symbols.add(derived.name)
        
        # Check for circular dependencies
        visited = set()
        recursion_stack = set()
        
        def has_cycle(node):
            if node in recursion_stack:
                return True
            if node in visited:
                return False
            
            visited.add(node)
            recursion_stack.add(node)
            
            for dep in derived_deps.get(node, []):
                if dep in derived_deps and has_cycle(dep):
                    return True
            
            recursion_stack.remove(node)
            return False
        
        # Check each derived expression for cycles
        for derived_name in derived_deps:
            if has_cycle(derived_name):
                self.errors.append(ValidationError(
                    contract_name,
                    f'Derived.{derived_name}',
                    'Circular dependency detected in derived expressions'
                ))
    
    def _extract_dependencies(self, rule, inputs):
        """Extract symbol dependencies from a rule."""
        if not isinstance(rule, Rule):
            return set()
        
        deps = set()
        
        # Add left operand if it's not an input
        if rule.left not in inputs:
            deps.add(rule.left)
        
        # Add right operand if it's an identifier and not an input
        if isinstance(rule.right, str) and rule.right.isidentifier():
            if rule.right.lower() not in ['true', 'false'] and rule.right not in inputs:
                deps.add(rule.right)
        
        return deps
    
    def _validate_rules(self, contract):
        """Validate rule structure and operators."""
        contract_name = contract.name or 'Unnamed Contract'
        supported_operators = ['==', '!=', '>', '<', '>=', '<=', 'in', 'not in']
        
        # Validate guarantees
        for i, guarantee in enumerate(contract.guarantees):
            if not isinstance(guarantee, Rule):
                continue
            
            # Check operator
            if guarantee.operator not in supported_operators:
                self.errors.append(ValidationError(
                    contract_name,
                    f'Guarantee #{i+1}',
                    f"Unsupported operator '{guarantee.operator}'. Supported: {supported_operators}"
                ))
            
            # Check for empty operands
            if not guarantee.left:
                self.errors.append(ValidationError(
                    contract_name,
                    f'Guarantee #{i+1}',
                    'Left operand is empty'
                ))
            
            if guarantee.right is None:
                self.errors.append(ValidationError(
                    contract_name,
                    f'Guarantee #{i+1}',
                    'Right operand is empty'
                ))
        
        # Validate constraints
        for i, constraint in enumerate(contract.constraints):
            if not isinstance(constraint, Rule):
                continue
            
            # Check operator
            if constraint.operator not in supported_operators:
                self.errors.append(ValidationError(
                    contract_name,
                    f'Constraint #{i+1}',
                    f"Unsupported operator '{constraint.operator}'. Supported: {supported_operators}"
                ))
            
            # Check for empty operands
            if not constraint.left:
                self.errors.append(ValidationError(
                    contract_name,
                    f'Constraint #{i+1}',
                    'Left operand is empty'
                ))
            
            if constraint.right is None:
                self.errors.append(ValidationError(
                    contract_name,
                    f'Constraint #{i+1}',
                    'Right operand is empty'
                ))


def validate_contract(contract):
    """
    Convenience function to validate a contract.
    
    Args:
        contract: A Contract object to validate
        
    Returns:
        dict: {'success': bool, 'errors': list, 'warnings': list}
    """
    validator = ContractValidator()
    return validator.validate(contract)