# Postmortem: Signal Architecture Failure in Pylk

**Date**: September 11, 2025  
**Issue**: Visual updates not working in real GUI despite passing tests  
**Root Cause**: Broken signal connection between QtPulsarModelAdapter and PlkView  
**Impact**: Complete failure of visual feedback system in production GUI  

## Executive Summary

The Pylk application's signal architecture, designed with clean architecture principles for multi-GUI support, has a fundamental flaw that prevents visual updates from working in the real GUI environment. While the signal chain works correctly in test environments, the production GUI fails to receive selection change signals, resulting in no visual feedback for user interactions.

The core issue is a **missing GUI widget reference** in the QtPulsarModelAdapter, which prevents Qt signals from being properly connected to the PlkView. This architectural flaw exposes the tension between clean architecture principles and practical GUI development requirements.

## Architecture Analysis

### Intended Design Pattern

Pylk follows a **multi-layer signal abstraction** pattern designed for GUI-agnostic core logic:

```
┌─────────────────────────────────────────────────────────────┐
│                    GUI Layer (Qt6)                          │
│  ┌─────────────────┐    ┌─────────────────────────────────┐ │
│  │    PlkView      │◄───┤  QtPulsarModelAdapter          │ │
│  │  - Event Handlers│    │  - Qt Signal Bridge            │ │
│  │  - Visual Updates│    │  - Core Model Proxy            │ │
│  └─────────────────┘    └─────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────────┐
│                  Adapter Layer                              │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │              QtSignalAdapter                            │ │
│  │  - Generic → Qt Signal Conversion                      │ │
│  │  - Signal Routing & Management                         │ │
│  └─────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────────┐
│                    Core Layer                               │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │                PulsarModel                              │ │
│  │  - Data Management                                     │ │
│  │  - Business Logic                                      │ │
│  │  - Signal Emission (Generic)                           │ │
│  └─────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

### Signal Flow Design

The intended signal flow follows a **reactive programming** pattern:

1. **User Input** → PlkView event handler
2. **Event Processing** → PlkView calls QtPulsarModelAdapter method
3. **Core Model Update** → QtPulsarModelAdapter calls PulsarModel method
4. **Signal Emission** → PulsarModel emits generic signal via SignalAdapter
5. **Signal Conversion** → SignalAdapter converts to Qt signal
6. **Adapter Reception** → QtPulsarModelAdapter receives signal
7. **Qt Signal Emission** → QtPulsarModelAdapter emits Qt signal
8. **GUI Reception** → PlkView receives Qt signal
9. **Visual Update** → PlkView updates plot

### UML Diagram - Intended Architecture

```mermaid
classDiagram
    class PlkView {
        -QtPulsarModelAdapter _model
        +_on_selection_changed(selected_mask)
        +_update_plot_with_selection(mask, residuals)
        +_on_click(event)
        +_on_release(event)
        +_on_key_press(event)
    }
    
    class QtPulsarModelAdapter {
        -PulsarModel _core_model
        -QtSignalAdapter _signal_adapter
        +selectionChanged: Signal(object)
        +_on_selection_changed_adapter(mask)
        +toggle_selection(index)
        +select_area(x1, y1, x2, y2)
        +delete_selected_toas()
    }
    
    class QtSignalAdapter {
        +selectionChanged: Signal(object)
        +connect(signal_name, callback)
        +emit(signal_name, *args)
    }
    
    class PulsarModel {
        -SignalInterface _signal_handler
        +toggle_selection(index)
        +select_area(x1, y1, x2, y2)
        +delete_selected_toas()
        +emit("selectionChanged", mask)
    }
    
    PlkView --> QtPulsarModelAdapter : uses
    QtPulsarModelAdapter --> PulsarModel : contains
    QtPulsarModelAdapter --> QtSignalAdapter : uses
    PulsarModel --> QtSignalAdapter : emits signals
    
    PlkView ..> QtPulsarModelAdapter : connects to selectionChanged
    QtPulsarModelAdapter ..> PlkView : emits selectionChanged
```

## The Problem: Missing GUI Widget Reference

### Root Cause Analysis

The critical failure point is in the `QtPulsarModelAdapter._on_selection_changed_adapter` method:

```python
def _on_selection_changed_adapter(self, selected_mask) -> None:
    """Adapter method to handle selection changes and emit Qt signal."""
    print("DEBUG: Qt Adapter _on_selection_changed_adapter called")
    # ... signal processing ...
    print("DEBUG: Qt Adapter emitting Qt selectionChanged signal")
    self.selectionChanged.emit(selected_mask)
    print("DEBUG: Qt Adapter Qt signal emitted")
    print("DEBUG: Qt Adapter - checking if GUI is connected to this signal")
    # Check if the GUI widget is connected to this signal
    if hasattr(self, "_gui_widget") and self._gui_widget:
        print("DEBUG: Qt Adapter - GUI widget exists, checking connection")
    else:
        print("DEBUG: Qt Adapter - No GUI widget reference available")  # ← THIS IS THE PROBLEM
```

### The Signal Connection Problem

The debug logs reveal the issue:

```
DEBUG: Qt Adapter Qt signal emitted
DEBUG: Qt Adapter - checking if GUI is connected to this signal
DEBUG: Qt Adapter - No GUI widget reference available
```

**The QtPulsarModelAdapter has no reference to the PlkView**, so when it emits Qt signals, there's no way for the GUI to receive them. The signal connection is broken because:

1. **Qt signals need to be connected to specific objects** - you can't just emit a signal into the void
2. **The adapter doesn't know where the GUI is** - it has no reference to the PlkView instance
3. **Signal connection happens at object creation time** - but the adapter and GUI are created separately

### Current Broken Flow

```
Core Model → SignalAdapter → QtPulsarModelAdapter → [NOWHERE] ❌
```

### What Should Happen

```
Core Model → SignalAdapter → QtPulsarModelAdapter → PlkView → Visual Update ✅
```

## Detailed Technical Analysis

### Signal Connection Mechanism

The signal connection is established in `PlkView.set_model()`:

```python
def set_model(self, model: QtPulsarModelAdapter) -> None:
    """Connect to a QtPulsarModelAdapter's signals."""
    self._model = model
    
    if self._model and hasattr(self._model, "selectionChanged"):
        print("DEBUG: Connecting to selectionChanged signal")
        self._model.selectionChanged.connect(self._on_selection_changed)
        print("DEBUG: selectionChanged signal connected successfully")
```

This connection **should work** - it's the standard Qt signal/slot pattern. However, the debug logs show that `_on_selection_changed` is never called, indicating the connection is not working.

### The Missing Link

The problem is that the `QtPulsarModelAdapter` doesn't know about the `PlkView`. In Qt's signal/slot system, signals need to be connected to specific objects, but the adapter has no reference to the GUI widget.

### Comparison with Qtip's Approach

Qtip uses a **direct event delegation** pattern that avoids this problem entirely:

```python
# Qtip's approach - direct method calls
class PlkWidget(QWidget):
    def __init__(self, parent=None):
        self.parent_window = parent  # Direct reference to parent
        
    def button_press_event(self, event):
        if event.button == 1:  # Left click
            self.parent_window.toggle_selection(index)  # Direct call
```

**Qtip's advantages:**
- ✅ Simple and direct
- ✅ Easy to debug
- ✅ No signal connection issues
- ✅ Clear data flow

**Qtip's disadvantages:**
- ❌ Tight coupling
- ❌ Not GUI-agnostic
- ❌ Hard to test
- ❌ Violates clean architecture

## API Design Analysis

### Current Pylk API

#### SignalInterface
```python
class SignalInterface:
    def connect(self, signal_name: str, callback: Callable) -> None
    def emit(self, signal_name: str, *args: Any) -> None
    def disconnect(self, signal_name: str, callback: Callable) -> None
```

#### QtSignalAdapter
```python
class QtSignalAdapter(QObject):
    selectionChanged = Signal(object)
    
    def emit(self, signal_name: str, *args: Any) -> None:
        signal = self._signal_map[signal_name]
        signal.emit(args[0] if len(args) == 1 else args)
```

#### QtPulsarModelAdapter
```python
class QtPulsarModelAdapter(QObject):
    selectionChanged = Signal(object)
    
    def _on_selection_changed_adapter(self, selected_mask):
        self.selectionChanged.emit(selected_mask)  # ← This signal goes nowhere
```

#### PlkView
```python
class PlkView(QWidget):
    def _on_selection_changed(self, selected_mask):
        self._update_plot_with_selection(selected_mask, residuals)
```

### The API Design Flaw

The API design assumes that Qt signals can be emitted without knowing the target object, but this is not how Qt's signal/slot system works. Qt signals need to be connected to specific objects at connection time.

## Debug Evidence

### What Works (Test Environment)
- ✅ Core model signals are emitted
- ✅ SignalAdapter converts signals correctly
- ✅ QtPulsarModelAdapter receives signals
- ✅ Qt signals are emitted
- ✅ PlkView receives signals in tests
- ✅ Visual updates work in tests

### What Fails (Real GUI)
- ❌ PlkView never receives `_on_selection_changed` calls
- ❌ No visual updates occur
- ❌ User interactions have no visual feedback
- ❌ Signal connection appears broken

### Debug Log Analysis

The logs show the signal chain working up to the Qt signal emission:

```
DEBUG: Qt Adapter _on_selection_changed_adapter called
DEBUG: Qt Adapter received selectionChanged signal with 1 selected TOAs
DEBUG: Qt Adapter signal type: <class 'PyQt6.QtCore.pyqtBoundSignal'>
DEBUG: Qt Adapter emitting Qt selectionChanged signal
DEBUG: Qt Adapter Qt signal emitted
DEBUG: Qt Adapter - No GUI widget reference available
```

But there are **no logs** from `PlkView._on_selection_changed`, indicating the signal is not reaching the GUI.

## Architectural Tension

### Clean Architecture vs. Practical GUI Development

The Pylk architecture represents a tension between:

1. **Clean Architecture Principles**:
   - GUI-agnostic core
   - Loose coupling
   - Testable components
   - Multi-GUI support

2. **Practical GUI Development**:
   - Direct object references
   - Tight coupling for performance
   - Simple debugging
   - Framework-specific patterns

### The Abstraction Problem

The multi-layer signal abstraction creates a **leaky abstraction** where:
- The core model doesn't know about GUI specifics
- The adapter doesn't know about the GUI widget
- The GUI doesn't know about the core model
- **Nobody knows how to connect them together**

## Root Cause: Design Pattern Mismatch

### The Fundamental Issue

The Pylk architecture tries to apply **enterprise software patterns** to **GUI development**, but these patterns are fundamentally incompatible:

1. **Enterprise patterns** assume loose coupling and dependency injection
2. **GUI development** requires tight coupling and direct object references
3. **Qt's signal/slot system** requires objects to be connected at creation time
4. **Multi-GUI support** conflicts with Qt-specific signal requirements

### The Signal Connection Paradox

The architecture creates a paradox:
- **Core models** must be GUI-agnostic (no Qt imports)
- **Adapters** must bridge core and GUI (Qt-specific)
- **GUI widgets** must receive Qt signals (Qt-specific)
- **Signal connections** require object references (impossible with loose coupling)

## Impact Analysis

### Functional Impact
- **Complete failure** of visual feedback system
- **No user interaction feedback** (selections, deletions, area selection)
- **Broken user experience** - users can't see what they're doing
- **Application unusable** for its intended purpose

### Technical Impact
- **Signal architecture fundamentally flawed**
- **Clean architecture principles violated** in practice
- **Multi-GUI support impossible** with current design
- **Testing environment misleading** - tests pass but production fails

### Development Impact
- **Weeks of debugging** wasted on wrong assumptions
- **Complex signal chain** impossible to debug
- **Architecture needs complete redesign**
- **Technical debt** accumulated in wrong direction

## Lessons Learned

### 1. Architecture Patterns Must Match Domain

**Lesson**: Enterprise software patterns don't work for GUI development.

**Evidence**: Multi-layer signal abstraction creates more problems than it solves.

**Action**: Use GUI-appropriate patterns (direct references, tight coupling).

### 2. Abstraction Can Be Harmful

**Lesson**: Over-abstraction can prevent working solutions.

**Evidence**: Signal abstraction prevents proper Qt signal connections.

**Action**: Prefer simple, direct solutions over complex abstractions.

### 3. Test Environment Can Be Misleading

**Lesson**: Tests passing doesn't mean production works.

**Evidence**: Signal chain works in tests but fails in real GUI.

**Action**: Always test in production environment, not just test environment.

### 4. Framework Constraints Matter

**Lesson**: Framework-specific requirements can't be abstracted away.

**Evidence**: Qt's signal/slot system requires object references.

**Action**: Design around framework constraints, not against them.

### 5. Clean Architecture Has Limits

**Lesson**: Clean architecture principles have domain-specific limitations.

**Evidence**: GUI-agnostic core conflicts with Qt-specific signal requirements.

**Action**: Adapt architecture principles to domain requirements.

## Recommended Solutions

### Option 1: Direct Reference Pattern (Recommended)

**Approach**: Give QtPulsarModelAdapter a reference to PlkView.

**Implementation**:
```python
class QtPulsarModelAdapter(QObject):
    def __init__(self, parent: QObject | None = None, gui_widget: PlkView | None = None):
        super().__init__(parent)
        self._gui_widget = gui_widget
        # ... rest of initialization ...
    
    def _on_selection_changed_adapter(self, selected_mask):
        self.selectionChanged.emit(selected_mask)
        # Direct call as backup
        if self._gui_widget:
            self._gui_widget._on_selection_changed(selected_mask)
```

**Pros**:
- ✅ Simple and direct
- ✅ Easy to debug
- ✅ Guaranteed to work
- ✅ Minimal code changes

**Cons**:
- ❌ Breaks clean architecture
- ❌ Creates tight coupling
- ❌ Not GUI-agnostic

### Option 2: Signal Connection Verification

**Approach**: Verify signal connections and fix them.

**Implementation**:
```python
def _on_selection_changed_adapter(self, selected_mask):
    # Verify signal is connected
    if self.selectionChanged.receivers() == 0:
        print("ERROR: selectionChanged signal has no receivers!")
        return
    self.selectionChanged.emit(selected_mask)
```

**Pros**:
- ✅ Maintains clean architecture
- ✅ Identifies connection issues
- ✅ Minimal code changes

**Cons**:
- ❌ Doesn't fix root cause
- ❌ Still complex signal chain
- ❌ May not work in all cases

### Option 3: Qtip-Style Direct Calls

**Approach**: Abandon signal architecture, use direct method calls.

**Implementation**:
```python
class PlkView(QWidget):
    def _on_click(self, event):
        if event.button == 1:
            # Direct call instead of signal
            self._model.toggle_selection(index)
            self._update_plot_with_selection()
```

**Pros**:
- ✅ Simple and reliable
- ✅ Easy to debug
- ✅ Follows Qt best practices
- ✅ Minimal code

**Cons**:
- ❌ Abandons clean architecture
- ❌ No multi-GUI support
- ❌ Tight coupling

### Option 4: Hybrid Approach

**Approach**: Use signals for core model updates, direct calls for GUI updates.

**Implementation**:
```python
class QtPulsarModelAdapter(QObject):
    def toggle_selection(self, index):
        self._core_model.toggle_selection(index)
        # Direct GUI update
        if hasattr(self, '_gui_widget') and self._gui_widget:
            self._gui_widget._update_plot_with_selection()
```

**Pros**:
- ✅ Maintains some clean architecture
- ✅ Reliable GUI updates
- ✅ Flexible approach

**Cons**:
- ❌ Inconsistent patterns
- ❌ Still some tight coupling
- ❌ Complex to maintain

## Conclusion

The Pylk signal architecture failure demonstrates the fundamental tension between clean architecture principles and practical GUI development requirements. The multi-layer signal abstraction, while theoretically elegant, creates a **leaky abstraction** that prevents proper Qt signal connections.

The root cause is a **design pattern mismatch**: enterprise software patterns (loose coupling, dependency injection) are incompatible with GUI development requirements (tight coupling, direct object references, framework-specific constraints).

**Key Takeaway**: Architecture patterns must match the domain. GUI development requires different patterns than enterprise software development. Clean architecture principles have domain-specific limitations that must be respected.

**Recommended Action**: Adopt Option 1 (Direct Reference Pattern) for immediate functionality, then gradually refactor toward a more appropriate architecture that balances clean principles with GUI requirements.

The signal architecture failure is not a bug - it's a **fundamental design flaw** that requires architectural changes, not just code fixes. The current architecture is incompatible with Qt's signal/slot system and must be redesigned to work with GUI development constraints.

---

**Document Status**: Complete  
**Next Steps**: Implement recommended solution and update architecture documentation  
**Review Required**: Architecture team review of design pattern choices
