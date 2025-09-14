# Pylk Application Design - Comprehensive Outline

**Last Updated**: 2025-09-14  
**Status**: Current Implementation Documentation  
**Purpose**: Complete design reference for developers starting work on Pylk

---

## Table of Contents

1. [Application Overview](#application-overview)
2. [Architecture Principles](#architecture-principles)
3. [Directory Structure](#directory-structure)
4. [Class Architecture](#class-architecture)
5. [Qt Signal System](#qt-signal-system)
6. [Data Flow](#data-flow)
7. [User Interaction Patterns](#user-interaction-patterns)
8. [Development Guidelines](#development-guidelines)

---

## Application Overview

Pylk is a pulsar timing analysis GUI application built with PyQt6 and PINT. It provides an intuitive interface for loading, visualizing, and analyzing pulsar timing data through PAR and TIM files.

### Key Features
- **File Loading**: Load PAR/TIM files via GUI or command line
- **Data Visualization**: Interactive plots of timing residuals
- **TOA Management**: Select, delete, and manipulate Time of Arrival data
- **Fitting Workflow**: Parameter selection and timing model fitting
- **Mock Data**: Built-in test pulsar for development and testing

### Technology Stack
- **GUI Framework**: PyQt6 (Qt6)
- **Timing Engine**: PINT (Pulsar INterferometry Timing)
- **Plotting**: Matplotlib (via PyQt6 integration)
- **Testing**: pytest with Qt testing support
- **Architecture**: MVC pattern with Qt signals/slots

---

## Architecture Principles

### 1. Clean Architecture
- **Core Layer**: GUI-agnostic business logic and data models
- **GUI Layer**: Qt-specific user interface components
- **Separation**: Clear boundaries between core logic and GUI concerns

### 2. Qt Signal/Slot Pattern
- **Communication**: All inter-component communication via Qt signals
- **Decoupling**: Loose coupling between components
- **Reactivity**: Automatic UI updates based on model changes

### 3. MVC Pattern
- **Model**: PulsarModel (data and business logic)
- **View**: PlkView, MainWindow, and other GUI widgets
- **Controller**: ProjectController (coordination and state management)

---

## Directory Structure

```
pylk/
├── app.py                          # Application entry point
├── __main__.py                     # Module execution entry
├── _version.py                     # Version information
├── core/                           # GUI-agnostic core logic
│   ├── controllers/
│   │   └── project.py              # ProjectController
│   ├── models/
│   │   └── pulsar.py               # PulsarModel
│   ├── interfaces/                 # Abstract interfaces
│   ├── mocks/                      # Mock data for testing
│   └── widgets/
│       └── central_placeholder.py  # Empty state widget
├── gui/                            # GUI-specific code
│   ├── factory.py                  # GUI factory
│   └── qt/                         # Qt6 implementation
│       └── widgets/
│           ├── main_window.py      # MainWindow
│           ├── plk_view.py         # PlkView (main plot)
│           ├── fitting_panel.py    # Fitting controls container
│           ├── parameter_selection_widget.py
│           ├── fitting_controls_widget.py
│           └── fit_stats_widget.py
└── tests/                          # Test suite
    └── test_command_line_file_loading.py
```

---

## Class Architecture

### Core Layer Classes

#### PulsarModel (QObject)
**Location**: `pylk/core/models/pulsar.py`  
**Purpose**: Core data model for pulsar timing data

**Key Properties**:
- `model`: PINT timing model
- `toas`: PINT TOAs object
- `residuals`: PINT residuals object
- `par_path`: Path to PAR file
- `tim_path`: Path to TIM file
- `is_loaded`: Boolean indicating if data is loaded

**Key Methods**:
- `load(par_path, tim_path, fitter, ephem)`: Load PAR/TIM files
- `get_data()`: Get current data dictionary
- `toggle_selection(index)`: Toggle TOA selection
- `select_area(x1, y1, x2, y2)`: Select TOAs in area
- `delete_selected_toas()`: Delete selected TOAs
- `clear_selection()`: Clear all selections

**Qt Signals**:
- `selectionChanged(np.ndarray)`: TOA selection changed
- `residualsChanged(dict)`: Residuals data changed
- `modelChanged()`: Model parameters changed
- `toasChanged()`: TOA data changed

#### ProjectController (QObject)
**Location**: `pylk/core/controllers/project.py`  
**Purpose**: Project lifecycle and coordination

**Key Properties**:
- `model`: Current PulsarModel instance
- `is_active`: Boolean indicating if controller is active
- `is_project_open`: Boolean indicating if project is open

**Key Methods**:
- `open_project(par_path, tim_path, fitter, ephem)`: Open project
- `close_project()`: Close current project
- `open_mock_project()`: Open mock project for testing
- `get_state()`: Get current controller state

**Qt Signals**:
- `projectLoaded(object)`: Project loaded (PulsarModel)
- `projectClosed()`: Project closed
- `fitStarted()`: Fitting operation started
- `fitCompleted(dict)`: Fitting completed with results
- `fitFailed(str)`: Fitting failed with error
- `fitProgress(str)`: Fitting progress updates
- `parametersChanged(dict)`: Parameter changes
- `statisticsUpdated(dict)`: Fit statistics updated

### GUI Layer Classes

#### MainWindow (QMainWindow)
**Location**: `pylk/gui/qt/widgets/main_window.py`  
**Purpose**: Main application window and coordination

**Key Properties**:
- `_project_controller`: ProjectController instance
- `_par_path`: Current PAR file path
- `_tim_path`: Current TIM file path
- `_testpulsar`: Boolean for test pulsar mode

**Key Methods**:
- `_init_ui()`: Initialize user interface
- `_create_actions()`: Create menu and toolbar actions
- `_create_menus()`: Create application menus
- `_create_toolbars()`: Create toolbars
- `_load_files_on_startup(parfile, timfile)`: Load files on startup
- `_load_mock_project()`: Load mock project
- `_connect_controller_signals()`: Connect controller signals

**Signal Handlers**:
- `_on_project_loaded(model)`: Handle project loaded
- `_on_project_closed()`: Handle project closed
- `_on_fit_started()`: Handle fit started
- `_on_fit_completed(results)`: Handle fit completed
- `_on_fit_failed(error)`: Handle fit failed

#### PlkView (QWidget)
**Location**: `pylk/gui/qt/widgets/plk_view.py`  
**Purpose**: Main plotting view for pulsar data

**Key Properties**:
- `_model`: PulsarModel instance
- `_figure`: Matplotlib figure
- `_canvas`: Matplotlib canvas
- `_ax`: Matplotlib axes
- `_selected_mask`: Boolean array of selected TOAs

**Key Methods**:
- `set_model(model)`: Set the pulsar model
- `_plot_current_residuals(keepAxes=False)`: Plot residuals
- `_update_plot_with_selection(selected_mask, residuals)`: Update plot with selection
- `_on_selection_changed(selected_mask)`: Handle selection changes
- `_on_residuals_changed(payload)`: Handle residuals changes
- `_on_click(event)`: Handle mouse click events
- `_on_release(event)`: Handle mouse release events
- `_on_motion(event)`: Handle mouse motion events
- `_on_key_press(event)`: Handle keyboard events

**Event Handlers**:
- `canvasPressEvent(event)`: Mouse press on canvas
- `canvasReleaseEvent(event)`: Mouse release on canvas
- `canvasMotionEvent(event)`: Mouse motion on canvas
- `keyPressEvent(event)`: Keyboard press events

#### PlkFittingPanel (QWidget)
**Location**: `pylk/gui/qt/widgets/fitting_panel.py`  
**Purpose**: Container for all fitting-related widgets

**Key Properties**:
- `_parameter_widget`: Parameter selection widget
- `_actions_widget`: Fitting action buttons
- `_options_widget`: Fitting options
- `_stats_widget`: Fit statistics display
- `_tab_widget`: Tab container

**Key Methods**:
- `_setup_ui()`: Set up tabbed interface
- `_connect_signals()`: Connect internal signals
- `_connect_to_controller(controller)`: Connect to project controller

**Qt Signals**:
- `parameterChanged(str, bool)`: Parameter selection changed
- `componentChanged(str, bool)`: Component selection changed
- `fitRequested()`: Fit requested
- `refitRequested()`: Refit requested
- `revertRequested()`: Revert requested
- `resetRequested()`: Reset requested

#### PlkFitBoxesWidget (QWidget)
**Location**: `pylk/gui/qt/widgets/parameter_selection_widget.py`  
**Purpose**: Parameter selection for fitting

**Key Methods**:
- `_setup_ui()`: Set up parameter selection interface
- `_create_parameter_groups()`: Create parameter group widgets
- `_connect_signals()`: Connect parameter selection signals

#### PlkActionsWidget (QWidget)
**Location**: `pylk/gui/qt/widgets/fitting_controls_widget.py`  
**Purpose**: Fitting action buttons

**Key Methods**:
- `_setup_ui()`: Set up action buttons
- `_connect_signals()`: Connect button signals
- `_update_button_states()`: Update button enabled states

#### PlkFittingOptionsWidget (QWidget)
**Location**: `pylk/gui/qt/widgets/fitting_controls_widget.py`  
**Purpose**: Fitting configuration options

**Key Methods**:
- `_setup_ui()`: Set up options interface
- `_connect_signals()`: Connect option signals
- `get_options()`: Get current option values

#### PlkFitStatsWidget (QWidget)
**Location**: `pylk/gui/qt/widgets/fit_stats_widget.py`  
**Purpose**: Display fit statistics

**Key Methods**:
- `_setup_ui()`: Set up statistics display
- `update_statistics(stats)`: Update displayed statistics
- `clear_statistics()`: Clear statistics display

### Application Layer Classes

#### GuiFactory
**Location**: `pylk/gui/factory.py`  
**Purpose**: Factory for creating GUI components

**Key Methods**:
- `create_main_window(testpulsar, parfile, timfile)`: Create main window

---

## Qt Signal System

### Signal Flow Architecture

The application uses a direct Qt signal/slot pattern for all inter-component communication:

```
User Input → GUI Widget → Core Model → Qt Signal → GUI Widget (Update)
```

### Key Signal Connections

#### 1. Project Lifecycle Signals
```
ProjectController.projectLoaded → MainWindow._on_project_loaded
ProjectController.projectClosed → MainWindow._on_project_closed
```

#### 2. Data Model Signals
```
PulsarModel.selectionChanged → PlkView._on_selection_changed
PulsarModel.residualsChanged → PlkView._on_residuals_changed
PulsarModel.modelChanged → PlkView._on_model_changed
PulsarModel.toasChanged → PlkView._on_toas_changed
```

#### 3. Fitting Operation Signals
```
ProjectController.fitStarted → MainWindow._on_fit_started
ProjectController.fitCompleted → MainWindow._on_fit_completed
ProjectController.fitFailed → MainWindow._on_fit_failed
ProjectController.statisticsUpdated → PlkFitStatsWidget.update_statistics
```

#### 4. Fitting Panel Signals
```
PlkFittingPanel.fitRequested → ProjectController.fit
PlkFittingPanel.parameterChanged → ProjectController.update_parameters
PlkActionsWidget.fitRequested → PlkFittingPanel.fitRequested
```

### Signal Connection Pattern

All signal connections are established in widget initialization or setup methods:

```python
def _connect_controller_signals(self):
    """Connect project controller signals to UI updates."""
    self._project_controller.projectLoaded.connect(self._on_project_loaded)
    self._project_controller.projectClosed.connect(self._on_project_closed)
    # ... more connections
```

---

## Data Flow

### 1. Application Startup
```
app.py → _parse_arguments() → _validate_file_arguments() → GuiFactory.create_main_window() → MainWindow.__init__() → _init_ui() → _connect_controller_signals()
```

### 2. Project Loading
```
User Action (File Menu) → MainWindow._on_open_par() → ProjectController.open_project() → PulsarModel.load() → PulsarModel.residualsChanged.emit() → PlkView._on_residuals_changed() → _plot_current_residuals()
```

### 3. User Interaction (TOA Selection)
```
Mouse Click → PlkView._on_click() → PulsarModel.toggle_selection() → PulsarModel.selectionChanged.emit() → PlkView._on_selection_changed() → _update_plot_with_selection()
```

### 4. Fitting Workflow
```
User Click (Fit Button) → PlkActionsWidget._on_fit_clicked() → PlkFittingPanel.fitRequested.emit() → ProjectController.fit() → ProjectController.fitCompleted.emit() → MainWindow._on_fit_completed() → UI Update
```

---

## User Interaction Patterns

### 1. Mouse Interactions
- **Left Click**: Select/deselect individual TOAs
- **Right Click**: Delete selected TOAs
- **Click and Drag**: Area selection (rectangular)
- **Mouse Motion**: Visual feedback during drag operations

### 2. Keyboard Shortcuts
- **'h'**: Show help dialog with keyboard shortcuts
- **'k'**: Rescale plot axes
- **'r'**: Reset selection and plot
- **'u'**: Unselect all TOAs

### 3. Visual Feedback
- **Blue Points**: Unselected TOAs
- **Orange Points**: Selected TOAs
- **Gray Rectangle**: Selection area during drag
- **Status Bar**: Current operation status and file information

### 4. File Operations
- **Open PAR**: Load timing model parameters
- **Open TIM**: Load Time of Arrival data
- **Close Project**: Clear current data
- **Command Line**: Load files on startup

---

## Development Guidelines

### 1. Code Organization
- **Core Logic**: Keep in `pylk/core/` - GUI-agnostic
- **GUI Code**: Keep in `pylk/gui/qt/` - Qt-specific
- **Tests**: Keep in `tests/` - Comprehensive coverage

### 2. Signal Usage
- **Always use Qt signals** for inter-component communication
- **Connect signals in setup methods** (e.g., `_connect_signals()`)
- **Use descriptive signal names** that indicate the event
- **Include relevant data** in signal emissions

### 3. Error Handling
- **Use try/catch blocks** for file operations and PINT calls
- **Show user-friendly error messages** via QMessageBox
- **Log errors** using the logging system
- **Graceful degradation** when operations fail

### 4. Testing
- **Unit tests** for individual components
- **Integration tests** for signal connections
- **Mock data** for testing without real files
- **Qt testing** using pytest-qt

### 5. Performance
- **Minimize signal emissions** - only emit when necessary
- **Use efficient data structures** for large datasets
- **Update UI incrementally** for better responsiveness
- **Cache expensive calculations** when possible

### 6. Documentation
- **Docstrings** for all public methods
- **Type hints** for all function parameters and returns
- **Comments** for complex logic
- **README** for setup and usage instructions

---

## Getting Started for New Developers

### 1. Understanding the Codebase
1. **Start with `app.py`** - understand the entry point
2. **Examine `MainWindow`** - understand the main UI structure
3. **Study `PulsarModel`** - understand the data model
4. **Look at `PlkView`** - understand the plotting system
5. **Review signal connections** - understand component communication

### 2. Development Setup
1. **Clone the repository**
2. **Set up virtual environment**
3. **Install dependencies** (`pip install -e .`)
4. **Run tests** (`python -m pytest`)
5. **Start the application** (`python -m pylk --testpulsar`)

### 3. Making Changes
1. **Create a feature branch**
2. **Write tests first** (TDD approach)
3. **Implement the feature**
4. **Run all tests** to ensure nothing breaks
5. **Update documentation** as needed
6. **Create a pull request**

### 4. Common Patterns
- **Adding new signals**: Define in class, connect in setup method
- **Adding new UI elements**: Create widget, add to layout, connect signals
- **Adding new file operations**: Add to MainWindow, connect to ProjectController
- **Adding new plot features**: Modify PlkView, update signal handlers

---

## Conclusion

Pylk follows a clean, well-structured architecture that separates concerns while maintaining tight integration between components. The Qt signal/slot pattern provides reliable communication, and the MVC pattern ensures maintainable code organization.

The application is designed to be extensible, with clear patterns for adding new features, and comprehensive testing ensures reliability. New developers should focus on understanding the signal flow and component relationships before making significant changes.

For questions or clarifications, refer to the existing code, tests, and this documentation. The codebase is well-commented and follows consistent patterns throughout.
