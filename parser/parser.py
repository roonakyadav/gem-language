"""
Parser implementation for the Gem programming language.
Converts tokens into an Abstract Syntax Tree (AST).
"""

from lexer.lexer import Token
from contracts.contract import Rule, Execution


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0
        self.current_token = self.tokens[self.pos] if self.tokens else None

    def advance(self):
        """Move to the next token in the token list."""
        self.pos += 1
        if self.pos >= len(self.tokens):
            self.current_token = None
        else:
            self.current_token = self.tokens[self.pos]

    def eat(self, token_type):
        """Consume a token of the expected type."""
        if self.current_token.type == token_type:
            self.advance()
        else:
            raise Exception(f"Expected token {token_type}, got {self.current_token.type}")

    def parse(self):
        """
        Parse the tokens into an AST. Can handle either a contract or an execution block.
        """
        # Look at the first token to determine if it's a contract or execution
        if self.current_token.type == 'CONTRACT_KEYWORD':
            return self.parse_contract()
        elif self.current_token.type == 'EXECUTION_KEYWORD':
            return self.parse_execution()
        else:
            raise Exception(f"Expected 'contract' or 'execution' keyword, got {self.current_token.type}")

    def parse_contract(self):
        """
        Parse the tokens into an AST representing a contract.
        Expected format: contract ContractName { intent: <free text> inputs: a, b, c guarantees: g1, g2 constraints: c1, c2 }
        """
        # Expect 'contract' keyword
        self.eat('CONTRACT_KEYWORD')
        
        # Expect contract name (identifier)
        contract_name = self.current_token.value
        self.eat('IDENTIFIER')
        
        # Expect left brace
        self.eat('LBRACE')
        
        # Initialize contract fields
        intent = ""
        inputs = []
        derived = []
        guarantees = []
        constraints = []
        
        # Parse the contract body
        while self.current_token.type != 'RBRACE' and self.current_token.type != 'EOF':
            if self.current_token.type == 'INTENT_KEYWORD':
                self.eat('INTENT_KEYWORD')
                self.eat('COLON')
                # Collect all tokens until the next keyword (inputs, guarantees, or constraints)
                intent_tokens = []
                while (self.current_token and 
                       self.current_token.type != 'INPUTS_KEYWORD' and 
                       self.current_token.type != 'DERIVED_KEYWORD' and
                       self.current_token.type != 'GUARANTEES_KEYWORD' and 
                       self.current_token.type != 'CONSTRAINTS_KEYWORD' and
                       self.current_token.type != 'RBRACE' and
                       self.current_token.type != 'EOF'):
                    if self.current_token.type == 'STRING':
                        intent_tokens.append(self.current_token.value)
                        self.eat('STRING')
                    elif self.current_token.type in ['IDENTIFIER', 'FREE_TEXT']:
                        intent_tokens.append(self.current_token.value)
                        self.advance()
                    else:
                        # For other tokens like operators, spaces, etc.
                        intent_tokens.append(self.current_token.value)
                        self.advance()
                # Join all collected tokens into a single string
                intent = ' '.join(intent_tokens).strip()
            elif self.current_token.type == 'INPUTS_KEYWORD':
                self.eat('INPUTS_KEYWORD')
                self.eat('COLON')
                inputs = self.parse_list()
            elif self.current_token.type == 'DERIVED_KEYWORD':
                self.eat('DERIVED_KEYWORD')
                self.eat('COLON')
                derived = self.parse_derived_expressions()
            elif self.current_token.type == 'GUARANTEES_KEYWORD':
                self.eat('GUARANTEES_KEYWORD')
                self.eat('COLON')
                guarantees = self.parse_expressions()
            elif self.current_token.type == 'CONSTRAINTS_KEYWORD':
                self.eat('CONSTRAINTS_KEYWORD')
                self.eat('COLON')
                constraints = self.parse_expressions()
            else:
                # Skip unexpected tokens
                self.advance()
        
        # Expect right brace
        self.eat('RBRACE')
        
        # Return the contract as a dictionary
        ast = {
            'type': 'Contract',
            'name': contract_name,
            'intent': intent,
            'inputs': inputs,
            'derived': derived,
            'guarantees': guarantees,
            'constraints': constraints
        }
        
        return ast

    def parse_execution(self):
        """
        Parse the tokens into an AST representing an execution block.
        Expected format: execution ExecutionName satisfies ContractName { return { key: value, ... } }
        """
        # Expect 'execution' keyword
        self.eat('EXECUTION_KEYWORD')
        
        # Expect execution name (identifier)
        execution_name = self.current_token.value
        self.eat('IDENTIFIER')
        
        # Expect 'satisfies' keyword
        self.eat('SATISFIES_KEYWORD')
        
        # Expect contract name (identifier)
        contract_name = self.current_token.value
        self.eat('IDENTIFIER')
        
        # Expect left brace for execution body
        self.eat('LBRACE')
        
        # Expect 'return' keyword
        self.eat('RETURN_KEYWORD')
        
        # Expect left brace for return object
        self.eat('LBRACE')
        
        # Parse the return object (key-value pairs)
        body = self.parse_object()
        
        # Expect right brace for return object
        self.eat('RBRACE')
        
        # Expect right brace for execution body
        self.eat('RBRACE')
        
        # Return the execution as a dictionary
        ast = {
            'type': 'Execution',
            'name': execution_name,
            'contract_name': contract_name,
            'body': body
        }
        
        return ast

    def parse_object(self):
        """
        Parse an object with key-value pairs like { key1: value1, key2: value2 }
        """
        obj = {}
        
        # Parse first key-value pair if exists
        if self.current_token.type == 'IDENTIFIER':
            key = self.current_token.value
            self.eat('IDENTIFIER')
            self.eat('COLON')
            
            # Parse value (can be string, identifier, number, or list)
            if self.current_token.type == 'STRING':
                value = self.current_token.value
                self.eat('STRING')
            elif self.current_token.type == 'IDENTIFIER':
                value = self.current_token.value
                self.eat('IDENTIFIER')
            elif self.current_token.type == 'LSQUARE':
                # Parse list value
                value = self.parse_list_with_braces()
            else:
                # For now, assume it's a number if it's neither string nor identifier
                value = self.current_token.value
                self.advance()  # Just advance for now, assuming it's a valid value
            
            obj[key] = value
        
        # Parse remaining key-value pairs separated by commas
        while self.current_token and self.current_token.type == 'COMMA':
            self.eat('COMMA')
            
            if self.current_token.type == 'IDENTIFIER':
                key = self.current_token.value
                self.eat('IDENTIFIER')
                self.eat('COLON')
                
                # Parse value (can be string, identifier, number, or list)
                if self.current_token.type == 'STRING':
                    value = self.current_token.value
                    self.eat('STRING')
                elif self.current_token.type == 'IDENTIFIER':
                    value = self.current_token.value
                    self.eat('IDENTIFIER')
                elif self.current_token.type == 'LSQUARE':
                    # Parse list value
                    value = self.parse_list_with_braces()
                else:
                    # For now, assume it's a number if it's neither string nor identifier
                    value = self.current_token.value
                    self.advance()  # Just advance for now, assuming it's a valid value
                
                obj[key] = value
        
        return obj

    def parse_list(self):
        """Parse a comma-separated list of items."""
        items = []
        
        # Add the first item
        if self.current_token.type in ['IDENTIFIER', 'FREE_TEXT']:
            items.append(self.current_token.value)
            self.advance()
        
        # Continue parsing comma-separated items
        while self.current_token and self.current_token.type == 'COMMA':
            self.eat('COMMA')
            if self.current_token.type in ['IDENTIFIER', 'FREE_TEXT']:
                items.append(self.current_token.value)
                self.advance()
        
        return items

    def parse_derived_expressions(self):
        """Parse derived expressions like 'isActive = subscription == "active"'."""
        derived_expressions = []
        
        # Parse derived expressions until we hit a keyword or end of block
        while (self.current_token and 
               self.current_token.type != 'GUARANTEES_KEYWORD' and 
               self.current_token.type != 'CONSTRAINTS_KEYWORD' and
               self.current_token.type != 'RBRACE' and
               self.current_token.type != 'EOF'):
            
            # Parse derived expression: name = expression
            if self.current_token.type == 'IDENTIFIER':
                name = self.current_token.value
                self.eat('IDENTIFIER')
                
                # Expect equals sign
                self.eat('EQUAL')
                
                # Parse the expression (reusing existing expression parsing)
                expression = self.parse_expression()
                
                # Create DerivedExpression object
                from contracts.contract import DerivedExpression
                derived_expr = DerivedExpression(name, expression)
                derived_expressions.append(derived_expr)
            
            # Skip commas between derived expressions
            if self.current_token and self.current_token.type == 'COMMA':
                self.eat('COMMA')
        
        return derived_expressions

    def parse_expressions(self):
        """Parse a comma-separated list of expressions into Rule objects."""
        expressions = []
        
        # Parse the first expression
        if self.current_token and self.current_token.type in ['IDENTIFIER']:
            rule = self.parse_expression()
            expressions.append(rule)
        
        # Continue parsing comma-separated expressions
        while self.current_token and self.current_token.type == 'COMMA':
            self.eat('COMMA')
            if self.current_token and self.current_token.type == 'IDENTIFIER':
                rule = self.parse_expression()
                expressions.append(rule)
        
        return expressions

    def parse_expression(self):
        """Parse a single expression like 'payment == 'charged'' or 'inventory in ['in_stock', 'reserved'].'"""
        # Parse left operand (usually an identifier)
        if not self.current_token or self.current_token.type != 'IDENTIFIER':
            raise Exception(f"Expected identifier for left operand, got {self.current_token.type if self.current_token else 'EOF'}")
        
        left = self.current_token.value
        self.eat('IDENTIFIER')
        
        # Parse operator
        if self.current_token.type == 'EQUAL':
            operator = '=='
            self.eat('EQUAL')
        elif self.current_token.type == 'NOT_EQUAL':
            operator = '!='
            self.eat('NOT_EQUAL')
        elif self.current_token.type == 'GREATER_THAN':
            operator = '>'
            self.eat('GREATER_THAN')
        elif self.current_token.type == 'LESS_THAN':
            operator = '<'
            self.eat('LESS_THAN')
        elif self.current_token.type == 'GREATER_EQUAL':
            operator = '>='
            self.eat('GREATER_EQUAL')
        elif self.current_token.type == 'LESS_EQUAL':
            operator = '<='
            self.eat('LESS_EQUAL')
        elif self.current_token.type == 'IN':
            operator = 'in'
            self.eat('IN')
        elif self.current_token.type == 'NOT_IN':
            operator = 'not in'
            self.eat('NOT_IN')
        else:
            raise Exception(f"Expected operator (==, !=, >, <, >=, <=, in, not in), got {self.current_token.type if self.current_token else 'EOF'}")
        
        # Parse right operand
        if not self.current_token:
            raise Exception("Expected right operand after operator, got EOF")
        
        if self.current_token.type == 'LSQUARE':  # If it's a list with square brackets
            right = self.parse_list_with_braces()
        elif self.current_token.type == 'STRING':
            right = self.current_token.value
            self.eat('STRING')
        elif self.current_token.type == 'IDENTIFIER':
            right = self.current_token.value
            self.eat('IDENTIFIER')
        elif self.current_token.type == 'FREE_TEXT':
            # Handle numbers and other free text as values
            right = self.current_token.value
            self.eat('FREE_TEXT')
        else:
            raise Exception(f"Expected STRING, IDENTIFIER, FREE_TEXT, or list with [], got {self.current_token.type}")
        
        # Create and return Rule object
        return Rule(left, operator, right)

    def parse_list_with_braces(self):
        """Parse a list in square brackets like ['in_stock', 'reserved']."""
        # Expect left square bracket
        self.eat('LSQUARE')
        
        items = []
        
        # Parse first item if exists
        if self.current_token.type in ['STRING', 'IDENTIFIER', 'FREE_TEXT']:
            if self.current_token.type == 'STRING':
                items.append(self.current_token.value)
                self.eat('STRING')
            else:  # IDENTIFIER or FREE_TEXT
                items.append(self.current_token.value)
                self.eat(self.current_token.type)
        
        # Parse remaining items separated by commas
        while self.current_token and self.current_token.type == 'COMMA':
            self.eat('COMMA')
            if self.current_token.type == 'STRING':
                items.append(self.current_token.value)
                self.eat('STRING')
            elif self.current_token.type in ['IDENTIFIER', 'FREE_TEXT']:
                items.append(self.current_token.value)
                self.eat(self.current_token.type)
            else:
                raise Exception(f"Expected STRING, IDENTIFIER, or FREE_TEXT in list, got {self.current_token.type}")
        
        # Expect right square bracket
        self.eat('RSQUARE')
        
        return items


def parse(tokens):
    """
    Convenience function to parse tokens.
    """
    parser = Parser(tokens)
    return parser.parse()