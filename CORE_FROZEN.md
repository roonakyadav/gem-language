# Gem Language Core - FROZEN

This document formally declares the Gem language core as frozen. All future changes must maintain backward compatibility.

## Frozen Components

### 1. Contract Syntax
The following syntax elements are frozen and will not change:

```
contract ContractName {
  intent: "Free text description"
  inputs: input1, input2, input3
  derived:
    derived1 = expression1,
    derived2 = expression2
  guarantees:
    guarantee1,
    guarantee2
  constraints:
    constraint1,
    constraint2
}

execution ExecutionName satisfies ContractName {
  return {
    key1: value1,
    key2: value2
  }
}
```

- Contract keyword and structure
- Intent, inputs, derived, guarantees, constraints blocks
- Execution keyword and structure
- Return block syntax
- Expression syntax (comparisons, boolean operators, etc.)

### 2. Validation Semantics
The following validation behaviors are frozen:

#### Static Validation (ContractValidator)
- Symbol resolution rules
- Circular dependency detection
- Duplicate name detection
- Operator validation
- Structural integrity checks
- Error message format and content

#### Runtime Validation (run_contract, run_execution)
- Context validation against inputs
- Derived expression evaluation order
- Guarantee evaluation semantics
- Constraint evaluation semantics
- Violation reporting format

### 3. Public API
The following public API functions and their signatures are frozen:

```python
validate_contract_file(path: str) -> ValidationResult
validate_contract_source(source: str) -> ValidationResult
run_execution(contract_source: str, execution_source: str) -> ExecutionResult
```

Including:
- Function names and parameters
- Return types and structure
- Error handling behavior
- Data class attributes

## Backward Compatibility Requirements

All future changes must:

1. **Maintain Syntax Compatibility**
   - Existing valid contracts must remain valid
   - Parsing behavior must be identical
   - No breaking changes to token structure

2. **Maintain Semantic Compatibility**
   - Validation results for identical inputs must be identical
   - Error messages must maintain consistent structure
   - Runtime behavior must be preserved

3. **Maintain API Compatibility**
   - Public function signatures cannot change
   - Return value structures cannot change
   - Exception types and handling cannot change

## What Can Change

The following are allowed to evolve:

### Performance Improvements
- Internal implementation optimizations
- Parser efficiency improvements
- Memory usage reductions

### New Features (Optional Extensions)
- New optional contract blocks (must be backward compatible)
- Additional validation rules (must not break existing contracts)
- Enhanced error reporting (must maintain existing format)

### Internal Architecture
- Module reorganization (as long as public API unchanged)
- Refactoring of internal components
- Implementation improvements

### Tooling and Documentation
- Better developer tools
- Enhanced documentation
- Improved examples and tutorials

## Versioning Policy

This is version 1.0.0 of the frozen core. Future versions will follow semantic versioning:

- **MAJOR**: Breaking changes (not allowed per this policy)
- **MINOR**: Backward-compatible feature additions
- **PATCH**: Backward-compatible bug fixes

## Enforcement

This is a design contract, not automated enforcement. The development team commits to:

1. Reviewing all proposed changes against this policy
2. Maintaining comprehensive test coverage to detect regressions
3. Documenting any deviations or exceptions
4. Providing migration paths if breaking changes become absolutely necessary

## Rationale

Freezing the core ensures:
- Stable integration for external users
- Predictable behavior for contract authors
- Reliable tooling development
- Long-term maintainability
- Trust in the language ecosystem

---
*Last Updated: February 2, 2026*
*Version: 1.0.0*