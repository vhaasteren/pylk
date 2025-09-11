# Comprehensive Signal System Testing Feature

## Using prompts/roles/feature_implementer.md

## Goal
Implement comprehensive testing infrastructure for Pylk's signal system using pytest-qt and Qt Test tools. This will enable systematic debugging of the current signal chain issues and provide robust testing for future signal system development.

## RAG Context
No PINT integration needed - this is purely about testing Qt signal/slot mechanisms and GUI interaction simulation. Use the existing `--testpulsar` mock system for consistent, deterministic test data.

## Git Workflow
See [shared/rules.md](../shared/rules.md#pre-implementation-git-check-mandatory) for details.

**Key points:**
- **CRITICAL**: Check git status before ANY file modifications
- **If git status is clean**: AI creates feature branch directly
- **If git status is dirty**: ABORT and ask human to clean up first
- **AI executes git commands** directly (human approval required by interface design)
- **Branch naming**: `feat/comprehensive-qt-signal-testing` for this feature
- **Base branch**: Branch off from `feat/toa-selection-interaction/phase-1-1`
- **Merge target**: Merge back into `feat/toa-selection-interaction/phase-1-1` when complete
- **NEVER work on main branch** - Always work on feature branch

## Constraints
- Follow existing test structure in `tests/` directory
- Use pytest-qt fixtures (`qapp`, `qtbot`) for Qt testing
- Use QSignalSpy for signal testing
- Use qtbot for user interaction simulation
- Maximum 300 LOC per milestone
- End each milestone with PAUSE line (see shared/rules.md for details)
- All tests must run headlessly using existing `conftest.py` setup
- Tests should be deterministic and not flaky

## Milestone Structure
**Target**: 4 milestones for comprehensive testing coverage
**LOC limit**: Maximum 300 LOC per milestone (hard constraint)
**Focus**: Each milestone tests a specific aspect of the signal system

### Milestone 1: Signal Chain Testing (M1)
**Goal**: Test the complete signal chain from core model to GUI
**Deliverables**:
- `tests/test_signal_chain.py` with TestSignalChain class
- Tests for core model → signal adapter → Qt adapter → GUI signal flow
- QSignalSpy-based tests for signal emission and reception
- Tests with mock pulsar data using `--testpulsar` system
- Mock-based tests for signal handler verification
- Use `PulsarModel.load_mock_data()` for consistent test data

**Success Criteria**:
- All signal chain tests pass
- Signal emission and reception verified at each layer
- Tests identify where signal chain breaks (if it does)
- `make test` passes for new test file

### Milestone 2: User Interaction Simulation (M2)
**Goal**: Test user interactions using qtbot simulation
**Deliverables**:
- `tests/test_user_interaction.py` with TestUserInteractionSimulation class
- Mouse click selection tests using `qtbot.mouseClick()`
- Keyboard shortcut tests using `qtbot.keyClick()`
- Drag selection tests using `qtbot.mousePress()`, `qtbot.mouseMove()`, `qtbot.mouseRelease()`
- Right-click deletion tests
- Focus and event handling tests
- Use mock pulsar data for realistic interaction testing

**Success Criteria**:
- All user interaction tests pass
- Mouse and keyboard events properly simulated
- Event handlers called with correct parameters
- `make test` passes for new test file

### Milestone 3: Model Correctness Testing (M3)
**Goal**: Test model behavior and signal timing using Qt model testers
**Deliverables**:
- `tests/test_model_correctness.py` with TestModelCorrectness class
- Selection mask consistency tests
- Signal emission timing tests using QSignalSpy
- Model state validation tests
- Edge case testing (empty data, invalid inputs)
- Performance testing for signal emission
- Use mock pulsar data for consistent model state testing

**Success Criteria**:
- All model correctness tests pass
- Selection state always consistent
- Signals emitted at correct times
- Edge cases handled properly
- `make test` passes for new test file

### Milestone 4: Visual Regression Testing (M4)
**Goal**: Test visual rendering and UI updates using pixmap comparison
**Deliverables**:
- `tests/test_visual_regression.py` with TestVisualRegression class
- Plot rendering tests using `widget.grab()`
- Selection visual feedback tests
- Layout and visibility tests using `qtbot.waitExposed()`
- Pixmap comparison tests (basic, not full regression)
- UI state validation tests
- Use mock pulsar data for consistent visual testing

**Success Criteria**:
- All visual regression tests pass
- Plots render correctly with different data
- Selection visual feedback works
- UI updates properly after state changes
- `make test` passes for new test file

## Implementation Details

### Test File Structure
```
tests/
├── test_signal_chain.py          # M1: Signal chain testing
├── test_user_interaction.py      # M2: User interaction simulation
├── test_model_correctness.py     # M3: Model correctness testing
├── test_visual_regression.py     # M4: Visual regression testing
└── conftest.py                   # Existing Qt test configuration
```

### Key Testing Patterns

#### 1. Signal Chain Testing
```python
# Test signal emission and reception with mock data
model = PulsarModel(signal_adapter)
model.load_mock_data()  # Load consistent mock data
spy = QSignalSpy(signal_adapter.selectionChanged)
model._signal_handler.emit("selectionChanged", model.selected_mask)
assert spy.count() == 1
assert np.array_equal(spy[0][0], model.selected_mask)
```

#### 2. User Interaction Simulation
```python
# Test mouse clicks
qtbot.mouseClick(view._canvas, 1)  # Left click
mock_toggle.assert_called_once_with(1)

# Test keyboard shortcuts
qtbot.keyClick(view, 'r')  # Reset key
mock_reset.assert_called_once()
```

#### 3. Model Correctness Testing
```python
# Test selection consistency with mock data
model = PulsarModel()
model.load_mock_data()  # Load mock data first
model.toggle_selection(0)
assert model.selected_mask[0] == True
assert not np.any(model.selected_mask[1:])
```

#### 4. Visual Regression Testing
```python
# Test plot rendering with mock data
model = PulsarModel()
model.load_mock_data()  # Load mock data
view.set_model(model)  # Set model with mock data
qtbot.waitExposed(view)
pixmap = view.grab()
assert not pixmap.isNull()
assert pixmap.width() > 0
```

### Mock Strategy
- **Core Models**: Use `PulsarModel.load_mock_data()` for consistent, realistic data
- **Signal Handlers**: Use `unittest.mock.patch` to verify method calls
- **GUI Components**: Test with mock pulsar data for realistic behavior
- **External Dependencies**: Mock file I/O and PINT operations
- **Mock Pulsar Integration**: Leverage existing `--testpulsar` system for test data

### Mock Pulsar Integration
- **Use `PulsarModel.load_mock_data()`**: Provides consistent mock TOAs and residuals
- **Mock TOAs**: `MockTOAs` class with `get_mjds()` and `get_errors()` methods
- **Mock Residuals**: `MockResiduals` class with `time_resids.to()` method
- **Consistent Data**: Same mock data across all tests for reproducibility
- **Realistic Behavior**: Mock classes mimic PINT interfaces for realistic testing

### Test Data
- **Mock Pulsar Data**: Use `PulsarModel.load_mock_data()` for consistent, deterministic data
- **Realistic TOA Data**: Mock system provides configurable number of TOAs (default ~50-100)
- **Selection Masks**: Test various selection patterns (none, some, all)
- **Residuals Data**: Use mock residuals data for consistent visual tests
- **Edge Cases**: Empty data, single TOA, large datasets using mock system
- **Consistent State**: Mock data ensures tests are deterministic and repeatable

## Success Criteria
- All tests pass (`make full`)
- Signal chain issues identified and documented
- User interactions properly simulated and tested
- Model behavior validated and consistent
- Visual rendering tested and working
- No regressions introduced
- Tests are deterministic and not flaky
- Test coverage for critical signal paths

## Quality Gates
- **M1**: `make test` passes for signal chain tests
- **M2**: `make test` passes for user interaction tests
- **M3**: `make test` passes for model correctness tests
- **M4**: `make test` passes for visual regression tests
- **Final**: `make full` passes for all tests

## Debugging Support
The tests will provide:
- **Signal Chain Visibility**: Clear identification of where signals break
- **Interaction Verification**: Confirmation that user events trigger correct actions
- **Model State Validation**: Assurance that data remains consistent
- **Visual Feedback Testing**: Verification that UI updates correctly
- **Regression Prevention**: Protection against future signal system changes

## Future Benefits
- **Systematic Debugging**: Tests will identify exact signal chain issues
- **Rapid Iteration**: Changes can be tested without manual GUI testing
- **Confidence Building**: Comprehensive test coverage for signal system
- **Documentation**: Tests serve as living documentation of expected behavior
- **Multi-GUI Support**: Test framework ready for future GUI implementations

## Notes
- Tests should be designed to work with the current signal system architecture
- If tests reveal design issues, those will be addressed in a separate refactoring phase
- Focus on testing the current implementation, not redesigning it
- Use existing pytest-qt infrastructure and patterns
- Ensure tests run reliably in CI/CD environment
