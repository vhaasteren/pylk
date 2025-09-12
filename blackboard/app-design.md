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

## Intended Design Status

### Core Architecture (Designed)
- ✅ Core PulsarModel with selection state management
- ✅ GUI-agnostic signal interface design
- ✅ Adapter pattern for multi-GUI support
- ✅ Clean separation of concerns (MVC pattern)

### Qt Implementation (Designed)
- ✅ QtPulsarModelAdapter for bridging core to Qt
- ✅ QtSignalAdapter for Qt-specific signal handling
- ✅ PlkView with comprehensive interaction handling
- ✅ MainWindow with menu and dialog management

### Signal System Design (Intended)
- ✅ Multi-layer signal abstraction for GUI independence
- ✅ SignalInterface for generic signal operations
- ✅ Qt-specific signal implementation via adapters
- ✅ Loose coupling between core and GUI layers

### Visual Update Design (Intended)
- ✅ Reactive visual updates based on model state changes
- ✅ Selection visualization with color/marker changes
- ✅ Plot updates triggered by signal emissions
- ✅ Canvas refresh operations for real-time feedback

### User Interaction Design (Intended)
- ✅ Mouse interactions: left-click select, right-click delete, drag area selection
- ✅ Keyboard shortcuts: 'h' (help), 'k' (rescale), 'r' (reset), 'u' (unselect)
- ✅ Visual feedback: selected points highlighted, selection rectangles drawn
- ✅ Real-time updates: immediate visual response to user actions

## Current Issues

### Signal System Issues
- **Status**: Partially resolved
- **Details**: Signal chain is functional in tests but GUI integration has issues
- **Evidence**: Tests pass but real GUI shows no visual updates

### Visual Update Pipeline Issues
- **Status**: Functionally working in tests
- **Details**: Signal chain and visual update pipeline work correctly in test environment
- **Evidence**: Comprehensive tests show signals being received and plots being updated
- **Root Cause**: Potential issue with real GUI environment or user interaction flow

### User Interaction Issues
- **Status**: Partially resolved
- **Details**: Mouse events work, keyboard events work, but visual feedback missing
- **Evidence**: Debug logs show events but no visual changes

### Debugging Status
- **Status**: Milestone 4 completed
- **Details**: Signal chain and visual update pipeline verified working in tests
- **Next Steps**: Investigate real GUI environment differences from test environment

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
