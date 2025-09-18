# Pylk Signal Flow Diagram

**Last Updated**: 2025-09-17  
**Purpose**: Visual representation of signal flow in Pylk's standardized architecture

## Signal Flow Overview

```mermaid
graph TD
    subgraph "GUI Layer"
        A[User Input] --> B[GUI Widgets]
        B --> C[Signal Handlers]
    end
    
    subgraph "Controller Layer (operation* signals)"
        D[ProjectController]
        D --> E[operationProjectLoaded]
        D --> F[operationFitStarted]
        D --> G[operationFitCompleted]
        D --> H[operationParametersChanged]
    end
    
    subgraph "Model Layer (data* signals)"
        I[PulsarModel]
        I --> J[dataSelectionChanged]
        I --> K[dataResidualsChanged]
        I --> L[dataParameterValuesChanged]
        I --> M[dataModelStateChanged]
    end
    
    B --> D
    D --> I
    E --> C
    F --> C
    G --> C
    H --> C
    J --> C
    K --> C
    L --> C
    M --> C
```

## Detailed Signal Flow

### 1. Project Loading Flow

```mermaid
sequenceDiagram
    participant U as User
    participant MW as MainWindow
    participant PC as ProjectController
    participant PM as PulsarModel
    participant PV as PlkView
    
    U->>MW: File Menu → Open PAR
    MW->>PC: open_project()
    PC->>PM: load()
    PM->>PM: dataResidualsChanged.emit()
    PM->>PV: dataResidualsChanged signal
    PV->>PV: _on_residuals_changed()
    PV->>PV: _plot_current_residuals()
    PC->>MW: operationProjectLoaded.emit()
    MW->>MW: _on_project_loaded()
```

### 2. Fitting Workflow Flow

```mermaid
sequenceDiagram
    participant U as User
    participant MW as MainWindow
    participant PC as ProjectController
    participant PM as PulsarModel
    
    U->>MW: Click Fit Button
    MW->>PC: perform_fit()
    PC->>PC: operationFitStarted.emit()
    PC->>MW: operationFitStarted signal
    MW->>MW: _on_fit_started()
    PC->>PM: fit_model()
    PM->>PM: dataParameterValuesChanged.emit()
    PM->>MW: dataParameterValuesChanged signal
    MW->>MW: _on_parameter_values_changed()
    PM->>PM: dataModelStateChanged.emit()
    PM->>MW: dataModelStateChanged signal
    MW->>MW: _on_model_state_changed()
    PC->>PC: operationFitCompleted.emit()
    PC->>MW: operationFitCompleted signal
    MW->>MW: _on_fit_completed()
```

### 3. TOA Selection Flow

```mermaid
sequenceDiagram
    participant U as User
    participant PV as PlkView
    participant PM as PulsarModel
    
    U->>PV: Mouse Click on Plot
    PV->>PM: toggle_selection()
    PM->>PM: dataSelectionChanged.emit()
    PM->>PV: dataSelectionChanged signal
    PV->>PV: _on_selection_changed()
    PV->>PV: _update_plot_with_selection()
```

## Signal Responsibility Matrix

| Layer | Signal Prefix | Purpose | Example Signals |
|-------|---------------|---------|-----------------|
| **Model** | `data*` | Data state changes | `dataSelectionChanged`, `dataResidualsChanged` |
| **Controller** | `operation*` | Business logic operations | `operationFitStarted`, `operationFitCompleted` |
| **GUI** | `user*` | User interactions | `userFitRequested`, `userParameterToggled` |

## Signal Lifecycle

1. **Creation**: Signals defined in class `__init__` method
2. **Connection**: Signals connected in setup methods
3. **Emission**: Signals emitted when state changes occur
4. **Handling**: Signal handlers update UI components
5. **Cleanup**: Signals disconnected in cleanup methods

## Best Practices

- **Single Responsibility**: Each signal has one clear purpose
- **Consistent Naming**: Follow `[Layer][Category][Action][State]` pattern
- **Type Safety**: Include type hints for signal parameters
- **Error Handling**: Gracefully handle signal disconnection errors
- **Documentation**: Document signal purposes and connections
