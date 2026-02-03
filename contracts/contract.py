"""
Contract representation for the Gem programming language.
Stores the four essential elements of every program: intent, inputs, guarantees, and constraints.
"""


class DerivedExpression:
    def __init__(self, name, expression):
        self.name = name
        self.expression = expression

    def __repr__(self):
        return f"DerivedExpression(name='{self.name}', expression={self.expression})"
    
    def __str__(self):
        return f"{self.name} = {self.expression}"
    
    def to_dict(self):
        """Convert the derived expression to a dictionary representation."""
        return {
            "name": self.name,
            "expression": self.expression.to_dict() if hasattr(self.expression, 'to_dict') else str(self.expression)
        }
    
    def evaluate(self, context):
        """
        Evaluate the derived expression against the given context.
        Returns the computed value.
        """
        if hasattr(self.expression, 'evaluate'):
            # If expression is a Rule object, evaluate it and return boolean result
            return self.expression.evaluate(context)
        else:
            # For string literals and other simple values, return as-is
            return self.expression


class Rule:
    def __init__(self, left, operator, right):
        self.left = left
        self.operator = operator
        self.right = right

    def __repr__(self):
        return f"Rule(left='{self.left}', operator='{self.operator}', right={self.right})"
    
    def __str__(self):
        return f"{self.left} {self.operator} {self.right}"
    
    def to_dict(self):
        """Convert the rule to a dictionary representation."""
        return {
            "left": self.left,
            "operator": self.operator,
            "right": self.right
        }

    def evaluate(self, context):
        """
        Evaluate the rule against the given context.
        Returns True if the rule passes, False otherwise.
        
        Supports:
        - String comparison (right is string)
        - List membership (right is list)
        - Identifier resolution (right is identifier like 'context')
        - Graceful failure for missing keys
        """
        # Get the value from context for the left operand
        left_value = context.get(self.left)
        
        # Handle missing left operand
        if left_value is None:
            return False
        
        # Handle different operators
        if self.operator == "==":
            # Resolve right value if it's an identifier
            right_value = self._resolve_right_value(context)
            return left_value == right_value
        elif self.operator == "!=":
            # Resolve right value if it's an identifier
            right_value = self._resolve_right_value(context)
            return left_value != right_value
        elif self.operator == ">":
            # Resolve right value if it's an identifier
            right_value = self._resolve_right_value(context)
            if right_value is None:
                return False
            # Handle type compatibility - convert strings to numbers if possible
            try:
                # Try to convert both values to numbers for comparison
                left_num = float(left_value) if isinstance(left_value, str) and left_value.replace('.', '').isdigit() else left_value
                right_num = float(right_value) if isinstance(right_value, str) and right_value.replace('.', '').isdigit() else right_value
                return left_num > right_num
            except (TypeError, ValueError):
                return False
        elif self.operator == "<":
            # Resolve right value if it's an identifier
            right_value = self._resolve_right_value(context)
            if right_value is None:
                return False
            # Handle type compatibility - convert strings to numbers if possible
            try:
                # Try to convert both values to numbers for comparison
                left_num = float(left_value) if isinstance(left_value, str) and left_value.replace('.', '').isdigit() else left_value
                right_num = float(right_value) if isinstance(right_value, str) and right_value.replace('.', '').isdigit() else right_value
                return left_num < right_num
            except (TypeError, ValueError):
                return False
        elif self.operator == ">=":
            # Resolve right value if it's an identifier
            right_value = self._resolve_right_value(context)
            if right_value is None:
                return False
            # Handle type compatibility - convert strings to numbers if possible
            try:
                # Try to convert both values to numbers for comparison
                left_num = float(left_value) if isinstance(left_value, str) and left_value.replace('.', '').isdigit() else left_value
                right_num = float(right_value) if isinstance(right_value, str) and right_value.replace('.', '').isdigit() else right_value
                return left_num >= right_num
            except (TypeError, ValueError):
                return False
        elif self.operator == "<=":
            # Resolve right value if it's an identifier
            right_value = self._resolve_right_value(context)
            if right_value is None:
                return False
            # Handle type compatibility - convert strings to numbers if possible
            try:
                # Try to convert both values to numbers for comparison
                left_num = float(left_value) if isinstance(left_value, str) and left_value.replace('.', '').isdigit() else left_value
                right_num = float(right_value) if isinstance(right_value, str) and right_value.replace('.', '').isdigit() else right_value
                return left_num <= right_num
            except (TypeError, ValueError):
                return False
        elif self.operator == "in":
            # Check if left_value is in the right collection
            right_value = self._resolve_right_value(context)
            if isinstance(right_value, list):
                return left_value in right_value
            else:
                # If right is not a list, convert it to a single-item list for consistency
                return left_value in [right_value]
        elif self.operator == "not in":
            # Check if left_value is NOT in the right collection
            right_value = self._resolve_right_value(context)
            if isinstance(right_value, list):
                return left_value not in right_value
            else:
                # If right is not a list, convert it to a single-item list for consistency
                return left_value not in [right_value]
        else:
            # Unknown operator
            raise ValueError(f"Unknown operator: {self.operator}")
    
    def _resolve_right_value(self, context):
        """
        Resolve the right value of the rule.
        If right is an identifier, look it up in context.
        Otherwise, return the right value as-is.
        """
        # If right is a string literal, return it as-is
        if isinstance(self.right, str) and not self.right.isidentifier():
            # Check if it's a quoted string or a literal value
            return self.right
        
        # If right is an identifier, try to resolve it from context
        if isinstance(self.right, str) and self.right.isidentifier():
            # Handle boolean literals
            if self.right.lower() == 'true':
                return True
            elif self.right.lower() == 'false':
                return False
            
            # Try to get the value from context
            resolved_value = context.get(self.right)
            if resolved_value is not None:
                return resolved_value
            else:
                # If not found in context, return the identifier itself
                # This handles cases like "password in context" where "context" is a keyword
                return self.right
        
        # For lists and other types, return as-is
        return self.right


class Contract:
    def __init__(self, name="", intent=None, inputs=None, guarantees=None, constraints=None, derived=None):
        self.name = name
        self.intent = intent or ""
        self.inputs = inputs or []
        self.guarantees = guarantees or []
        self.constraints = constraints or []
        self.derived = derived or []

    def __repr__(self):
        return f"Contract(name='{self.name}', intent='{self.intent}', inputs={self.inputs}, guarantees={self.guarantees}, constraints={self.constraints})"

    def to_dict(self):
        """Convert the contract to a dictionary representation."""
        return {
            'name': self.name,
            'intent': self.intent,
            'inputs': self.inputs,
            'derived': [derived.to_dict() if hasattr(derived, 'to_dict') else derived for derived in self.derived],
            'guarantees': [rule.to_dict() if hasattr(rule, 'to_dict') else rule for rule in self.guarantees],
            'constraints': [rule.to_dict() if hasattr(rule, 'to_dict') else rule for rule in self.constraints]
        }


def create_contract(name, intent, inputs, guarantees, constraints):
    """
    Factory function to create a new contract.
    """
    return Contract(name, intent, inputs, guarantees, constraints)


class Execution:
    def __init__(self, name, contract_name, body):
        self.name = name
        self.contract_name = contract_name
        self.body = body

    def __repr__(self):
        return f"Execution(name='{self.name}', contract_name='{self.contract_name}', body={self.body})"

    def to_dict(self):
        """Convert the execution to a dictionary representation."""
        return {
            'name': self.name,
            'contract_name': self.contract_name,
            'body': self.body
        }


def create_execution(name, contract_name, body):
    """
    Factory function to create a new execution.
    """
    return Execution(name, contract_name, body)