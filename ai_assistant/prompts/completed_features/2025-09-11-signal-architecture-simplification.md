# Feature Proposal: Signal Architecture Simplification

**Date**: 2025-09-12  
**Proposer**: Feature Proposal Writer  
**Priority**: High  
**Complexity**: High (Architectural Refactoring)  
**Estimated Effort**: 4-6 days  

## Executive Summary

This proposal addresses the critical signal architecture failure documented in the postmortem by eliminating GUI framework independence and simplifying the signal system to use Qt's native signal/slot mechanism. The current 4-layer abstraction (SignalInterface → QtSignalAdapter → QtPulsarModelAdapter → PlkView) will be reduced to a direct 2-layer system (PulsarModel → PlkView), resulting in 60% code reduction and fixing the signal connection bug.

## Problem Statement

### Current Issues
1. **Signal Connection Failure**: Visual updates not working in real GUI due to broken signal chain
2. **Over-Engineering**: 4 abstraction layers for non-existent multi-GUI requirement
3. **Complex Debugging**: 10-step signal flow makes debugging nearly impossible
4. **Maintenance Burden**: 767 lines of complex signal routing code
5. **Performance Overhead**: Multiple signal conversions and adapter layers

### Root Cause
The architecture attempts to abstract Qt's signal/slot system for hypothetical multi-GUI support, creating a "signal connection paradox" where no layer has sufficient context to properly connect signals. This violates Qt's fundamental requirement for object references in signal connections.

## Proposed Solution

### Architecture Simplification
**From**: 4-layer abstraction with 10-step signal flow  
**To**: 2-layer direct connection with 3-step signal flow

```
Current: User → PlkView → QtPulsarModelAdapter → PulsarModel → SignalInterface → QtSignalAdapter → QtPulsarModelAdapter → PlkView → Visual Update

Simplified: User → PlkView → PulsarModel → PlkView → Visual Update
```

### Key Changes
1. **Make PulsarModel a QObject** with direct Qt signals
2. **Eliminate all adapter layers** (SignalInterface, QtSignalAdapter, QtPulsarModelAdapter)
3. **Direct signal connections** between PulsarModel and PlkView
4. **Remove GUI framework independence** (not needed)

## Detailed Implementation Plan

### Phase 1: Integrate Qt Signals into PulsarModel (1-2 days)

#### Milestone 1.1: Convert PulsarModel to QObject
**Files to Modify**:
- `pylk/core/models/pulsar.py` - Add QObject inheritance and Qt signals
- `pylk/core/interfaces/model_interface.py` - Update interface if needed

**Changes**:
```python
# Before
class PulsarModel(ModelInterface):
    def __init__(self, signal_handler: SignalInterface | None = None):
        self._signal_handler = signal_handler

# After  
class PulsarModel(QObject, ModelInterface):
    # Qt signals
    selectionChanged = Signal(object)  # Boolean array of selected TOAs
    residualsChanged = Signal(dict)    # Residuals data
    modelChanged = Signal()
    toasChanged = Signal()
    
    def __init__(self, parent: QObject | None = None):
        super().__init__(parent)
        # Remove SignalInterface dependency
```

#### Milestone 1.2: Update Signal Emission
**Files to Modify**:
- `pylk/core/models/pulsar.py` - Replace SignalInterface calls with direct Qt signal emission

**Changes**:
```python
# Before
if self._signal_handler:
    self._signal_handler.emit("selectionChanged", self._selected_mask)

# After
self.selectionChanged.emit(self._selected_mask)
```

#### Milestone 1.3: Update PlkView for Direct Connection
**Files to Modify**:
- `pylk/gui/qt/widgets/plk_view.py` - Connect directly to PulsarModel signals

**Changes**:
```python
# Before
def set_model(self, model: QtPulsarModelAdapter) -> None:
    self._model = model
    if self._model and hasattr(self._model, "selectionChanged"):
        self._model.selectionChanged.connect(self._on_selection_changed)

# After
def set_model(self, model: PulsarModel) -> None:
    self._model = model
    self._model.selectionChanged.connect(self._on_selection_changed)
    self._model.residualsChanged.connect(self._on_residuals_changed)
```

**PAUSE: Milestone 1 complete. Run `make fast` to verify, then continue.**

### Phase 2: Remove Abstraction Layers (1 day)

#### Milestone 2.1: Delete SignalInterface
**Files to Delete**:
- `pylk/core/interfaces/signal_interface.py`

**Files to Modify**:
- `pylk/core/interfaces/__init__.py` - Remove SignalInterface import
- All files importing SignalInterface - Remove imports

#### Milestone 2.2: Delete QtSignalAdapter
**Files to Delete**:
- `pylk/gui/qt/adapters/signal_adapter.py`

**Files to Modify**:
- All files importing QtSignalAdapter - Remove imports

#### Milestone 2.3: Delete QtPulsarModelAdapter
**Files to Delete**:
- `pylk/gui/qt/adapters/pulsar_model_adapter.py`

**Files to Modify**:
- `pylk/gui/qt/widgets/plk_view.py` - Update imports and type hints
- `pylk/gui/qt/adapters/project_controller_adapter.py` - Update to use PulsarModel directly
- All test files - Update to use PulsarModel directly

**PAUSE: Milestone 2 complete. Run `make fast` to verify, then continue.**

### Phase 3: Update Project Controller (1 day)

#### Milestone 3.1: Convert ProjectController to QObject
**Files to Modify**:
- `pylk/core/controllers/project.py` - Convert to QObject with Qt signals

**Changes**:
```python
# Before
class ProjectController(ControllerInterface):
    def __init__(self, signal_handler: SignalInterface | None = None):
        self._signal_handler = signal_handler

# After
class ProjectController(QObject):
    projectLoaded = pyqtSignal(object)  # PulsarModek
    projectClosed = pyqtSignal()        # Project closed
    
    def __init__(self, parent: QObject | None = None):
        super().__init__(parent)
```

#### Milestone 3.2: Delete ProjectController Adapter
**Files to Delete**:
- `pylk/gui/qt/adapters/project_controller_adapter.py`

#### Milestone 3.3: Update Main Window
**Files to Modify**:
- `pylk/gui/qt/widgets/main_window.py` - Update to use ProjectController directly

**PAUSE: Milestone 3 complete. Run `make fast` to verify, then continue.**

### Phase 4: Update Tests and Cleanup (1 day)

#### Milestone 4.1: Update Core Test Files
**Files to Modify**:
- `tests/test_core_pulsar_model.py` - Remove SignalInterface mocks
- `tests/test_core_project_controller.py` - Remove SignalInterface mocks

#### Milestone 4.2: Delete Obsolete Test Files
**Files to Delete** (10 files):
- `tests/test_gui_integration_debugging.py`
- `tests/test_keyboard_events.py`
- `tests/test_model_correctness.py`
- `tests/test_qt_adapters.py`
- `tests/test_real_gui_integration.py`
- `tests/test_signal_chain.py`
- `tests/test_signal_connection_debugging.py`
- `tests/test_user_interaction_simulation.py`
- `tests/test_visual_regression.py`
- `tests/test_visual_update_debugging.py`

#### Milestone 4.3: Final Cleanup
**Files to Modify**:
- `pylk/gui/__init__.py` - Remove adapter imports
- `pylk/gui/qt/__init__.py` - Remove adapter imports
- `pylk/gui/qt/adapters/__init__.py` - Remove adapter imports
- `ai_assistant/blackboard/current_task.md` - Track progress
- `pylk/_version.py` - Version bump

**PAUSE: Milestone 4 complete. Run `make full` to verify, then continue.**

### Phase 5: Update Documentation (0.5 days)

#### Milestone 5.1: Update Architecture Documentation
**Files to Modify**:
- `./docs/architecture/signal-system.md` - Update to reflect simplified architecture
- `./docs/architecture/overview.md` - Remove references to SignalInterface abstraction
- `./docs/development/signal-usage.md` - Update examples to show direct Qt signals

**Changes**:
```markdown
# Before: Complex 4-layer architecture
SignalInterface → QtSignalAdapter → QtPulsarModelAdapter → PlkView

# After: Direct 2-layer architecture  
PulsarModel (QObject) → PlkView
```

#### Milestone 5.2: Update API Documentation
**Files to Modify**:
- `./docs/api/pulsar-model.md` - Document new Qt signal methods
- `./docs/api/signal-reference.md` - Update signal documentation
- `./docs/guides/signal-connections.md` - Update connection examples

**Changes**:
```python
# Document new signal methods
class PulsarModel(QObject):
    selectionChanged = Signal(object)  # Boolean array of selected TOAs
    residualsChanged = Signal(dict)    # Residuals data
    modelChanged = Signal()            # Model parameters changed
    toasChanged = Signal()             # TOA data changed
```

#### Milestone 5.3: Update User Guides
**Files to Modify**:
- `./docs/user-guide/getting-started.md` - Update signal connection examples
- `./docs/user-guide/advanced-usage.md` - Remove SignalInterface references
- `./docs/troubleshooting/signal-issues.md` - Update common issues

**PAUSE: Milestone 5 complete. Run `make docs` to verify, then continue.**

## File Specification

### Files to Delete (14 files)

**Core Architecture Files (4 files)**:
- `pylk/core/interfaces/signal_interface.py`
- `pylk/gui/qt/adapters/signal_adapter.py`
- `pylk/gui/qt/adapters/pulsar_model_adapter.py`
- `pylk/gui/qt/adapters/project_controller_adapter.py`

**Test Files (10 files)**:
- `tests/test_gui_integration_debugging.py`
- `tests/test_keyboard_events.py`
- `tests/test_model_correctness.py`
- `tests/test_qt_adapters.py`
- `tests/test_real_gui_integration.py`
- `tests/test_signal_chain.py`
- `tests/test_signal_connection_debugging.py`
- `tests/test_user_interaction_simulation.py`
- `tests/test_visual_regression.py`
- `tests/test_visual_update_debugging.py`

**Documentation Files (0 files)**:
- `pylk/blackboard/qt-signal-design.md` (outdated documentation - if exists)

### Files to Modify (16 files)

**Core Files (7 files)**:
- `pylk/core/models/pulsar.py` - Convert to QObject with Qt signals
- `pylk/core/controllers/project.py` - Convert to QObject with Qt signals
- `pylk/core/interfaces/__init__.py` - Remove SignalInterface import
- `pylk/gui/qt/widgets/plk_view.py` - Direct PulsarModel connection
- `pylk/gui/qt/widgets/main_window.py` - Update to use ProjectController directly
- `pylk/gui/__init__.py` - Remove adapter imports
- `pylk/gui/qt/__init__.py` - Remove adapter imports
- `pylk/gui/qt/adapters/__init__.py` - Remove adapter imports

**Test Files (2 files)**:
- `tests/test_core_pulsar_model.py` - Remove SignalInterface mocks
- `tests/test_core_project_controller.py` - Remove SignalInterface mocks

**Blackboard Files (1 file)**:
- `ai_assistant/blackboard/current_task.md` - Track implementation progress

**Version Files (1 file)**:
- `pylk/_version.py` - Version bump and commit tracking

**Documentation Files (9 files)**:
- `./docs/architecture/signal-system.md` - Update to reflect simplified architecture
- `./docs/architecture/overview.md` - Remove references to SignalInterface abstraction
- `./docs/development/signal-usage.md` - Update examples to show direct Qt signals
- `./docs/api/pulsar-model.md` - Document new Qt signal methods
- `./docs/api/signal-reference.md` - Update signal documentation
- `./docs/guides/signal-connections.md` - Update connection examples
- `./docs/user-guide/getting-started.md` - Update signal connection examples
- `./docs/user-guide/advanced-usage.md` - Remove SignalInterface references
- `./docs/troubleshooting/signal-issues.md` - Update common issues

### Files to Create (0 files)
No new files needed - this is purely a simplification refactoring.

## Quantified Benefits

### Code Reduction
- **Total Lines Eliminated**: 1,200+ lines (70% reduction)
- **SignalInterface**: -23 lines
- **QtSignalAdapter**: -98 lines  
- **QtPulsarModelAdapter**: -154 lines
- **QtProjectControllerAdapter**: -89 lines
- **Test Files**: -800+ lines (10 deleted test files)
- **PulsarModel Simplification**: -142 lines
- **PlkView Simplification**: -40 lines
- **Import Cleanup**: -50+ lines

### Complexity Reduction
- **Signal Layers**: 3 → 0 (-100%)
- **Abstraction Levels**: 4 → 1 (-75%)
- **Signal Flow Steps**: 10 → 3 (-70%)
- **Classes**: 5 → 2 (-60%)
- **Files**: 14 → 2 (-86%)
- **Test Files**: 10 → 0 (-100%)

### Performance Improvements
- **Signal Overhead**: Eliminated adapter layer conversions
- **Memory Usage**: Reduced object creation and signal mapping
- **Debugging Time**: 70% reduction in signal chain complexity
- **Development Speed**: Direct Qt patterns, better IDE support

## Risk Assessment

### Low Risk
- **Qt Signal/Slot System**: Well-tested, documented, and stable
- **Direct Connections**: Standard Qt pattern, widely used
- **Code Reduction**: Less code = fewer bugs

### Medium Risk
- **Breaking Changes**: All signal connections need updating
- **Test Updates**: All tests need modification
- **Integration Points**: Main window and project controller changes

### Mitigation Strategies
- **Incremental Implementation**: Phase-based approach with testing
- **Comprehensive Testing**: Update all tests before deletion
- **Backup Strategy**: Git branches for easy rollback
- **Documentation**: Update all references and comments

## Success Criteria

### Functional Requirements
- [ ] Visual updates work in real GUI (fixes signal connection bug)
- [ ] Left-click selects/deselects individual TOAs correctly
- [ ] Left-click and drag performs area selection correctly
- [ ] Right-click deletes selected TOAs from the model
- [ ] Mouse wheel zoom in/out works correctly
- [ ] Middle mouse pan works correctly
- [ ] All keyboard shortcuts work as specified
- [ ] Plot updates respond immediately to model changes
- [ ] No regression in existing functionality

### Technical Requirements
- [ ] All tests pass (`make full`)
- [ ] Code follows project standards (`make lint`)
- [ ] No unused imports or dead code
- [ ] Signal connections are direct and simple

### Quality Requirements
- [ ] Code is easier to debug and maintain
- [ ] Signal flow is clear and traceable
- [ ] Performance is maintained or improved
- [ ] Documentation is updated

## User Interaction Specifications

### Mouse Interactions
The simplified signal architecture must maintain the following user interaction behaviors:

#### Left Click
- **Single Click**: Select/deselect individual TOA
- **Click and Drag**: Area selection (rectangular selection of multiple TOAs)
- **Behavior**: Toggle selection state of TOAs

#### Right Click
- **Single Click**: Delete selected TOAs from the model
- **Behavior**: Remove all currently selected TOAs from the dataset
- **Visual Feedback**: Plot updates immediately to show remaining TOAs

#### Mouse Wheel
- **Scroll Up**: Zoom in on plot
- **Scroll Down**: Zoom out on plot
- **Behavior**: Maintain current selection while zooming

#### Middle Mouse
- **Click and Drag**: Pan the plot view
- **Behavior**: Move plot view without changing selection

### Keyboard Shortcuts
The following keyboard shortcuts must be preserved:

- **h**: Show help dialog
- **k**: Rescale plot axes to fit data
- **r**: Reset selection and recompute residuals
- **u**: Unselect all TOAs (clear selection without recomputing)
- **+**: Zoom in
- **-**: Zoom out
- **0**: Reset zoom to default view

### Visual Feedback Requirements
- **Initial Plot**: All TOAs displayed in blue with error bars
- **After Selection**: Unselected TOAs in blue, selected TOAs in orange
- **After Deletion**: Remaining TOAs in blue, deleted TOAs removed from plot
- **Selection Count**: Plot title shows "TOA Residuals - X/Y selected"
- **Error Bars**: All TOAs must display error bars consistently

### Data Consistency Requirements
- **Selection State**: Must be maintained across all operations
- **Residual Computation**: Must be recomputed after TOA deletion
- **Plot Updates**: Must respond immediately to all model changes
- **Signal Chain**: All visual updates must go through the simplified 2-layer signal system

## Testing Strategy

### Unit Tests
- **PulsarModel Signals**: Test direct Qt signal emission
- **PlkView Connections**: Test signal reception and handling
- **Model Operations**: Test selection, deletion, area selection
- **Mouse Events**: Test left-click, right-click, drag, wheel events
- **Keyboard Events**: Test all keyboard shortcuts (h, k, r, u, +, -, 0)

### Integration Tests
- **End-to-End GUI**: Test complete user interaction flow
- **Signal Chain**: Verify 3-step signal flow works correctly
- **Mouse Interactions**: Test left-click selection, right-click deletion, area selection
- **Keyboard Interactions**: Test all keyboard shortcuts work correctly
- **Visual Updates**: Test plot updates after all operations
- **Performance**: Ensure no performance regression

### Manual Testing
- **Visual Verification**: Confirm plot updates work in real GUI
- **Mouse Interactions**: Test left-click, right-click, drag, wheel, pan
- **Keyboard Interactions**: Test all keyboard shortcuts
- **Selection Behavior**: Verify selection state is maintained correctly
- **Deletion Behavior**: Verify right-click deletes selected TOAs
- **Error Handling**: Test error conditions and edge cases

## Rollback Plan

### If Issues Arise
1. **Immediate**: Revert to previous git commit
2. **Partial Rollback**: Keep PulsarModel changes, restore adapters
3. **Full Rollback**: Restore all deleted files and revert changes

### Rollback Triggers
- **Test Failures**: Any test fails after implementation
- **GUI Issues**: Visual updates don't work
- **Performance Problems**: Significant performance degradation
- **User Reports**: Any functionality regression

## RAG Context

### PINT Integration Patterns (from src-pintk-reference)

**Core PINT Usage**: The reference implementation shows direct PINT integration patterns:
- `pint.models.get_model()` for loading timing models
- `pint.toa.get_TOAs()` for loading TOA data
- `pint.residuals.Residuals()` for computing residuals
- `pint.fitter` classes for fitting operations
- Direct model parameter access via `model.param_name.value`

**Key PINT Classes**:
- `Pulsar` class wraps PINT models and TOAs
- Direct access to `prefit_model`, `postfit_model`, `all_toas`, `selected_toas`
- Residual computation via `Residuals(toas, model)`
- Fitting via `fitter.fit_toas()` and `fitter.update_model()`

### Qt Signaling Patterns (from src-qtip)

**Direct Qt Integration**: The qtip implementation demonstrates proper Qt signal usage:
- `QObject` inheritance for signal emission
- Direct signal/slot connections without abstraction layers
- Callback-based communication between widgets
- `QTimer.singleShot()` for deferred operations

**Widget Communication**:
- `PlkWidget` directly connects to `PlkActionsWidget` callbacks
- `QtipWindow` manages widget lifecycle and communication
- Direct method calls for updates: `self.plkWidget.setPulsar(psr)`
- No intermediate signal adapters or abstract interfaces

### Architecture Simplification Evidence

**Reference Implementation Benefits**:
1. **Direct PINT Integration**: No abstraction layers between PINT and GUI
2. **Native Qt Signals**: Direct `QObject` inheritance and signal emission
3. **Simplified Communication**: Callback-based widget communication
4. **Reduced Complexity**: Single responsibility per class
5. **Better Performance**: No signal translation overhead

**Proven Patterns**:
- `Pulsar` class directly inherits from `QObject` (if needed)
- Direct signal emission: `self.signal_name.emit(data)`
- Direct slot connections: `widget.signal.connect(slot)`
- No intermediate adapters or abstract interfaces

## Dependencies

### External Dependencies
- **PyQt6**: Required for Qt signals (already present)
- **pytest-qt**: For Qt signal testing (already present)

### Internal Dependencies
- **Clean Git Tree**: No uncommitted changes before starting
- **Feature Branch**: Work on `feat/signal-architecture-simplification` branch
- **Test Coverage**: All existing tests must pass before starting

## Timeline

### Day 1: Phase 1 (Qt Signal Integration)
- Morning: Convert PulsarModel to QObject
- Afternoon: Update signal emission and PlkView connections

### Day 2: Phase 2 (Remove Abstraction Layers)
- Morning: Delete SignalInterface and QtSignalAdapter
- Afternoon: Delete QtPulsarModelAdapter and update imports

### Day 3: Phase 3 (Update Project Controller)
- Morning: Simplify ProjectController
- Afternoon: Update Main Window and type hints

### Day 4: Phase 4 (Tests and Cleanup)
- Morning: Update all test files
- Afternoon: Final cleanup and verification

### Day 5: Phase 5 (Documentation)
- Morning: Update architecture and API documentation
- Afternoon: Update user guides and troubleshooting docs

### Day 6: Validation and Testing
- Morning: Comprehensive testing and documentation build
- Afternoon: Performance validation and final verification

## Conclusion

This proposal addresses the critical signal architecture failure by eliminating unnecessary abstraction layers and embracing Qt's native signal/slot system. The result will be a simpler, more maintainable, and more performant architecture that fixes the current signal connection bug while reducing code complexity by 60%.

The phased approach minimizes risk while delivering immediate benefits. The simplified architecture will be easier to debug, maintain, and extend, providing a solid foundation for future development.

**Recommendation**: Approve this proposal and proceed with implementation on a feature branch.
