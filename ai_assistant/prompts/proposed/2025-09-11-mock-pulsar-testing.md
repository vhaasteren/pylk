kkk Feature Prompt: Mock Pulsar Testing System

## Overview

Implement a comprehensive mock pulsar testing system that allows the Pylk GUI to run with synthetic data for testing and development purposes. This system will provide a `--testpulsar` command-line option that loads a mock pulsar with predefined TOAs and residuals, enabling GUI testing without requiring real PAR/TIM files.

## Context and RAG Information

### Current Architecture Analysis

Based on the codebase analysis, the current Pylk architecture follows a clean separation between core models and GUI adapters:

**Core Layer:**
- `PulsarModel` (GUI-agnostic) in `pylk/core/models/pulsar.py`
- Uses PINT's `get_model_and_toas()` and `Residuals` classes
- Emits signals via `SignalInterface` for loose coupling

**Adapter Layer:**
- `QtPulsarModelAdapter` bridges core model to Qt signals
- `QtProjectControllerAdapter` manages project lifecycle
- `QtSignalAdapter` converts generic signals to Qt signals

**GUI Layer:**
- `MainWindow` handles file operations and project management
- `PlkView` displays plots and handles user interactions
- Command-line parsing in `pylk/app.py` with `--gui` option

### PINT Dependencies Identified

The current implementation relies on these PINT structures:
1. **Model**: Returned by `get_model_and_toas()` - timing model with parameters
2. **TOAs**: Returned by `get_model_and_toas()` - Time of Arrival data
3. **Residuals**: Created from `pint.residuals.Residuals(toas, model)`

### Required Mock Classes

Based on duck-typing analysis, we need to create mock versions of:

1. **MockModel**: Mimics PINT timing model interface
   - Must have `.PSR.value` attribute (pulsar name)
   - Must be compatible with `Residuals` constructor
   - Should have minimal/null attributes elsewhere

2. **MockTOAs**: Mimics PINT TOAs interface
   - Must have `get_mjds().value` method returning numpy array
   - Must have `get_errors().value` method returning numpy array
   - Must support indexing with boolean arrays: `toas[mask]`
   - Must have `len()` support

3. **MockResiduals**: Mimics PINT residuals interface
   - Must have `time_resids.to("us").value` method returning numpy array

## Feature Requirements

### 1. Command Line Integration

**Requirement**: Add `--testpulsar` option to command-line parser
- **Location**: `pylk/app.py` in `_parse_arguments()` function
- **Behavior**: When specified, bypass normal PAR/TIM loading and activate mock pulsar
- **Default**: False (normal operation)

### 2. Mock Pulsar Data Generation

**Requirement**: Generate synthetic pulsar data with specific characteristics
- **TOA Count**: 100 TOAs
- **Time Range**: [54000, 60000] seconds (MJD-based)
- **Residuals**: `res = sin(TOA * numpy.pi * 2 / 2000) * 1e-7` seconds
- **Errors**: `1e-7` seconds for all TOAs
- **Pulsar Name**: "MOCK" or similar

### 3. Mock PINT Classes Implementation

**Requirement**: Create duck-typed mock classes that satisfy PINT interface requirements

#### MockModel Class
```python
class MockModel:
    def __init__(self, psr_name="MOCK"):
        self.PSR = type('PSR', (), {'value': psr_name})()
        # Add other minimal attributes as needed
```

#### MockTOAs Class
```python
class MockTOAs:
    def __init__(self, mjds, errors):
        self._mjds = mjds
        self._errors = errors
    
    def get_mjds(self):
        return type('MJD', (), {'value': self._mjds})()
    
    def get_errors(self):
        return type('Error', (), {'value': self._errors})()
    
    def __len__(self):
        return len(self._mjds)
    
    def __getitem__(self, mask):
        return MockTOAs(self._mjds[mask], self._errors[mask])
```

#### MockResiduals Class
```python
class MockResiduals:
    def __init__(self, residuals):
        self.time_resids = type('TimeResids', (), {
            'to': lambda unit: type('Unit', (), {'value': residuals})()
        })()
```

### 4. Integration Points

**Requirement**: Integrate mock system into existing architecture without breaking normal operation

#### Core Model Integration
- **Location**: `pylk/core/models/pulsar.py`
- **Method**: Modify `load()` method to detect mock mode
- **Behavior**: When in mock mode, create mock objects instead of calling PINT

#### Project Controller Integration
- **Location**: `pylk/core/controllers/project.py`
- **Method**: Pass mock flag through controller chain
- **Behavior**: Ensure mock mode is preserved through project lifecycle

#### GUI Integration
- **Location**: `pylk/gui/qt/widgets/main_window.py`
- **Method**: Modify project loading logic
- **Behavior**: Handle mock project loading in `_on_project_loaded()`

### 5. Mock Pulsar Purging

**Requirement**: Clear mock pulsar when real PAR/TIM files are loaded
- **Trigger**: When "Open PAR" or "Open TIM" buttons are pressed
- **Behavior**: Close mock project and return to no-pulsar state
- **Implementation**: Modify `_on_open_par()` and `_on_open_tim()` methods

### 6. Signal Compatibility

**Requirement**: Ensure mock pulsar works with existing signal system
- **Model Signals**: `modelChanged`, `toasChanged`
- **Residuals Signals**: `residualsChanged` with proper payload
- **Selection Signals**: `selectionChanged` with boolean array
- **Project Signals**: `projectLoaded`, `projectClosed`

## Implementation Plan

### Phase 1: Mock Classes and Data Generation
1. Create `pylk/core/mocks/` directory
2. Implement `MockModel`, `MockTOAs`, `MockResiduals` classes
3. Create data generation utilities for synthetic TOAs
4. Add unit tests for mock classes

### Phase 2: Command Line Integration
1. Add `--testpulsar` argument to `_parse_arguments()`
2. Pass mock flag through application initialization
3. Test command-line parsing

### Phase 3: Core Model Integration
1. Modify `PulsarModel.load()` to support mock mode
2. Add mock data generation in core model
3. Ensure signal emission works with mock data
4. Test core model with mock data

### Phase 4: Project Controller Integration
1. Modify `ProjectController.open_project()` to handle mock mode
2. Ensure mock projects are properly managed
3. Test project lifecycle with mock data

### Phase 5: GUI Integration
1. Modify `MainWindow` to handle mock project loading
2. Implement mock pulsar purging on real file load
3. Test GUI interactions with mock data
4. Ensure proper signal connections

### Phase 6: Testing and Validation
1. Test complete mock pulsar workflow
2. Test switching from mock to real pulsar
3. Test all GUI interactions with mock data
4. Validate signal chain functionality

## Technical Specifications

### Mock Data Specifications
- **TOA Count**: Exactly 100 TOAs
- **Time Range**: [54000, 60000] seconds (6000 second span)
- **Time Spacing**: Uniform distribution across range
- **Residual Formula**: `sin(TOA * π * 2 / 2000) * 1e-7` seconds
- **Error Value**: `1e-7` seconds (constant)
- **Pulsar Name**: "MOCK"

### Interface Requirements
- **Duck Typing**: Mock classes must satisfy PINT interface contracts
- **Signal Compatibility**: Must work with existing signal system
- **Memory Efficiency**: Minimal memory footprint for mock objects
- **Performance**: Fast initialization and data access

### Error Handling
- **Graceful Degradation**: Mock system should not break normal operation
- **Clear Error Messages**: Informative messages for mock-specific issues
- **Fallback Behavior**: Proper fallback when mock system fails

## Success Criteria

### Functional Requirements
- [ ] `pylk --testpulsar` launches with mock pulsar loaded
- [ ] Mock pulsar displays 100 TOAs with sine wave residuals
- [ ] All GUI interactions work with mock data (selection, plotting, etc.)
- [ ] Real PAR/TIM loading clears mock pulsar
- [ ] Signal system works correctly with mock data

### Technical Requirements
- [ ] Mock classes satisfy PINT interface contracts
- [ ] No breaking changes to existing functionality
- [ ] Proper separation between mock and real data paths
- [ ] Clean code organization with mock classes in separate module

### Testing Requirements
- [ ] Unit tests for all mock classes
- [ ] Integration tests for mock pulsar workflow
- [ ] GUI interaction tests with mock data
- [ ] Signal chain validation tests

## File Structure

```
pylk/
├── core/
│   ├── mocks/
│   │   ├── __init__.py
│   │   ├── mock_model.py      # MockModel class
│   │   ├── mock_toas.py       # MockTOAs class
│   │   ├── mock_residuals.py  # MockResiduals class
│   │   └── data_generator.py  # Synthetic data generation
│   └── models/
│       └── pulsar.py          # Modified to support mock mode
├── gui/
│   └── qt/
│       └── widgets/
│           └── main_window.py # Modified to handle mock projects
└── app.py                     # Modified to add --testpulsar option
```

## Dependencies

### New Dependencies
- None (uses existing numpy and standard library)

### Modified Dependencies
- No changes to existing dependencies
- Mock classes must be compatible with existing PINT interface usage

## Risk Assessment

### Low Risk
- Mock class implementation (straightforward duck typing)
- Command-line argument addition (isolated change)
- Data generation (mathematical, well-defined)

### Medium Risk
- Signal system integration (complex signal chain)
- GUI integration (multiple interaction points)
- Project lifecycle management (state management)

### High Risk
- PINT interface compatibility (must match exact interface)
- Mock data purging (state management complexity)
- Signal chain debugging (existing signal issues)

## Mitigation Strategies

### Interface Compatibility
- Create comprehensive interface tests
- Use type hints and runtime checks
- Implement gradual interface validation

### Signal System
- Leverage existing signal debugging infrastructure
- Add extensive logging for mock signal flow
- Test signal chain in isolation

### State Management
- Implement clear state transitions
- Add state validation checks
- Use existing project controller patterns

## Future Enhancements

### Phase 2 Features
- Configurable mock data parameters
- Multiple mock pulsar templates
- Mock data export/import functionality

### Phase 3 Features
- Interactive mock data generation
- Real-time mock data modification
- Mock data visualization tools

## Conclusion

This mock pulsar testing system will provide a robust foundation for GUI testing and development, enabling rapid iteration without requiring real pulsar data. The implementation follows existing architectural patterns and maintains clean separation between mock and real data paths.

The system is designed to be minimally invasive, requiring only targeted modifications to existing code while providing comprehensive testing capabilities. The duck-typing approach ensures compatibility with existing PINT-dependent code while maintaining clean interfaces.

Success of this feature will be measured by the ability to run `pylk --testpulsar` and immediately see a functional GUI with synthetic pulsar data, enabling efficient development and testing workflows.
