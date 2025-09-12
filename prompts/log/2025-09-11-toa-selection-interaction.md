---
title: TOA Selection and Interaction Features
version: 2025-09-11
feature: Phase 1.1 - Interactive TOA Selection
complexity: Medium
estimated_time: 1-1.5 weeks
dependencies: [pylk/widgets/plk_view.py, pylk/models/pulsar.py]
---

# Feature Implementation: TOA Selection and Interaction

## Goal
Implement Phase 1.1 interactive TOA selection and manipulation features in the Qt6-based Pylk application, based on the reference pintk implementation. This will transform the static plot viewer into an interactive analysis tool.

## RAG Context
Based on analysis of `src-pintk-reference/plk.py` for Phase 1.1 features only:

### Phase 1.1 Core Features (from `plk.py`):
- **Left-click selection**: Toggle individual TOA selection (lines 1520-1530)
- **Right-click deletion**: Delete TOAs (lines 1493-1519) 
- **Click-and-drag area selection**: Select multiple TOAs in rectangular area (lines 1532-1556)
- **Visual feedback**: Different colors/markers for selected vs unselected points
- **Basic keyboard shortcuts**: r=reset, u=unselect, k=rescale, h=help (lines 1558-1762)
- **Distance-based detection**: `clickDist = 0.0005` threshold for point selection (line 94)
- **Coordinate conversion**: `coordToPoint()` method for click-to-TOA mapping (lines 1384-1402)

### Reference Implementation Issues (to avoid):
- **God class**: `PlkWidget` handles everything (plotting, events, state, UI)
- **Code duplication**: Event handling mixed with business logic
- **Tight coupling**: Direct PINT access in UI layer
- **Poor separation**: No clear MVC boundaries

### Clean Architecture Principles:
- **Separation of concerns**: UI events → Controller → Model → UI updates
- **Single responsibility**: Each class has one clear purpose
- **Dependency injection**: Controllers receive models, not create them
- **Signal-based communication**: Qt signals for loose coupling

## Git Workflow
See [shared/rules.md](../shared/rules.md#pre-implementation-git-check-mandatory) for details.

**Key points:**
- **CRITICAL**: Git status is clean (verified: only untracked `src-pintk-reference/` directory)
- **AI creates feature branch** directly: `feat/toa-selection-interaction/phase-1-1`
- **NEVER work on main branch** - Always work on feature branch
- **Branch naming**: `feat/toa-selection-interaction/phase-1-1`

## Constraints
- Follow MVC pattern (no PINT in widgets)
- Include tests for all new functionality
- Use Qt signals/slots for communication
- Maximum 300 LOC per milestone
- End each milestone with PAUSE line (see shared/rules.md for details)
- Maintain compatibility with existing PulsarModel interface
- Preserve existing plotting functionality

## Current Architecture Analysis

**Existing Components:**
- `PlkView`: Matplotlib-based plotting widget with basic errorbar plotting
- `PulsarModel`: Qt model with signals for `residualsChanged`, `modelChanged`, `toasChanged`
- Current plotting: Static errorbar plot with no interaction

**Required Extensions:**
- Add matplotlib event handlers to `PlkView`
- Extend `PulsarModel` with selection state management
- Add visual feedback system for selected/unselected points
- Implement coordinate-to-point conversion logic
- Add keyboard shortcut handling

## Milestone Structure
**Target**: 4 milestones for this medium-complexity feature
**LOC limit**: Maximum 300 LOC per milestone (hard constraint)
**Focus**: Each milestone should be a logical, testable unit of work

### Milestone 1: Selection State Management (M1)
**Goal**: Add basic selection state management to PulsarModel and event handling to PlkView
**Deliverables**:
- Extend `PulsarModel` with simple selection state management
- Add `selectionChanged` signal to PulsarModel
- Implement core selection methods: `set_selection()`, `toggle_selection()`, `clear_selection()`
- Add basic matplotlib event handler setup to PlkView
- Add coordinate-to-point conversion method with distance threshold
- Add unit tests for selection state management

**Success Criteria**:
- PulsarModel can track selected TOAs
- PlkView can detect mouse clicks on plot with proper distance threshold
- Coordinate conversion works correctly with `clickDist = 0.0005`
- Selection state persists across model updates
- All tests pass

### Milestone 2: Click Selection Implementation (M2)
**Goal**: Implement left-click selection/deselection and right-click deletion
**Deliverables**:
- Implement `_on_click` event handler in PlkView
- Add left-click selection/deselection logic
- Add right-click TOA deletion logic
- Connect selection changes to PulsarModel signals
- Add simple visual feedback (blue/orange colors)
- Add tests for click interactions

**Success Criteria**:
- Left-click selects/deselects TOAs
- Right-click deletes TOAs
- Selected points have different visual appearance (orange vs blue)
- Selection changes emit proper signals
- All tests pass

### Milestone 3: Area Selection and Drag (M3)
**Goal**: Implement click-and-drag area selection
**Deliverables**:
- Implement `_on_drag_start`, `_on_drag_motion`, `_on_drag_end` handlers
- Add area selection logic for drag operations
- Add selection rectangle drawing during drag
- Add tests for area selection

**Success Criteria**:
- Click-and-drag selects multiple TOAs in area
- Drag rectangle appears during selection
- Area selection works correctly
- All tests pass

### Milestone 4: Keyboard Shortcuts and Polish (M4)
**Goal**: Add basic keyboard shortcuts and polish the interaction system
**Deliverables**:
- Implement `_on_key_press` event handler
- Add basic keyboard shortcuts (r=reset, u=unselect, k=rescale, h=help)
- Add help text display for available shortcuts
- Add integration tests
- Code cleanup and documentation

**Success Criteria**:
- Basic keyboard shortcuts work as expected
- Help system shows available shortcuts
- Integration tests cover full interaction workflow
- Code is clean and well-documented
- All tests pass

## Implementation Details

### PulsarModel Extensions (Phase 1.1 only)
```python
# Simple selection state management:
@property
def selected_mask(self) -> np.ndarray  # Boolean array of selected TOAs
@property
def selected_toas(self) -> Any  # PINT TOAs object for selected TOAs

# Basic selection methods:
def set_selection(self, mask: np.ndarray) -> None
def toggle_selection(self, index: int) -> None
def clear_selection(self) -> None
def select_area(self, x_min: float, x_max: float, y_min: float, y_max: float) -> None
def delete_selected_toas(self) -> None

# New signal:
selectionChanged = Signal(np.ndarray)  # Emitted when selection changes
```

### PlkView Extensions (Phase 1.1 only)
```python
# Event handlers (clean separation):
def _on_click(self, event) -> None  # Handle button press
def _on_release(self, event) -> None  # Handle button release  
def _on_motion(self, event) -> None  # Handle mouse motion during drag
def _on_key_press(self, event) -> None  # Handle basic keyboard shortcuts

# Core interaction methods:
def _coord_to_point(self, x: float, y: float) -> int | None  # Convert click to TOA index
def _update_plot_with_selection(self) -> None  # Redraw with selection state
def _draw_selection_rectangle(self, x1: float, y1: float, x2: float, y2: float) -> None
def _clear_selection_rectangle(self) -> None  # Remove drag rectangle

# Simple visual feedback:
def _plot_with_selection(self) -> None  # Plot with selected/unselected colors
```

### Visual Feedback System (Phase 1.1 only)
**Simple Color Scheme:**
- **Normal TOAs**: Blue circles with error bars
- **Selected TOAs**: Orange circles with error bars (larger size)
- **Selection rectangle**: Semi-transparent gray rectangle during drag

**Marker Styles:**
- **Normal TOAs**: Small circles (`.`) with error bars, blue color
- **Selected TOAs**: Larger circles (`o`) with error bars, orange color
- **Selection rectangle**: Gray rectangle during drag operations

### Keyboard Shortcuts (Phase 1.1 only)
**Basic Navigation:**
- `r`: Reset selection and plot
- `u`: Unselect all TOAs  
- `k`: Rescale axes
- `h`: Show help text

## Testing Strategy

### Unit Tests
- PulsarModel selection state management
- Coordinate-to-point conversion accuracy
- Event handler logic
- Signal emission verification

### Integration Tests  
- Full click-to-select workflow
- Area selection with drag
- Keyboard shortcut functionality
- Visual feedback verification

### Performance Tests
- Large dataset handling (1000+ TOAs)
- Responsive interaction during drag
- Memory usage during selection operations

## Success Criteria
- All tests pass (`make full`)
- Code follows project standards
- Feature works as expected with real data
- No regressions introduced
- Performance acceptable for typical datasets
- Visual feedback is clear and intuitive
- Keyboard shortcuts work consistently

## Clean Architecture Design

**Controller Pattern:**
- **PlkView**: UI layer - handles matplotlib events, visual feedback
- **PulsarModel**: Data layer - manages TOA data and selection state
- **No direct PINT access in UI**: All PINT operations go through PulsarModel
- **Signal-based communication**: UI events → Model updates → UI refresh

**Separation of Concerns:**
- **Event handling**: PlkView captures events, delegates to model
- **State management**: PulsarModel manages selection state
- **Visual updates**: PlkView subscribes to model signals
- **Business logic**: PulsarModel handles TOA operations

## Reference Implementation Notes (Phase 1.1 only)

**Key Methods to Study:**
- `coordToPoint()` (lines 1384-1402): Distance-based point detection
- `stationaryClick()` (lines 1485-1531): Click handling logic
- `clickAndDrag()` (lines 1532-1556): Area selection logic
- Basic keyboard shortcuts (lines 1564-1572): r, u, k, h

**Critical Constants:**
- `clickDist = 0.0005`: Maximum distance for point selection

**Event Handler Pattern:**
```python
# Reference pattern from pintk:
self.plkCanvas.mpl_connect("button_press_event", self.canvasClickEvent)
self.plkCanvas.mpl_connect("button_release_event", self.canvasReleaseEvent)  
self.plkCanvas.mpl_connect("motion_notify_event", self.canvasMotionEvent)
self.plkCanvas.mpl_connect("key_press_event", self.canvasKeyEvent)
```

**Simple Visual Feedback Pattern:**
```python
# Phase 1.1 pattern (simplified):
def plot_with_selection(self):
    # Plot unselected TOAs
    self.ax.errorbar(x[~selected], y[~selected], yerr=err[~selected], 
                     fmt='o', color='blue', markersize=4)
    # Plot selected TOAs  
    self.ax.errorbar(x[selected], y[selected], yerr=err[selected],
                     fmt='o', color='orange', markersize=6)
```

**What to Avoid (from reference):**
- Don't put all logic in one class
- Don't mix event handling with business logic
- Don't access PINT directly from UI layer
- Don't create god classes

This implementation will provide the foundation for Phase 1.1 interactive features while maintaining clean architecture.
