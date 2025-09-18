# Signal Cleanup Guidelines

**Last Updated**: 2025-09-17  
**Purpose**: Guidelines for proper signal lifecycle management in Pylk

## Overview

Proper signal cleanup is essential for preventing memory leaks and ensuring clean application shutdown. This document provides guidelines for managing Qt signals throughout their lifecycle.

## Signal Lifecycle Phases

### 1. Signal Creation

**When**: During object initialization  
**Where**: In class `__init__` method  
**Best Practices**:

```python
class PulsarModel(QObject):
    def __init__(self, parent: QObject | None = None):
        super().__init__(parent)
        
        # Define signals with type hints
        self.dataSelectionChanged = pyqtSignal(np.ndarray)
        self.dataResidualsChanged = pyqtSignal(dict)
        self.dataParameterValuesChanged = pyqtSignal(dict)
        self.dataModelStateChanged = pyqtSignal(str)
```

### 2. Signal Connection

**When**: During widget setup or when models are loaded  
**Where**: In dedicated connection methods  
**Best Practices**:

```python
def _connect_model_signals(self, model: PulsarModel) -> None:
    """Connect model signals to UI updates."""
    if hasattr(model, "dataResidualsChanged"):
        model.dataResidualsChanged.connect(self._on_residuals_changed)
    if hasattr(model, "dataParameterValuesChanged"):
        model.dataParameterValuesChanged.connect(self._on_parameter_values_changed)
    if hasattr(model, "dataModelStateChanged"):
        model.dataModelStateChanged.connect(self._on_model_state_changed)
```

### 3. Signal Emission

**When**: When state changes occur  
**Where**: In methods that modify state  
**Best Practices**:

```python
def toggle_selection(self, index: int) -> None:
    """Toggle TOA selection and emit signal."""
    if 0 <= index < len(self._selected_mask):
        self._selected_mask[index] = not self._selected_mask[index]
        self.dataSelectionChanged.emit(self._selected_mask)
```

### 4. Signal Cleanup

**When**: During object destruction or when connections are no longer needed  
**Where**: In cleanup methods or destructors  
**Best Practices**:

```python
def _disconnect_model_signals(self, model: PulsarModel) -> None:
    """Disconnect model signals from UI updates."""
    try:
        if hasattr(model, "dataResidualsChanged"):
            model.dataResidualsChanged.disconnect(self._on_residuals_changed)
        if hasattr(model, "dataParameterValuesChanged"):
            model.dataParameterValuesChanged.disconnect(self._on_parameter_values_changed)
        if hasattr(model, "dataModelStateChanged"):
            model.dataModelStateChanged.disconnect(self._on_model_state_changed)
    except (AttributeError, TypeError):
        # Handle cases where signal or handler no longer exists
        pass

def closeEvent(self, event: QCloseEvent) -> None:
    """Handle application close event."""
    # Disconnect all signals before closing
    if hasattr(self, "_project_controller") and self._project_controller.model:
        self._disconnect_model_signals(self._project_controller.model)
    
    # Call parent closeEvent
    super().closeEvent(event)
```

## Cleanup Patterns

### 1. Defensive Disconnection

Always use try-except blocks when disconnecting signals:

```python
def _disconnect_signal(self, signal, handler):
    """Safely disconnect a signal from its handler."""
    try:
        signal.disconnect(handler)
    except (AttributeError, TypeError):
        # Signal or handler no longer exists
        pass
```

### 2. Connection Tracking

Keep track of signal connections for easier cleanup:

```python
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self._signal_connections = []
    
    def _connect_signal(self, signal, handler):
        """Connect signal and track connection."""
        signal.connect(handler)
        self._signal_connections.append((signal, handler))
    
    def _disconnect_all_signals(self):
        """Disconnect all tracked signals."""
        for signal, handler in self._signal_connections:
            try:
                signal.disconnect(handler)
            except (AttributeError, TypeError):
                pass
        self._signal_connections.clear()
```

### 3. Model Replacement

When replacing models, disconnect old signals before connecting new ones:

```python
def set_model(self, new_model: PulsarModel) -> None:
    """Set new model and update signal connections."""
    # Disconnect from old model
    if hasattr(self, "_model") and self._model:
        self._disconnect_model_signals(self._model)
    
    # Set new model
    self._model = new_model
    
    # Connect to new model
    if self._model:
        self._connect_model_signals(self._model)
```

## Common Pitfalls

### 1. Forgetting to Disconnect

**Problem**: Signals remain connected after objects are destroyed, causing memory leaks.

**Solution**: Always disconnect signals in cleanup methods.

### 2. Disconnecting Non-existent Signals

**Problem**: Attempting to disconnect signals that were never connected.

**Solution**: Use defensive programming with try-except blocks.

### 3. Circular References

**Problem**: Signal connections creating circular references preventing garbage collection.

**Solution**: Use weak references or ensure proper cleanup order.

### 4. Signal Handler Errors

**Problem**: Signal handlers throwing exceptions can break signal flow.

**Solution**: Wrap signal handlers in try-except blocks and log errors.

```python
def _on_signal(self, data):
    """Safe signal handler with error handling."""
    try:
        # Signal handling logic
        self.update_ui(data)
    except Exception as e:
        logger.error(f"Error in signal handler: {e}")
```

## Testing Signal Cleanup

### Unit Tests

```python
def test_signal_cleanup(self):
    """Test that signals are properly cleaned up."""
    model = PulsarModel()
    widget = SomeWidget()
    
    # Connect signals
    model.dataSelectionChanged.connect(widget._on_selection_changed)
    
    # Verify connection exists
    assert model.dataSelectionChanged.receivers() > 0
    
    # Cleanup
    widget.cleanup()
    
    # Verify signals are disconnected
    assert model.dataSelectionChanged.receivers() == 0
```

### Integration Tests

```python
def test_application_cleanup(self, qtbot):
    """Test that application cleans up signals on exit."""
    app = QApplication.instance()
    window = MainWindow()
    
    # Verify signals are connected
    assert window._project_controller.operationProjectLoaded.receivers() > 0
    
    # Close application
    window.close()
    
    # Verify signals are cleaned up
    assert window._project_controller.operationProjectLoaded.receivers() == 0
```

## Monitoring Signal Usage

### Debug Signal Connections

```python
def debug_signal_connections(self):
    """Debug helper to print all signal connections."""
    for signal_name in dir(self):
        signal = getattr(self, signal_name)
        if hasattr(signal, 'receivers'):
            count = signal.receivers()
            if count > 0:
                print(f"{signal_name}: {count} receivers")
```

### Signal Leak Detection

```python
def check_signal_leaks(self):
    """Check for potential signal leaks."""
    total_connections = 0
    for signal_name in dir(self):
        signal = getattr(self, signal_name)
        if hasattr(signal, 'receivers'):
            total_connections += signal.receivers()
    
    if total_connections > 100:  # Arbitrary threshold
        logger.warning(f"High number of signal connections: {total_connections}")
```

## Summary

Proper signal cleanup is crucial for maintaining a healthy Qt application. Follow these guidelines to:

- Prevent memory leaks
- Ensure clean application shutdown
- Maintain good performance
- Avoid signal-related bugs

Remember: **Always disconnect what you connect, and do it safely.**
