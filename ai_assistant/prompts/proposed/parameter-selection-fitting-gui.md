# Feature Prompt: Parameter Selection and Fitting GUI Elements

**Date**: 2025-01-27 (Revised)  
**Proposal Type**: Feature Implementation  
**Priority**: High  
**Estimated Effort**: 1-2 weeks  

## Executive Summary

Implement GUI elements for parameter selection and fitting workflow in pylk, focusing solely on the user interface components without implementing the actual fitting logic. This will provide the foundation for users to interact with model parameters and initiate fitting operations, with all actions logged for testing purposes. The implementation follows pylk's dual architecture (core/gui separation) and uses PyQt6 signals throughout.

## Problem Statement

Currently, pylk has interactive plotting capabilities but lacks the essential parameter selection and fitting interface that users expect from a pulsar timing analysis tool. Users need to be able to:

1. **Select which parameters to fit** (like F0, F1, RA, DEC, etc.)
2. **Choose fitting options** (fitter type, subtract mean, random models)
3. **Initiate fitting operations** with visual feedback
4. **View fitting results** and statistics

Without these GUI elements, pylk remains a "plot viewer" rather than a functional analysis tool.

## Current State Analysis

**Existing Capabilities:**
- ✅ Interactive TOA selection and manipulation
- ✅ Plot navigation and zoom/pan functionality  
- ✅ Basic matplotlib integration with error bars
- ✅ File loading for PAR/TIM files
- ✅ Clean Qt6 architecture with core/gui separation

**Missing Components:**
- ❌ Parameter selection checkboxes/widgets
- ❌ Fitting control buttons and options
- ❌ Fitter selection dropdown
- ❌ Fitting options (subtract mean, random models)
- ❌ Fit statistics display
- ❌ Pre-fit vs post-fit residual switching

## Proposed Solution

### Core GUI Components

Based on analysis of `src-pintk-reference/plk.py` and `src-qtip/plk.py`, implement these Qt6 widgets:

#### 1. Parameter Selection Widget (`PlkFitBoxesWidget`)
- **Purpose**: Allow users to select which model parameters to fit
- **Implementation**: Qt6 equivalent of `PlkFitBoxesWidget` from pintk
- **Features**:
  - Hierarchical checkboxes organized by model components (Spindown, Astrometry, etc.)
  - Component-level toggle (show/hide all parameters in component)
  - Individual parameter checkboxes with parameter names
  - Real-time parameter state updates

#### 2. Fitting Controls Widget (`PlkActionsWidget`) 
- **Purpose**: Provide buttons and controls for fitting operations
- **Implementation**: Qt6 equivalent of `PlkActionsWidget` from pintk
- **Features**:
  - "Fit" button (primary action)
  - "Re-fit" button (after initial fit)
  - "Revert" button (undo last fit)
  - "Reset" button (reset to original state)
  - Button state management based on fitting status

#### 3. Fitting Options Widget (`PlkFittingOptionsWidget`)
- **Purpose**: Configure fitting behavior and options
- **Implementation**: New widget combining options from pintk
- **Features**:
  - Fitter selection dropdown (GLSFitter, WLSFitter, etc.)
  - "Subtract Mean" checkbox
  - "Random Models" checkbox
  - Log level selection
  - Fitting iteration count input

#### 4. Fit Statistics Display (`PlkFitStatsWidget`)
- **Purpose**: Show fitting results and statistics
- **Implementation**: New widget for displaying fit information
- **Features**:
  - Pre-fit vs post-fit residual switching
  - Chi-squared, RMS, and DOF display
  - Parameter change summary
  - Fit status indicators

### Integration Points

#### Right Dock Panel Enhancement
- **Current**: Placeholder "Inspector panel placeholder"
- **Enhancement**: Replace with tabbed widget containing:
  - **Parameters Tab**: Parameter selection checkboxes
  - **Fitting Tab**: Fitting controls and options
  - **Results Tab**: Fit statistics and results

#### Menu Integration
- **File Menu**: Add "Write Par" and "Write Tim" actions
- **Edit Menu**: Add "Reset Model" and "Revert Fit" actions
- **View Menu**: Add "Show/Hide Fitting Panel" action

#### Status Bar Integration
- **Current**: Shows basic project info
- **Enhancement**: Add fitting status (e.g., "Ready to fit", "Fitting...", "Fit complete")

## File Specifications

### Files to Modify

1. **`pylk/gui/qt/widgets/plk_view.py`**
   - Add parameter selection and fitting signal connections
   - Integrate with new fitting widgets

2. **`pylk/main_window.py`**
   - Replace right dock placeholder with fitting panel
   - Add fitting-related menu actions
   - Connect fitting signals to status updates

3. **`pylk/core/controllers/project.py`**
   - Add placeholder methods for fitting operations
   - Add signals for fitting state changes

4. **`pylk/gui/qt/widgets/__init__.py`**
   - Export new fitting widgets:
     ```python
     from .parameter_selection_widget import PlkFitBoxesWidget, PlkParameterGroupWidget
     from .fitting_controls_widget import PlkActionsWidget, PlkFittingOptionsWidget
     from .fit_stats_widget import PlkFitStatsWidget, PlkResidualSwitchWidget
     from .fitting_panel import PlkFittingPanel
     ```

### Files to Create

1. **`pylk/gui/qt/widgets/parameter_selection_widget.py`**
   - `PlkFitBoxesWidget` - Parameter selection checkboxes (Qt6 equivalent of pintk)
   - `PlkParameterGroupWidget` - Component-level parameter groups

2. **`pylk/gui/qt/widgets/fitting_controls_widget.py`**
   - `PlkActionsWidget` - Fitting action buttons (Qt6 equivalent of qtip)
   - `PlkFittingOptionsWidget` - Fitting configuration options

3. **`pylk/gui/qt/widgets/fit_stats_widget.py`**
   - `PlkFitStatsWidget` - Fit statistics display
   - `PlkResidualSwitchWidget` - Pre-fit vs post-fit switching

4. **`pylk/gui/qt/widgets/fitting_panel.py`**
   - `PlkFittingPanel` - Main container widget with QTabWidget
   - Integration of all fitting-related widgets

5. **`pylk/core/models/pulsar.py`**
   - Add placeholder methods for fitting operations
   - Add signals for parameter and fitting state changes

## RAG Context Requirements

**PINT Integration Context Needed**:
- **Parameter Discovery**: How to enumerate model parameters from PINT models
- **Component Organization**: How PINT organizes parameters into components (Spindown, Astrometry, etc.)
- **Fitter Selection**: Available PINT fitters and their requirements
- **Parameter State Management**: How PINT handles parameter frozen/unfrozen states

**Note**: RAG context will be obtained during implementation to ensure proper PINT integration patterns.

## Implementation Approach

### Milestone 1: Parameter Selection Widget (3-4 days)
**Goal**: Implement parameter selection checkboxes and component organization

**Technical Implementation**:
- Use `QCheckBox` widgets in `QGridLayout` for parameter organization
- Implement component-level `QGroupBox` widgets for grouping
- Use `QScrollArea` for handling large parameter lists
- Connect to existing `PulsarModel.modelChanged` signal for parameter updates

**Deliverables**:
- `PlkFitBoxesWidget` with hierarchical parameter organization
- Component-level toggle functionality using `QGroupBox`
- Individual parameter checkbox management with `QCheckBox`
- Debug logging for parameter selection changes
- Integration with existing PyQt6 signal system

**Success Criteria**:
- Widget displays model parameters organized by component
- Checkboxes can be toggled and state is maintained
- Debug messages logged when parameters are selected/deselected
- Widget integrates cleanly with right dock panel
- Proper PyQt6 signal connections established

**PAUSE**: Milestone complete. Run `make fast` to verify, then continue.

### Milestone 2: Fitting Controls and Options (3-4 days)
**Goal**: Implement fitting action buttons and configuration options

**Technical Implementation**:
- Use `QPushButton` widgets for action buttons in `QHBoxLayout`
- Implement `QComboBox` for fitter selection
- Use `QCheckBox` widgets for fitting options
- Connect to `ProjectController` signals for state management
- Use `QButtonGroup` for mutually exclusive options

**Deliverables**:
- `PlkActionsWidget` with Fit/Re-fit/Revert/Reset buttons
- `PlkFittingOptionsWidget` with fitter selection and options
- Button state management based on fitting status
- Debug logging for all button actions
- PyQt6 signal connections for state updates

**Success Criteria**:
- All fitting buttons are present and clickable
- Fitter dropdown populated with available fitters
- Options checkboxes functional
- Debug messages logged for all interactions
- Button states update appropriately
- Proper signal/slot connections established

**PAUSE**: Milestone complete. Run `make fast` to verify, then continue.

### Milestone 3: Fit Statistics Display and Integration (2-3 days)
**Goal**: Implement fit statistics display and integrate all widgets

**Technical Implementation**:
- Use `QTabWidget` for main container with separate tabs
- Implement `QLabel` widgets for statistics display
- Use `QRadioButton` for pre-fit vs post-fit switching
- Connect to existing `PulsarModel.residualsChanged` signal
- Replace right dock placeholder with `QTabWidget`

**Deliverables**:
- `PlkFitStatsWidget` for displaying fit information
- `PlkFittingPanel` as main container with `QTabWidget`
- Integration with main window right dock
- Menu actions for fitting operations
- PyQt6 signal integration for real-time updates

**Success Criteria**:
- Fit statistics widget displays placeholder information
- Tabbed interface organizes all fitting widgets
- Right dock shows fitting panel instead of placeholder
- Menu actions are present and functional
- All widgets work together cohesively
- Proper signal connections for data updates

**PAUSE**: Milestone complete. Run `make fast` to verify, then continue.

### Milestone 4: Signal Integration and Testing (1-2 days)
**Goal**: Connect all widgets with signals and ensure proper integration

**Technical Implementation**:
- Use PyQt6 `pyqtSignal` and `pyqtSlot` decorators
- Connect to existing `PulsarModel` signals (`modelChanged`, `residualsChanged`, `selectionChanged`)
- Implement new signals in `ProjectController` for fitting operations
- Use `QStatusBar` for status updates
- Implement comprehensive error handling

**Deliverables**:
- Signal connections between widgets and main window
- Status bar updates for fitting operations
- Comprehensive debug logging throughout
- Basic integration testing
- Error handling and graceful degradation

**Success Criteria**:
- All widgets communicate properly via PyQt6 signals
- Status bar shows fitting-related information
- Debug logging provides clear trace of all operations
- No crashes or UI freezes during interaction
- Ready for actual fitting logic implementation
- Proper error handling for edge cases

**PAUSE**: Milestone complete. Run `make fast` to verify, then continue.

## Debug and Testing Strategy

### Debug Logging Requirements
Every GUI interaction must produce debug output:

```python
# Parameter selection
logger.debug(f"Parameter {param_name} {'selected' if selected else 'deselected'}")

# Button clicks  
logger.debug(f"Fit button clicked - selected parameters: {selected_params}")

# Fitting options
logger.debug(f"Fitter changed to: {fitter_name}")
logger.debug(f"Subtract mean {'enabled' if enabled else 'disabled'}")

# Widget state changes
logger.debug(f"Fitting panel {'shown' if visible else 'hidden'}")
```

### Testing Approach
1. **Manual Testing**: Click all buttons, toggle all checkboxes, verify debug output
2. **Integration Testing**: Ensure widgets work together without conflicts
3. **State Management**: Verify button states update correctly
4. **Signal Testing**: Confirm all signals are emitted and received properly

## Success Criteria

### Functional Requirements
- [ ] Users can select/deselect model parameters via checkboxes
- [ ] Users can choose fitting options (fitter, subtract mean, etc.)
- [ ] Users can initiate fitting operations via buttons
- [ ] All interactions produce appropriate debug output
- [ ] Widget states update correctly based on user actions
- [ ] Integration with main window is seamless

### Technical Requirements
- [ ] All widgets follow Qt6 best practices
- [ ] Signal/slot architecture is properly implemented
- [ ] Code follows pylk's MVC pattern
- [ ] No memory leaks or UI freezes
- [ ] Debug logging is comprehensive and useful
- [ ] Widgets are reusable and well-documented

### User Experience Requirements
- [ ] Interface is intuitive and matches pintk patterns
- [ ] Widgets are properly sized and organized
- [ ] Visual feedback is clear and immediate
- [ ] Error states are handled gracefully
- [ ] Performance is responsive during interaction

## Future Integration Notes

This GUI implementation is designed to be a foundation for actual fitting logic. The placeholder methods and signals will make it easy to:

1. **Add PINT Integration**: Replace debug logging with actual PINT fitting calls
2. **Implement Real Statistics**: Replace placeholder displays with actual fit results
3. **Add Advanced Features**: Extend widgets with additional functionality
4. **Support Multiple Models**: Handle different pulsar timing models

## Signal Architecture Integration

### Existing Signals to Leverage
- `PulsarModel.modelChanged` - When model parameters change
- `PulsarModel.residualsChanged` - When residuals are updated
- `PulsarModel.selectionChanged` - When TOA selection changes
- `PulsarModel.toasChanged` - When TOA data changes
- `ProjectController.projectLoaded` - When project is loaded
- `ProjectController.projectClosed` - When project is closed

### New Signals to Add
- `ProjectController.fittingStarted` - When fitting begins
- `ProjectController.fittingCompleted` - When fitting finishes
- `ProjectController.parameterChanged` - When parameter selection changes
- `ProjectController.fitterChanged` - When fitter selection changes

### Signal Connection Patterns
```python
# Example signal connections for fitting widgets
# Connect to existing PulsarModel signals
self._model.modelChanged.connect(self._on_model_changed)
self._model.residualsChanged.connect(self._on_residuals_changed)
self._model.selectionChanged.connect(self._on_selection_changed)
self._model.toasChanged.connect(self._on_toas_changed)

# Connect to ProjectController signals
self._project_controller.projectLoaded.connect(self._on_project_loaded)
self._project_controller.projectClosed.connect(self._on_project_closed)

# New signals to be added to ProjectController
self._project_controller.fittingStarted.connect(self._on_fitting_started)
self._project_controller.fittingCompleted.connect(self._on_fitting_completed)
self._project_controller.parameterChanged.connect(self._on_parameter_changed)
self._project_controller.fitterChanged.connect(self._on_fitter_changed)
```

## Constraints and Considerations

### Architecture Constraints
- Must follow pylk's dual architecture (core/gui separation)
- Use PyQt6 signals (`pyqtSignal`) throughout, not qtpy
- No PINT integration in GUI widgets (use core adapters)
- Maintain compatibility with existing `PulsarModel` and `ProjectController`
- Follow existing signal/slot patterns

### Performance Constraints
- Widget updates must be responsive (< 100ms)
- No blocking operations in UI thread
- Efficient signal handling to avoid cascading updates
- Memory usage should remain reasonable
- Use `QScrollArea` for large parameter lists

### Testing Constraints
- All functionality must be testable without PINT
- Debug logging must be sufficient for testing
- Widgets must work with mock data
- Integration tests must not require real PAR/TIM files
- Use existing mock data system

## Technical Implementation Details

### Qt6 Widget Patterns
Based on analysis of `src-qtip/plk.py` and `src-pintk-reference/plk.py`:

**Parameter Selection Widget**:
```python
# Qt6 equivalent of pintk's PlkFitBoxesWidget
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QGroupBox, QCheckBox, QScrollArea
from PyQt6.QtCore import pyqtSignal

class PlkFitBoxesWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._layout = QVBoxLayout()
        self._scroll_area = QScrollArea()
        self._component_groups = {}  # QGroupBox for each component
        self._parameter_checkboxes = {}  # QCheckBox for each parameter
        self._model = None
        
        # Signals
        self.parameterChanged = pyqtSignal(str, bool)  # param_name, is_checked
        
        self._setup_ui()
    
    def _setup_ui(self):
        """Set up the UI with scrollable parameter selection"""
        self._scroll_area.setWidgetResizable(True)
        self._scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self._layout.addWidget(self._scroll_area)
        self.setLayout(self._layout)
```

**Fitting Controls Widget**:
```python
# Qt6 equivalent of qtip's PlkActionsWidget  
from PyQt6.QtWidgets import QWidget, QHBoxLayout, QPushButton, QComboBox, QCheckBox
from PyQt6.QtCore import pyqtSignal

class PlkActionsWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._layout = QHBoxLayout()
        self._fit_button = QPushButton("Fit")
        self._refit_button = QPushButton("Re-fit")
        self._revert_button = QPushButton("Revert")
        self._reset_button = QPushButton("Reset")
        
        # Signals
        self.fitRequested = pyqtSignal()
        self.refitRequested = pyqtSignal()
        self.revertRequested = pyqtSignal()
        self.resetRequested = pyqtSignal()
        
        self._setup_ui()
    
    def _setup_ui(self):
        """Set up the UI with fitting action buttons"""
        self._layout.addWidget(self._fit_button)
        self._layout.addWidget(self._refit_button)
        self._layout.addWidget(self._revert_button)
        self._layout.addWidget(self._reset_button)
        self._layout.addStretch()
        self.setLayout(self._layout)
        
        # Connect signals
        self._fit_button.clicked.connect(self.fitRequested.emit)
        self._refit_button.clicked.connect(self.refitRequested.emit)
        self._revert_button.clicked.connect(self.revertRequested.emit)
        self._reset_button.clicked.connect(self.resetRequested.emit)
```

**Tabbed Container**:
```python
# Main container widget
from PyQt6.QtWidgets import QWidget, QTabWidget, QVBoxLayout
from PyQt6.QtCore import pyqtSignal

class PlkFittingPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._tab_widget = QTabWidget()
        self._parameter_widget = None
        self._controls_widget = None
        self._stats_widget = None
        
        # Signals
        self.parameterChanged = pyqtSignal(str, bool)
        self.fitRequested = pyqtSignal()
        self.refitRequested = pyqtSignal()
        self.revertRequested = pyqtSignal()
        self.resetRequested = pyqtSignal()
        
        self._setup_ui()
    
    def _setup_ui(self):
        """Set up the tabbed interface"""
        layout = QVBoxLayout()
        layout.addWidget(self._tab_widget)
        self.setLayout(layout)
        
        # Add tabs (widgets will be created when model is loaded)
        self._tab_widget.addTab(QLabel("No model loaded"), "Parameters")
        self._tab_widget.addTab(QLabel("No model loaded"), "Fitting")
        self._tab_widget.addTab(QLabel("No model loaded"), "Results")
```

### PINT Integration Patterns
Based on analysis of `src-pintk-reference/plk.py` and current pylk implementation:

```python
# Parameter enumeration patterns
comps = model.components.keys()
fitparams = [p for p in model.params if not getattr(model, p).frozen]

# Component-specific parameter filtering
for comp in comps:
    showpars = [
        p for p in model.components[comp].params
        if (
            p not in pulsar.nofitboxpars
            and model[p].quantity is not None
            and p in model.fittable_params
            and not isinstance(model[p], funcParameter)
        )
    ]

# Parameter state checking
is_frozen = getattr(model, param).frozen
is_fittable = param in model.fittable_params
has_value = model[param].quantity is not None
```

**Key PINT Methods**:
- `model.components.keys()` - Get component list
- `model.params` - Get all parameters
- `model.fittable_params` - Get fittable parameters
- `getattr(model, param).frozen` - Check if parameter is frozen
- `model[param].quantity` - Get parameter value

## Dependencies

### Internal Dependencies
- `pylk/gui/qt/widgets/plk_view.py` - For plot integration
- `pylk/core/models/pulsar.py` - For parameter information and signals
- `pylk/core/controllers/project.py` - For project state management
- `pylk/gui/qt/widgets/main_window.py` - For dock system integration
- Existing mock data system for testing

### External Dependencies
- PyQt6 for all GUI components (`QWidget`, `QCheckBox`, `QPushButton`, etc.)
- Existing matplotlib integration for plot updates
- Pylk's logging system for debug output
- PINT (optional) for parameter discovery during implementation

## Risk Assessment

### Low Risk
- Basic Qt6 widget implementation
- Signal/slot integration
- UI layout and organization

### Medium Risk
- Complex parameter organization logic
- State management across multiple widgets
- Integration with existing codebase

### Mitigation Strategies
- Start with simple widgets and add complexity gradually
- Use debug logging extensively for troubleshooting
- Implement comprehensive testing at each milestone
- Follow existing code patterns and conventions

## Implementation Notes

### Key Architectural Decisions
1. **PyQt6 Signals**: Use `pyqtSignal` and `pyqtSlot` throughout, not qtpy
2. **Component Organization**: Follow pintk's component-based parameter grouping
3. **Tabbed Interface**: Use `QTabWidget` for clean organization of fitting widgets
4. **Signal Integration**: Leverage existing `PulsarModel` signals for data updates
5. **Mock Data**: Use existing mock data system for testing without PINT

### Reference Implementation Patterns
- **Parameter Selection**: Based on `src-pintk-reference/plk.py` PlkFitBoxesWidget
- **Fitting Controls**: Based on `src-qtip/plk.py` PlkActionsWidget  
- **Qt6 Migration**: Convert Qt5 patterns to PyQt6 equivalents
- **Signal Architecture**: Follow existing pylk signal patterns

### Testing Strategy
- **Unit Tests**: Test individual widgets with mock data
- **Integration Tests**: Test signal connections and widget interactions
- **UI Tests**: Test complete fitting panel integration
- **Debug Logging**: Comprehensive logging for all user interactions

---

## Amendment: Layout Redesign

**IMPORTANT**: After initial implementation, a layout amendment was created to address critical UI/UX issues. See `parameter-selection-fitting-gui-layout-amendment.md` for details on the redesigned layout that:

- Places parameter panel on the left side (not overlapping matplotlib)
- Creates horizontal fitting options bar above the canvas
- Positions results panel below the canvas
- Moves log level dropdown to status bar
- Eliminates tabbed interface in favor of integrated panels

The amendment adds **Milestone 5: Layout Redesign and Integration** to address these layout improvements.

---

**Note**: This proposal focuses exclusively on GUI implementation. Actual fitting logic, PINT integration, and real statistics calculation will be implemented in future features. The current goal is to create a solid, testable foundation for the fitting workflow that matches the functionality of the pintk reference implementation.
