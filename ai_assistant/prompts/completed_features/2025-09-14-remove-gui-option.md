# Remove --gui Command-Line Option Proposal

**Date**: 2025-01-27  
**Proposal Type**: Refactoring  
**Priority**: Medium  
**Estimated Effort**: 45 minutes  

## Executive Summary

Remove the `--gui` command-line option from pylk since Qt is now the default and only supported GUI framework. This simplifies the codebase by eliminating unnecessary command-line argument parsing and GUI framework selection logic.

## Problem Statement

The `--gui` command-line option was originally designed to support multiple GUI frameworks (Qt, Tkinter, etc.), but currently only Qt is implemented and supported. The option adds unnecessary complexity to the codebase without providing any functional value, as users have no choice but to use Qt.

## Current State Analysis

The `--gui` option is defined in `pylk/app.py` (lines 102-106) but only supports Qt as the default and only choice. The `GuiFactory` maintains framework selection logic but only implements Qt. References exist in `Makefile` status snapshots (lines 106, 126) and some AI assistant prompts.

## Proposed Solution

### Files to Modify

1. **`pylk/app.py`**: Remove `--gui` argument and `args.gui` usage
2. **`pylk/gui/factory.py`**: Remove `gui_framework` parameter and `get_supported_frameworks()` method
3. **`Makefile`**: Remove --gui references from status snapshots (lines 106, 126)
4. **AI Assistant Prompts**: Update any --gui references in documentation

### Implementation Approach

**Milestone 1: Remove --gui Option and Simplify Factory** (30 minutes)
- Remove `--gui` argument from `argparse` configuration in `pylk/app.py`
- Remove `gui_framework` parameter from `GuiFactory.create_main_window()` method
- Remove `get_supported_frameworks()` method from `GuiFactory`
- Update method calls to not pass `args.gui` parameter
- Remove GUI framework selection logic
- **PAUSE**: Test that application launches correctly with `make fast`

**Milestone 2: Clean Up Documentation and Final Testing** (15 minutes)
- Remove --gui references from Makefile status snapshots (lines 106, 126)
- Update any AI assistant prompt references if found
- Run full test suite (`make full`) to ensure no regressions
- Verify no command-line help shows --gui option
- **PAUSE**: Verify all tests pass and no regressions introduced

## Success Criteria

### Functional Requirements
- [ ] Application launches successfully without --gui option
- [ ] Qt GUI loads and functions normally
- [ ] No command-line help shows --gui option
- [ ] All existing functionality preserved

### Code Quality Requirements
- [ ] No unused code or dead branches
- [ ] Simplified argument parsing logic
- [ ] Cleaner factory pattern implementation
- [ ] All tests pass (`make full`)

### Documentation Requirements
- [ ] Makefile status snapshots updated
- [ ] No references to --gui option in documentation
- [ ] AI assistant prompts updated if needed

## Risk Assessment

**Low Risk** - This is a straightforward refactoring that:
- Removes unused functionality
- Simplifies code without changing behavior
- Only affects command-line interface, not core functionality
- Qt remains the only GUI framework (no functional change)

## Implementation Details

### Specific Code Changes

**In `pylk/app.py`:**
```python
# REMOVE these lines (101-106):
parser.add_argument(
    "--gui",
    choices=GuiFactory.get_supported_frameworks(),
    default="qt",
    help="GUI framework to use (default: qt)",
)

# CHANGE this line (148):
# FROM: win = GuiFactory.create_main_window(args.gui, testpulsar=args.testpulsar)
# TO:   win = GuiFactory.create_main_window(testpulsar=args.testpulsar)
```

**In `pylk/gui/factory.py`:**
```python
# CHANGE method signature:
# FROM: def create_main_window(gui_framework: str = "qt", testpulsar: bool = False) -> Any:
# TO:   def create_main_window(testpulsar: bool = False) -> Any:

# REMOVE entire get_supported_frameworks() method (lines 35-41)

# SIMPLIFY implementation to always use Qt (lines 27-32)
```

## Testing Strategy

- Verify application launches with `make fast`
- Confirm --gui option no longer appears in help
- Run full test suite (`make full`) to ensure no regressions

## Rollback Plan

Changes can be easily reverted by restoring the --gui argument and gui_framework parameter.

## Dependencies

- No external dependencies or PINT integration impact

## Timeline

- **Milestone 1**: 30 minutes (remove CLI argument and simplify factory)
- **Milestone 2**: 15 minutes (clean up documentation and final testing)
- **Total**: ~45 minutes

## Conclusion

Removing the `--gui` command-line option will simplify the pylk codebase by eliminating unused functionality while maintaining all existing behavior. Since Qt is the only supported GUI framework, this change has no functional impact on users but improves code maintainability and reduces complexity.
