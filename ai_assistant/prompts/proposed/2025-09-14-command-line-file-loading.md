---
title: Command-Line File Loading
version: 2025-09-14
workflow_version: 2025-09-14
type: feature
status: proposed
priority: medium
complexity: low
estimated_effort: 2-3 hours
---

# Feature Proposal: Command-Line File Loading

## Goal Statement
Add command-line options to pylk to allow loading PAR and TIM files directly on startup, providing both positional and keyword argument support for improved user experience and automation workflows.

## Problem Statement
Currently, users must manually load PAR and TIM files through the GUI after starting pylk. This creates friction for:
- **Automation workflows**: Scripts cannot easily launch pylk with specific data
- **Quick analysis**: Users cannot quickly open specific pulsar data from command line
- **Integration**: Other tools cannot easily launch pylk with pre-loaded data
- **Workflow efficiency**: Extra steps required for common use cases

## Proposed Solution
Add two command-line argument patterns to pylk:

### 1. Positional Arguments
```bash
pylk parfilename timfilename
```
- Load specified PAR and TIM files on startup
- Both arguments required when using positional format
- Overrides `--testpulsar` option

### 2. Keyword Arguments
```bash
pylk --parfile parfilename --timfile timfilename
```
- Optional keyword arguments (default to None)
- Both arguments required when using keyword format
- Overrides `--testpulsar` option

### 3. Precedence Rules
- Positional arguments take precedence over keyword arguments
- Both formats override `--testpulsar` option
- If only one file is provided via keyword args, show appropriate error message

## Technical Requirements

### Files to Modify
- `pylk/app.py` - Add argument parsing for new options
- `pylk/gui/qt/widgets/main_window.py` - Add method to load files on startup
- `pylk/gui/factory.py` - Pass file paths to MainWindow constructor

### Implementation Details

#### 1. Argument Parsing (`pylk/app.py`)
```python
def _parse_arguments(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Pylk - PINT GUI")
    
    # Existing arguments
    parser.add_argument("--version", action="version", version="Pylk 0.1.0")
    parser.add_argument("--testpulsar", action="store_true", help="Load mock pulsar data")
    parser.add_argument("--debug", action="store_true", help="Enable debug logging")
    
    # New file loading arguments
    parser.add_argument("parfile", nargs="?", help="PAR file to load (positional)")
    parser.add_argument("timfile", nargs="?", help="TIM file to load (positional)")
    parser.add_argument("--parfile", dest="parfile_kw", help="PAR file to load (keyword)")
    parser.add_argument("--timfile", dest="timfile_kw", help="TIM file to load (keyword)")
    
    return parser.parse_args(argv[1:])
```

#### 2. MainWindow Enhancement (`pylk/gui/qt/widgets/main_window.py`)
```python
def __init__(self, testpulsar: bool = False, parfile: str | None = None, timfile: str | None = None) -> None:
    # ... existing initialization ...
    
    # Load files if provided
    if parfile and timfile:
        self._load_files_on_startup(parfile, timfile)
    elif parfile or timfile:
        # Error: both files required
        QMessageBox.critical(self, "File Loading Error", "Both PAR and TIM files must be provided")
```

#### 3. File Loading Method
```python
def _load_files_on_startup(self, parfile: str, timfile: str) -> None:
    """Load PAR and TIM files on startup."""
    try:
        self._par_path = parfile
        self._tim_path = timfile
        self._testpulsar = False  # Override testpulsar
        self._maybe_enable_project()
    except Exception as e:
        QMessageBox.critical(self, "File Loading Error", f"Failed to load files:\n{e}")
```

### Validation Requirements
- Both PAR and TIM files must exist and be readable
- File paths can be relative or absolute
- Proper error handling for missing or invalid files
- Clear error messages for incomplete file specifications

## User Experience

### Success Cases
```bash
# Positional arguments
pylk data/pulsar.par data/pulsar.tim

# Keyword arguments  
pylk --parfile data/pulsar.par --timfile data/pulsar.tim

# Mixed with other options
pylk --debug data/pulsar.par data/pulsar.tim
```

### Error Cases
```bash
# Missing one file (positional)
pylk data/pulsar.par
# Error: Both PAR and TIM files must be provided

# Missing one file (keyword)
pylk --parfile data/pulsar.par
# Error: Both --parfile and --timfile must be provided

# File not found
pylk nonexistent.par data/pulsar.tim
# Error: PAR file not found: nonexistent.par
```

## Testing Strategy

### Unit Tests
- Test argument parsing with various combinations
- Test file validation logic
- Test error handling for missing files

### Integration Tests
- Test full startup with file loading
- Test precedence rules (positional vs keyword vs testpulsar)
- Test error handling and user feedback

### Manual Testing
- Test with real PAR/TIM files
- Test with various file path formats (relative, absolute)
- Test error cases and user feedback

## Acceptance Criteria

### Functional Requirements
- [ ] Positional arguments `pylk parfile timfile` load files on startup
- [ ] Keyword arguments `pylk --parfile parfile --timfile timfile` load files on startup
- [ ] Both formats override `--testpulsar` option
- [ ] Proper error handling for missing or invalid files
- [ ] Clear error messages for incomplete specifications

### Technical Requirements
- [ ] No breaking changes to existing functionality
- [ ] Proper argument parsing with validation
- [ ] Integration with existing project loading system
- [ ] Comprehensive error handling and user feedback

### User Experience Requirements
- [ ] Intuitive command-line interface
- [ ] Clear error messages
- [ ] Consistent behavior with existing GUI workflow
- [ ] Support for both relative and absolute file paths

## Implementation Plan

### Milestone 1: Argument Parsing (1 hour)
- Add new arguments to `_parse_arguments()` in `pylk/app.py`
- Implement argument validation logic
- Add precedence rules for different argument types

### Milestone 2: MainWindow Integration (1 hour)
- Modify MainWindow constructor to accept file parameters
- Add `_load_files_on_startup()` method
- Integrate with existing project loading system

### Milestone 3: Testing and Validation (1 hour)
- Add unit tests for argument parsing
- Add integration tests for file loading
- Manual testing with real files
- Error handling validation

## Risk Assessment

### Low Risk
- **File loading logic exists**: MainWindow already has project loading capabilities
- **Argument parsing is straightforward**: Standard argparse functionality
- **No breaking changes**: All changes are additive

### Mitigation Strategies
- **Comprehensive testing**: Test all argument combinations and error cases
- **Graceful error handling**: Clear error messages for all failure modes
- **Backward compatibility**: Ensure existing functionality remains unchanged

## Dependencies
- No external dependencies required
- Uses existing PINT file loading capabilities
- Leverages existing MainWindow project loading system

## Success Metrics
- Users can load PAR/TIM files from command line
- Error handling provides clear feedback
- No regression in existing functionality
- Improved workflow efficiency for common use cases

## Post-Implementation
- Update documentation with new command-line options
- Add examples to README
- Consider adding shell completion scripts
- Monitor user feedback for additional improvements
