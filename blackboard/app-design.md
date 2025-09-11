# Pylk Application Design

## Overview

Pylk is a pulsar timing analysis GUI application designed with clean architecture principles to support multiple GUI frameworks (Qt, Tkinter, etc.) while maintaining a GUI-agnostic core.

## Architecture Principles

### 1. Clean Architecture Layers
- **Core Layer**: GUI-agnostic business logic and data models
- **Adapter Layer**: GUI-specific implementations that bridge core and GUI
- **GUI Layer**: User interface components specific to each GUI framework

### 2. Separation of Concerns
- **Models**: Data and state management
- **Controllers**: Business logic and coordination
- **Views**: User interface and presentation
- **Adapters**: Framework-specific implementations

### 3. Multi-GUI Support
- Core logic is GUI-agnostic
- GUI-specific code is isolated in adapters
- Easy to add new GUI frameworks

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        GUI Layer                            │
├─────────────────────────────────────────────────────────────┤
│  Qt6 GUI          │  Tkinter GUI      │  Future GUIs       │
│  - MainWindow     │  - MainWindow     │  - Web UI          │
│  - PlkView        │  - PlkView        │  - Mobile App      │
│  - Dialogs        │  - Dialogs        │  - CLI Interface   │
└─────────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────────┐
│                     Adapter Layer                           │
├─────────────────────────────────────────────────────────────┤
│  Qt Adapters      │  Tkinter Adapters │  Future Adapters   │
│  - PulsarModel    │  - PulsarModel    │  - Web Adapters    │
│  - ProjectCtrl    │  - ProjectCtrl    │  - Mobile Adapters │
│  - SignalAdapter  │  - SignalAdapter  │  - CLI Adapters    │
└─────────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────────┐
│                       Core Layer                            │
├─────────────────────────────────────────────────────────────┤
│  Models           │  Controllers      │  Interfaces        │
│  - PulsarModel    │  - ProjectCtrl    │  - ModelInterface  │
│  - TOA            │  - FitCtrl        │  - ControllerIface │
│  - Residuals      │  - PlotCtrl       │  - SignalInterface │
└─────────────────────────────────────────────────────────────┘
```

## Core Components

### Models

#### PulsarModel
- **Purpose**: Core data model for pulsar timing data
- **Responsibilities**:
  - Load PAR/TIM files using PINT
  - Manage TOA data and residuals
  - Handle selection state
  - Emit signals for state changes
- **Key Methods**:
  - `load(par_path, tim_path, fitter, ephem)`
  - `toggle_selection(index)`
  - `select_area(x1, y1, x2, y2)`
  - `delete_selected_toas()`
  - `clear_selection()`

#### TOA
- **Purpose**: Individual Time of Arrival data point
- **Responsibilities**:
  - Store TOA metadata
  - Handle TOA-specific operations

#### Residuals
- **Purpose**: Timing residuals data
- **Responsibilities**:
  - Store residual values and errors
  - Calculate RMS and statistics

### Controllers

#### ProjectController
- **Purpose**: Main project coordination
- **Responsibilities**:
  - Manage project lifecycle (open/close)
  - Coordinate between models and views
  - Handle project state
- **Key Methods**:
  - `open_project(par_path, tim_path)`
  - `close_project()`
  - `is_active()`

### Interfaces

#### ModelInterface
- **Purpose**: Contract for data models
- **Responsibilities**:
  - Define standard model operations
  - Ensure consistent model behavior

#### ControllerInterface
- **Purpose**: Contract for controllers
- **Responsibilities**:
  - Define standard controller operations
  - Ensure consistent controller behavior

#### SignalInterface
- **Purpose**: Contract for signal systems
- **Responsibilities**:
  - Define standard signal operations
  - Enable GUI-agnostic communication

## GUI-Specific Components

### Qt6 Implementation

#### QtPulsarModelAdapter
- **Purpose**: Qt-specific adapter for PulsarModel
- **Responsibilities**:
  - Bridge core model to Qt signals
  - Provide Qt-specific model operations
  - Handle Qt signal/slot connections

#### QtProjectControllerAdapter
- **Purpose**: Qt-specific adapter for ProjectController
- **Responsibilities**:
  - Bridge core controller to Qt signals
  - Provide Qt-specific controller operations
  - Manage Qt-specific project state

#### QtSignalAdapter
- **Purpose**: Qt-specific signal implementation
- **Responsibilities**:
  - Implement SignalInterface using Qt signals
  - Provide signal routing and management
  - Handle Qt signal/slot connections

#### PlkView (Qt)
- **Purpose**: Main plotting view for Qt
- **Responsibilities**:
  - Display pulsar data plots
  - Handle user interactions (clicks, drags, keyboard)
  - Update visual representation based on model state
- **Key Methods**:
  - `on_residuals_changed(payload)`
  - `_on_selection_changed(selected_mask)`
  - `_on_click(event)`
  - `_on_release(event)`
  - `_on_motion(event)`
  - `_on_key_press(event)`

#### MainWindow (Qt)
- **Purpose**: Main application window
- **Responsibilities**:
  - Provide application shell
  - Manage menus and dialogs
  - Coordinate between views and controllers

## Data Flow

### 1. Project Loading
```
User Action → MainWindow → ProjectControllerAdapter → ProjectController → PulsarModel → SignalAdapter → PlkView
```

### 2. User Interaction
```
User Input → PlkView → PulsarModelAdapter → PulsarModel → SignalAdapter → PlkView (update)
```

### 3. State Changes
```
Model Change → SignalAdapter → Adapter → GUI Component → Visual Update
```

## Key Design Decisions

### 1. Adapter Pattern
- **Decision**: Use adapters to bridge core and GUI layers
- **Rationale**: Enables multi-GUI support while keeping core GUI-agnostic
- **Trade-offs**: Adds complexity but provides flexibility

### 2. Signal-Based Communication
- **Decision**: Use signals for loose coupling between components
- **Rationale**: Enables reactive programming and clean separation
- **Trade-offs**: Can be complex to debug but provides good decoupling

### 3. Interface-Based Design
- **Decision**: Define interfaces for all major components
- **Rationale**: Ensures consistent behavior and enables testing
- **Trade-offs**: Adds boilerplate but improves maintainability

### 4. GUI-Agnostic Core
- **Decision**: Keep core logic completely GUI-agnostic
- **Rationale**: Enables multiple GUI implementations
- **Trade-offs**: Some concepts (like signals) are inherently GUI-specific

## Current Status

### Implemented
- ✅ Core PulsarModel with selection state
- ✅ Qt adapters for models and controllers
- ✅ Qt signal system implementation
- ✅ PlkView with interaction handling
- ✅ Basic plotting and user interaction

### Issues
- ❌ Signal chain not fully functional (GUI not receiving selection signals)
- ❌ Visual updates not working for selection changes
- ❌ Keyboard shortcuts not working

### Next Steps
- Debug signal chain connectivity
- Fix GUI signal reception
- Implement proper visual feedback
- Test complete user interaction flow

## Future Considerations

### 1. Additional GUI Frameworks
- Tkinter implementation
- Web-based interface
- Mobile application

### 2. Enhanced Features
- Advanced plotting options
- Data export capabilities
- Plugin system

### 3. IPython Integration
- **IPython Widget**: Interactive Python interface with IPython kernel
- **PINT Object Access**: Direct access to underlying PINT objects (TOA, model, residuals)
- **Python Workflow**: Enable Python-based pulsar timing analysis workflows
- **Hybrid Interface**: Combine GUI interactions with Python scripting
- **Jupyter Integration**: Support for Jupyter notebook environments
- **API Exposure**: Expose Pylk's internal interfaces to Python users

### 4. Performance
- Large dataset handling
- Real-time updates
- Memory optimization
