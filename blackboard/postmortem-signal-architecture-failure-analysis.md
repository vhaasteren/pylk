### Feedback on the Design

Your postmortem is thorough, well-structured, and insightful—it's clear you've put significant effort into diagnosing the issue, including debug logs, UML diagrams, and a comparison to Qtip's approach. This level of analysis is excellent for identifying not just the symptom (failed visual updates) but the deeper architectural mismatch. I'll provide feedback on the design first, then build on your recommended solutions with refinements and additional options.

#### Strengths of the Design
- **Alignment with Clean Architecture Principles**: The multi-layer abstraction (Core Layer → Adapter Layer → GUI Layer) is a solid attempt to achieve separation of concerns. By keeping the `PulsarModel` GUI-agnostic and using a `SignalInterface` for generic emissions, you've made the core logic testable and potentially reusable across different frontends (e.g., Qt, Tkinter, or even non-GUI scripts). This is particularly valuable for scientific or data-heavy apps like Pylk, where business logic (e.g., pulsar data management) should be independent of UI frameworks.
- **Reactive Pattern**: The signal flow design promotes loose coupling and event-driven updates, which aligns well with Qt's signal/slot paradigm in theory. It's elegant for handling asynchronous or decoupled updates without polling.
- **Testability**: As you noted, this setup works in tests because mocks or direct connections can simulate the chain. This highlights a good focus on unit/integration testing.

#### Weaknesses and Flaws
- **Leaky Abstraction in GUI Context**: The core issue—the missing reference to `PlkView` in `QtPulsarModelAdapter`—stems from over-abstraction. Qt's signal/slot system isn't truly "fire-and-forget"; it requires explicit connections between QObject instances at runtime. Your design assumes signals can propagate through layers without direct object knowledge, but in practice, this creates a "connection paradox" where no layer has enough context to wire everything up. This is a classic case where abstracting away framework specifics (Qt's need for object references) leads to runtime failures.
- **Domain Mismatch**: You're spot-on that enterprise patterns (e.g., dependency injection, loose coupling) clash with GUI development. GUIs like Qt are inherently stateful and object-oriented, favoring composition and direct references for performance and debuggability. In scientific visualization apps (e.g., plotting pulsar residuals), real-time feedback is critical, and indirection can introduce latency or fragility. Your comparison to Qtip illustrates this well: direct calls are "dirty" but reliable in GUI domains.
- **Debuggability and Maintenance**: The multi-layer signal chain, while theoretically clean, becomes a black box in production. Debug logs help, but tracing signals across layers (especially with conversions) is error-prone. This also violates the "principle of least astonishment"—developers expect Qt signals to connect straightforwardly.
- **Over-Engineering for Multi-GUI Support**: Unless multi-GUI (e.g., Qt + web) is a near-term requirement, the abstraction adds unnecessary complexity. It sacrifices Qt's strengths (e.g., built-in signals for models/views) for hypothetical flexibility.
- **Testing-Production Gap**: Tests passing but production failing points to insufficient end-to-end testing. Mocking the signal chain hides real-world Qt behaviors, like thread affinity or object lifetimes.

Overall, the design is intellectually sound but practically mismatched for Qt GUI work. It's a reminder that architecture should serve the tools and domain—Qt thrives on MVC patterns with direct model-view connections, not enterprise-style layering.

### Options to Resolve It

Your four options are a great starting point; they cover a spectrum from minimal changes to full redesigns. I'll evaluate each, suggest refinements based on Qt/Python best practices, and add two more options. I'll prioritize simplicity, reliability, and maintainability, assuming your goal is a working app with some future-proofing. All options assume you're using PyQt6 (from the code snippets).

#### Option 1: Direct Reference Pattern (Your Recommendation—Strongly Endorse This as Primary Fix)
**Refined Approach**: Pass the `PlkView` reference to `QtPulsarModelAdapter` during initialization, and use it for direct calls as a fallback or replacement for signals. To make it more robust, inject the reference via a setter method (for dependency injection flavor) and add connection checks.

**Updated Implementation Example**:
```python
class QtPulsarModelAdapter(QObject):
    selectionChanged = Signal(object)  # Keep for loose coupling where possible

    def __init__(self, parent: QObject | None = None):
        super().__init__(parent)
        self._gui_widget: Optional[PlkView] = None
        self._core_model = PulsarModel()  # Or inject this too
        self._signal_adapter = QtSignalAdapter()
        # Connect adapter signals early
        self._signal_adapter.selectionChanged.connect(self._on_selection_changed_adapter)

    def set_gui_widget(self, gui_widget: PlkView) -> None:
        """Setter for GUI reference with connection setup."""
        self._gui_widget = gui_widget
        if self._gui_widget:
            self.selectionChanged.connect(self._gui_widget._on_selection_changed)
            print("DEBUG: Signal connected via setter")

    def _on_selection_changed_adapter(self, selected_mask: object) -> None:
        print("DEBUG: Emitting selectionChanged")
        self.selectionChanged.emit(selected_mask)
        # Fallback direct call if signal fails (e.g., threading issues)
        if self._gui_widget and self.selectionChanged.receivers(self._on_selection_changed_adapter) == 0:
            print("DEBUG: Fallback direct call to GUI")
            self._gui_widget._on_selection_changed(selected_mask)

# In PlkView initialization:
class PlkView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._model = QtPulsarModelAdapter()
        self._model.set_gui_widget(self)  # Wire it up here
        # No need for set_model() now
```

**Pros** (Building on Yours):
- ✅ Fixes the issue immediately with minimal disruption.
- ✅ Allows gradual refactoring (e.g., phase out signals later).
- ✅ Improves debuggability with explicit connections.

**Cons**:
- ❌ Introduces coupling, but it's manageable (setter allows mocking in tests).
- ❌ Still Qt-specific; for true multi-GUI, you'd need adapters per framework.

**When to Choose**: If you need a quick win while keeping some abstraction.

#### Option 2: Signal Connection Verification (Viable for Debugging, But Not a Full Fix)
**Refined Approach**: Enhance verification with Qt's `QMetaObject` or `pyqtSignal` introspection to list receivers dynamically. Add auto-reconnection logic if disconnected.

**Updated Implementation Snippet**:
```python
def _on_selection_changed_adapter(self, selected_mask: object) -> None:
    if self.selectionChanged.receivers() == 0:
        print("WARNING: No receivers for selectionChanged—attempting auto-connect")
        # Assume a weak reference or registry of views
        if hasattr(self, '_gui_registry') and self._gui_registry:
            for view in self._gui_registry:
                self.selectionChanged.connect(view._on_selection_changed)
    self.selectionChanged.emit(selected_mask)
```

**Pros**:
- ✅ Keeps the architecture intact.
- ✅ Useful as a diagnostic tool.

**Cons** (As You Noted):
- ❌ Band-aid; doesn't address why connections fail initially (e.g., object creation order).
- ❌ Adds runtime overhead.

**When to Choose**: As a temporary patch while prototyping Option 1.

#### Option 3: Qtip-Style Direct Calls (Good for Simplification)
**Refined Approach**: Fully eliminate the signal chain for GUI updates, using direct calls. To retain some reactivity, keep generic signals in the core for non-GUI observers (e.g., logging).

**Updated Implementation Example**:
```python
class QtPulsarModelAdapter:
    # No Signals here—handle in core if needed

    def toggle_selection(self, index: int) -> None:
        self._core_model.toggle_selection(index)
        selected_mask = self._core_model.get_selected_mask()  # Or compute here
        if self._gui_widget:
            self._gui_widget._update_plot_with_selection(selected_mask, self._core_model.residuals)

# In PlkView event handlers:
def _on_click(self, event):
    if event.button() == Qt.LeftButton:
        index = self._get_index_from_event(event)  # Assuming you have this
        self._model.toggle_selection(index)  # Direct call triggers update
```

**Pros**:
- ✅ Matches Qt's QWidget event patterns (e.g., like in matplotlib embeds).
- ✅ Reduces layers, improving performance.

**Cons**:
- ❌ Loses reactivity if multiple views need updates.

**When to Choose**: If multi-GUI isn't a priority and you want Qtip-like simplicity.

#### Option 4: Hybrid Approach (Balanced, But Refine for Consistency)
**Refined Approach**: Use signals for core-to-adapter (loose), direct calls for adapter-to-GUI (tight). Standardize by always injecting the view reference.

**Pros**:
- ✅ Best of both worlds: Core remains agnostic.

**Cons**:
- ❌ Pattern inconsistency can confuse maintainers.

**When to Choose**: If you want to preserve core signals for future extensions.

#### Additional Option 5: Adopt Qt's Model-View Framework
**Approach**: Refactor to use Qt's built-in `QAbstractItemModel` or `QStandardItemModel` for `PulsarModel`, with `PlkView` as a custom `QWidget` or `QGraphicsView`. Connect via Qt's model signals (e.g., `dataChanged`, `rowsInserted`).

**Implementation Sketch**:
```python
from PyQt6.QtCore import QAbstractListModel, QModelIndex

class PulsarModel(QAbstractListModel):
    # Implement data(), rowCount(), etc. for pulsar data
    # Use built-in signals for changes

class QtPulsarModelAdapter:  # Now just a thin wrapper
    def __init__(self):
        self._core_model = PulsarModel()

class PlkView(QWidget):
    def set_model(self, model: PulsarModel):
        self._model = model
        self._model.dataChanged.connect(self._on_data_changed)  # Qt handles connection
```

**Pros**:
- ✅ Leverages Qt's strengths—signals are framework-managed.
- ✅ Reduces custom abstraction; improves compatibility.
- ✅ Enables multi-view support (e.g., list + plot).

**Cons**:
- ❌ Requires reworking `PulsarModel` to fit Qt's model API.
- ❌ Still Qt-specific, but easier to abstract later.

**When to Choose**: For long-term Qt commitment; aligns with PyQt examples in scientific apps (e.g., astropy viz).

#### Additional Option 6: Dependency Injection with a Registry
**Approach**: Use a central signal registry or event bus (e.g., via `pubsub` library or custom) to decouple without direct references. Views register themselves.

**Implementation Sketch**:
```python
from pubsub import pub  # Or implement a simple one

class QtPulsarModelAdapter:
    def _on_selection_changed_adapter(self, selected_mask):
        pub.sendMessage('selectionChanged', mask=selected_mask)  # Broadcast

class PlkView(QWidget):
    def __init__(self):
        pub.subscribe(self._on_selection_changed, 'selectionChanged')
```

**Pros**:
- ✅ Maintains loose coupling.
- ✅ Works across threads/modules.

**Cons**:
- ❌ Introduces third-party dependency (or custom code).
- ❌ Can be overkill; harder to trace than Qt signals.

**When to Choose**: If you insist on clean architecture and have multiple components.

### Recommendation
Start with **Option 1 (Direct Reference Pattern)** as it's the quickest path to a working app and aligns with your postmortem. It fixes the immediate issue without abandoning all your work. Once stable, evaluate **Option 5 (Qt Model-View)** for a more idiomatic refactor—Qt's ecosystem is rich with examples for custom models in plotting apps. Always add integration tests in a real Qt app context (e.g., using `pytest-qt`) to catch these gaps earlier.

If you share more code (e.g., full init sequences), I can refine these further. Let me know how it goes!
