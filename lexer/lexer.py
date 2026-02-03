"""
Lexer implementation for the Gem programming language.
Converts source code into tokens.
"""


class Token:
    def __init__(self, type_, value):
        self.type = type_
        self.value = value

    def __repr__(self):
        return f"Token({self.type}, {self.value})"


KEYWORDS = {
    'contract': 'CONTRACT_KEYWORD',
    'intent': 'INTENT_KEYWORD',
    'inputs': 'INPUTS_KEYWORD',
    'guarantees': 'GUARANTEES_KEYWORD',
    'constraints': 'CONSTRAINTS_KEYWORD',
    'derived': 'DERIVED_KEYWORD',  # New keyword for derived expressions
    'execution': 'EXECUTION_KEYWORD',  # New keyword for execution blocks
    'satisfies': 'SATISFIES_KEYWORD',  # New keyword for linking execution to contract
    'return': 'RETURN_KEYWORD'  # New keyword for return statement in execution
}

OPERATORS = {
    '==': 'EQUAL',
    '!=': 'NOT_EQUAL',
    '>': 'GREATER_THAN',
    '<': 'LESS_THAN',
    '>=': 'GREATER_EQUAL',
    '<=': 'LESS_EQUAL',
    'in': 'IN',
    'not': 'NOT'  # Will be handled specially for 'not in'
}

ASSIGNMENT_OPERATORS = {
    '=': 'EQUAL'  # For derived expression assignment
}


class Lexer:
    def __init__(self, text):
        self.text = text
        self.pos = 0
        self.current_char = self.text[self.pos] if self.text else None

    def advance(self):
        """Move to the next character in the input text."""
        self.pos += 1
        if self.pos >= len(self.text):
            self.current_char = None
        else:
            self.current_char = self.text[self.pos]

    def peek(self):
        """Look at the next character without advancing position."""
        peek_pos = self.pos + 1
        if peek_pos >= len(self.text):
            return None
        return self.text[peek_pos]

    def skip_whitespace(self):
        """Skip whitespace characters."""
        while self.current_char is not None and self.current_char.isspace():
            self.advance()

    def skip_comment(self):
        """Skip comment lines starting with #."""
        while self.current_char is not None and self.current_char != '\n':
            self.advance()
        # Skip the newline character as well
        if self.current_char == '\n':
            self.advance()

    def read_word(self):
        """Read a word token."""
        start_pos = self.pos
        while self.current_char is not None and (self.current_char.isalnum() or self.current_char == '_'):
            self.advance()
        word = self.text[start_pos:self.pos]
        token_type = KEYWORDS.get(word, 'IDENTIFIER')
        return Token(token_type, word)

    def read_string(self):
        """Read a string token."""
        start_pos = self.pos
        # Skip the opening quote
        quote_char = self.current_char
        self.advance()
        
        # Read until the closing quote
        while self.current_char is not None and self.current_char != quote_char:
            self.advance()
        
        if self.current_char == quote_char:
            self.advance()  # Skip the closing quote
            # Extract the string content without the quotes
            string_content = self.text[start_pos+1:self.pos-1]
            return Token('STRING', string_content)
        else:
            raise Exception(f"Unterminated string starting at position {start_pos}")

    def read_operator(self):
        """Read operator tokens like ==, !=, >, <, etc."""
        start_pos = self.pos
        
        # Handle multi-character operators
        if self.current_char == '=' and self.peek() == '=':
            self.advance()  # Move to second =
            self.advance()  # Move past second =
            return Token('EQUAL', '==')
        elif self.current_char == '!' and self.peek() == '=':
            self.advance()  # Move to =
            self.advance()  # Move past =
            return Token('NOT_EQUAL', '!=')
        elif self.current_char == '>' and self.peek() == '=':
            self.advance()  # Move to =
            self.advance()  # Move past =
            return Token('GREATER_EQUAL', '>=')
        elif self.current_char == '<' and self.peek() == '=':
            self.advance()  # Move to =
            self.advance()  # Move past =
            return Token('LESS_EQUAL', '<=')
        elif self.current_char == '>' and self.peek() != '=':
            self.advance()  # Move past >
            return Token('GREATER_THAN', '>')
        elif self.current_char == '<' and self.peek() != '=':
            self.advance()  # Move past <
            return Token('LESS_THAN', '<')
        elif self.current_char == 'i' and self.peek() == 'n':
            self.advance()  # Move to n
            self.advance()  # Move past n
            return Token('IN', 'in')
        elif self.current_char == 'n' and self.peek() == 'o' and self.pos + 2 < len(self.text) and self.text[self.pos+2] == 't':
            # Check for 'not' followed by space to distinguish from 'not in'
            if self.pos + 3 >= len(self.text) or self.text[self.pos+3].isspace():
                self.advance()  # Move to o
                self.advance()  # Move to t
                self.advance()  # Move past t
                return Token('NOT', 'not')
            # Otherwise, it might be 'not in', which we'll handle separately
            else:
                # This could be part of 'not in', but we'll handle that in get_next_token
                self.advance()  # Move to o
                self.advance()  # Move to t
                self.advance()  # Move past t
                return Token('NOT', 'not')
        else:
            # Single character operator
            op = self.current_char
            self.advance()
            return Token('OPERATOR', op)

    def get_next_token(self):
        """Get the next token from the input text."""
        while self.current_char is not None:
            if self.current_char.isspace():
                self.skip_whitespace()
                continue

            # Handle comments starting with #
            if self.current_char == '#':
                self.skip_comment()
                continue

            if self.current_char.isalpha():
                word = self.read_word()
                # Special handling for 'not in' and standalone 'in'
                if word.value == 'not':
                    # Check if the next non-whitespace character is 'in'
                    # We need to look ahead without consuming tokens
                    temp_pos = self.pos
                    temp_char = self.current_char
                    
                    # Skip whitespace
                    while self.current_char is not None and self.current_char.isspace():
                        self.advance()
                    
                    if self.current_char is not None and self.current_char.isalpha():
                        # Check if it's 'in'
                        start_pos = self.pos
                        
                        # Read the next word
                        while self.current_char is not None and (self.current_char.isalnum() or self.current_char == '_'):
                            self.advance()
                        next_word = self.text[start_pos:self.pos]
                        
                        if next_word == 'in':
                            return Token('NOT_IN', 'not in')
                        else:
                            # Reset position and return the 'not' token
                            self.pos = temp_pos
                            self.current_char = temp_char
                            return word
                    else:
                        # Reset position and return the 'not' token
                        self.pos = temp_pos
                        self.current_char = temp_char
                        return word
                elif word.value == 'in':
                    # Check if this 'in' is part of an expression (not intent text)
                    # Look at previous tokens to determine context
                    # For now, we'll treat standalone 'in' as the IN operator
                    # In a more sophisticated implementation, we'd track parsing context
                    return Token('IN', 'in')
                return word

            if self.current_char in '{}':
                char = self.current_char
                self.advance()
                if char == '{':
                    return Token('LBRACE', char)
                else:
                    return Token('RBRACE', char)

            if self.current_char == '[':
                self.advance()
                return Token('LSQUARE', '[')

            if self.current_char == ']':
                self.advance()
                return Token('RSQUARE', ']')

            if self.current_char == ':':
                self.advance()
                return Token('COLON', ':')

            if self.current_char == ',':
                self.advance()
                return Token('COMMA', ',')

            if self.current_char == '"':
                return self.read_string()

            if self.current_char == "'":
                return self.read_string()

            # Check for assignment operator (=) in derived context
            # For now, we'll handle this by checking if we're in a derived block context
            # A more sophisticated approach would track parsing state
            if self.current_char == '=':
                # Check if this is a single = (assignment) or == (equality)
                if self.peek() == '=':
                    return self.read_operator()  # This will return EQUAL for ==
                else:
                    # Single = for assignment
                    self.advance()
                    return Token('EQUAL', '=')
            
            # Check for other operators
            if self.current_char in ['!', '<', '>']:
                return self.read_operator()
            
            # Handle free text (anything that's not a special character or keyword)
            # This will catch intent text and other free-form text
            start_pos = self.pos
            while (self.current_char is not None and 
                   self.current_char not in ['{', '}', ':', ',', '[', ']', ' ', '\t', '\n', '\r', '#'] and
                   not (self.current_char == '!' and self.peek() == '=') and
                   not (self.current_char == '=' and self.peek() == '=') and
                   not (self.current_char == '<' and self.peek() == '=') and
                   not (self.current_char == '>' and self.peek() == '=')):
                self.advance()
            
            text_content = self.text[start_pos:self.pos].strip()
            if text_content:
                # Check if it's a known operator that wasn't caught above
                if text_content in OPERATORS:
                    return Token(OPERATORS[text_content], text_content)
                else:
                    # Treat as free text
                    return Token('FREE_TEXT', text_content)

            # For other characters, try to handle them appropriately
            if self.current_char not in ['{', '}', ':', ',', '[', ']']:
                # Could be part of an expression - try to read it
                start_pos = self.pos
                while (self.current_char is not None and 
                       self.current_char not in ['{', '}', ':', ',', ' ', '\t', '\n', '\r', '[', ']']):
                    self.advance()
                # Strip leading/trailing whitespace
                text_content = self.text[start_pos:self.pos].strip()
                if text_content:
                    # Check if it's a known operator that wasn't caught above
                    if text_content in OPERATORS:
                        return Token(OPERATORS[text_content], text_content)
                    else:
                        # Treat as identifier or other token
                        token_type = KEYWORDS.get(text_content, 'IDENTIFIER')
                        return Token(token_type, text_content)

            # If we reach here, move past the character
            self.advance()

        return Token('EOF', None)

    def tokenize(self):
        """
        Convert the input text into a list of tokens.
        """
        tokens = []
        while True:
            token = self.get_next_token()
            tokens.append(token)
            if token.type == 'EOF':
                break
        return tokens


def tokenize(text):
    """
    Convenience function to tokenize text.
    """
    lexer = Lexer(text)
    return lexer.tokenize()