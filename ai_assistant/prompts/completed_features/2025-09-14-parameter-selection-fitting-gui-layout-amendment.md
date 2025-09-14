# Feature Amendment: Layout Redesign for Parameter Selection and Fitting GUI

**Date**: 2025-09-14  
**Amendment Type**: Layout and Integration Changes  
**Priority**: High  
**Estimated Effort**: 1-2 days  

## Executive Summary

This amendment addresses critical layout issues identified in the current implementation where the fitting panel overlaps with the matplotlib canvas instead of integrating properly with the main window layout. The amendment proposes a complete redesign of the GUI layout to create a more intuitive and functional interface.

## Problem Statement

### Current Layout Issues

1. **Panel Overlap**: The current `PlkFittingPanel` in a `QDockWidget` creates a large panel that massively overlaps with the matplotlib plot
2. **Tabbed Interface**: The current implementation uses a tabbed window instead of separate, integrated panels
3. **Poor Space Utilization**: The layout doesn't make efficient use of available screen space
4. **Non-Intuitive Workflow**: The current layout doesn't follow the natural workflow of parameter selection → fitting → results

### User Feedback

> "the new panel massively overlaps with the matplotlib plot, instead of taking up just a portion of the window next to it. Also, it is a tabbed window, rather than separate windows on the left and right."

## Proposed Layout Redesign

### New Layout Structure

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ Menu Bar                                                                    │
├─────────────────────────────────────────────────────────────────────────────┤
│ Toolbar                                                                     │
├─────────────┬───────────────────────────────────────────────────────────────┤
│             │ Fitting Options (Horizontal Bar)                              │
│ Parameters  │ ┌─────────┬─────────┬─────────┬─────────┬─────────┬─────────┐ │
│ (Left)      │ │  Fit    │ Re-fit  │ Revert  │ Reset   │ Fitter  │ Options │ │
│             │ └─────────┴─────────┴─────────┴─────────┴─────────┴─────────┘ │
│             │ ┌─────────┬─────────┬─────────┬─────────┬─────────┬─────────┐ │
│             │ │Sub Mean │Random   │Iter: 10 │ Log:    │         │         │ │
│             │ └─────────┴─────────┴─────────┴─────────┴─────────┴─────────┘ │
│             ├───────────────────────────────────────────────────────────────┤
│             │                                                               │
│             │              Matplotlib Canvas                                │
│             │                                                               │
│             │                                                               │
│             ├───────────────────────────────────────────────────────────────┤
│             │ Results (Fit Statistics & Residual Controls)                  │
│             │ ┌─────────┬─────────┬─────────┬─────────┬─────────┬─────────┐ │
│             │ │Chi-sq:  │ RMS:    │ DOF:    │Pre-fit  │Post-fit │         │ │
│             │ └─────────┴─────────┴─────────┴─────────┴─────────┴─────────┘ │
├─────────────┴───────────────────────────────────────────────────────────────┤
│ Status Bar (with Log Level Dropdown)                                        │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Layout Components

#### 1. Parameter Selection Panel (Left Side)
- **Location**: Left side of main window, next to matplotlib canvas
- **Width**: ~300px (adjustable)
- **Content**: Current `PlkFitBoxesWidget` functionality
- **Integration**: Direct widget, not in dock

#### 2. Fitting Options Bar (Above Canvas)
- **Location**: Horizontal bar above matplotlib canvas
- **Height**: ~80px
- **Content**: 
  - Action buttons (Fit, Re-fit, Revert, Reset)
  - Fitter dropdown
  - Options checkboxes (Subtract Mean, Random Models)
  - Iterations spinbox
- **Layout**: Horizontal `QHBoxLayout` with grouped controls

#### 3. Matplotlib Canvas (Center)
- **Location**: Center of main window
- **Size**: Remaining space after parameter panel and options bar
- **Content**: Existing matplotlib integration
- **Integration**: No overlap with other panels

#### 4. Results Panel (Below Canvas)
- **Location**: Below matplotlib canvas
- **Height**: ~120px
- **Content**: 
  - Fit statistics display
  - Residual mode controls (Pre-fit/Post-fit radio buttons)
  - Parameter change summary
- **Layout**: Horizontal `QHBoxLayout` with statistics and controls

#### 5. Enhanced Status Bar
- **Location**: Bottom of main window
- **Content**: 
  - Existing status messages
  - Log level dropdown (moved from fitting options)
  - Progress indicators
- **Height**: ~30px

## Implementation Plan

### Milestone 5: Layout Redesign and Integration (NEW)

#### 5.1 Layout Restructuring
- **Deliverable**: Redesign main window layout structure
- **Tasks**:
  - Remove `QDockWidget` approach
  - Implement custom layout with `QSplitter` for resizable panels
  - Create horizontal fitting options bar
  - Integrate parameter panel on left side
  - Position results panel below canvas

#### 5.2 Widget Integration
- **Deliverable**: Integrate existing widgets into new layout
- **Tasks**:
  - Extract fitting options from `PlkFittingOptionsWidget` into horizontal bar
  - Integrate `PlkFitBoxesWidget` as left panel
  - Integrate `PlkFitStatsWidget` as bottom panel
  - Move log level dropdown to status bar

#### 5.3 Layout Responsiveness
- **Deliverable**: Responsive layout that adapts to window resizing
- **Tasks**:
  - Implement `QSplitter` for resizable parameter panel
  - Ensure options bar and results panel maintain fixed heights
  - Handle window resize events properly

#### 5.4 Testing and Validation
- **Deliverable**: Comprehensive testing of new layout
- **Tasks**:
  - Test all widget interactions in new layout
  - Verify no overlap with matplotlib canvas
  - Test window resizing and panel adjustments
  - Validate signal connections still work

### Updated Success Criteria

#### Milestone 5 Success Criteria
- ✅ Parameter panel appears on left side without overlapping canvas
- ✅ Fitting options appear in horizontal bar above canvas
- ✅ Results panel appears below canvas
- ✅ Log level dropdown appears in status bar
- ✅ Layout is responsive to window resizing
- ✅ All existing functionality preserved
- ✅ No tabbed interface (separate panels instead)

## Technical Implementation Details

### New Layout Structure

```python
class MainWindow(QMainWindow):
    def _create_layout(self):
        # Create central widget with custom layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main horizontal layout
        main_layout = QHBoxLayout(central_widget)
        
        # Left panel: Parameters
        self.parameter_panel = PlkFitBoxesWidget()
        main_layout.addWidget(self.parameter_panel, 0)  # Fixed width
        
        # Right side: Vertical layout for options, canvas, results
        right_layout = QVBoxLayout()
        
        # Fitting options bar
        self.options_bar = self._create_fitting_options_bar()
        right_layout.addWidget(self.options_bar, 0)  # Fixed height
        
        # Matplotlib canvas
        self.canvas = self._create_matplotlib_canvas()
        right_layout.addWidget(self.canvas, 1)  # Expandable
        
        # Results panel
        self.results_panel = self._create_results_panel()
        right_layout.addWidget(self.results_panel, 0)  # Fixed height
        
        main_layout.addLayout(right_layout, 1)  # Expandable
```

### Fitting Options Bar

```python
def _create_fitting_options_bar(self):
    """Create horizontal fitting options bar."""
    bar = QWidget()
    layout = QHBoxLayout(bar)
    
    # Action buttons
    self.fit_btn = QPushButton("Fit")
    self.refit_btn = QPushButton("Re-fit")
    self.revert_btn = QPushButton("Revert")
    self.reset_btn = QPushButton("Reset")
    
    # Fitter selection
    self.fitter_combo = QComboBox()
    self.fitter_combo.addItems(["WLS", "GLS", "MCMC"])
    
    # Options
    self.subtract_mean_cb = QCheckBox("Subtract Mean")
    self.random_models_cb = QCheckBox("Random Models")
    self.iterations_spin = QSpinBox()
    self.iterations_spin.setRange(1, 1000)
    self.iterations_spin.setValue(10)
    
    # Add to layout
    layout.addWidget(self.fit_btn)
    layout.addWidget(self.refit_btn)
    layout.addWidget(self.revert_btn)
    layout.addWidget(self.reset_btn)
    layout.addWidget(QLabel("Fitter:"))
    layout.addWidget(self.fitter_combo)
    layout.addWidget(self.subtract_mean_cb)
    layout.addWidget(self.random_models_cb)
    layout.addWidget(QLabel("Iterations:"))
    layout.addWidget(self.iterations_spin)
    layout.addStretch()
    
    return bar
```

### Enhanced Status Bar

```python
def _create_enhanced_status_bar(self):
    """Create status bar with log level dropdown."""
    status_bar = QStatusBar()
    
    # Log level dropdown
    self.log_level_combo = QComboBox()
    self.log_level_combo.addItems(["DEBUG", "INFO", "WARNING", "ERROR"])
    self.log_level_combo.setCurrentText("INFO")
    
    status_bar.addPermanentWidget(QLabel("Log Level:"))
    status_bar.addPermanentWidget(self.log_level_combo)
    
    return status_bar
```

## Migration Strategy

### Phase 1: Preserve Existing Functionality
- Keep all existing widgets and signals
- Maintain backward compatibility
- Ensure all tests still pass

### Phase 2: Implement New Layout
- Create new layout structure
- Integrate existing widgets into new positions
- Update signal connections

### Phase 3: Remove Old Implementation
- Remove `QDockWidget` approach
- Remove tabbed interface
- Clean up unused code

## Updated Definition of Done

### Overall Feature Definition of Done
- ✅ All GUI elements implemented and functional
- ✅ **NEW**: Layout follows proposed design (no overlap, separate panels)
- ✅ **NEW**: Parameter panel on left, options above canvas, results below
- ✅ **NEW**: Log level dropdown in status bar
- ✅ **NEW**: Responsive layout with resizable panels
- ✅ Signal architecture working correctly
- ✅ Integration with existing matplotlib canvas
- ✅ Comprehensive testing coverage
- ✅ No tabbed interface (separate integrated panels)

### Milestone 5 Specific Definition of Done
- ✅ Layout restructured according to new design
- ✅ No overlap between panels and matplotlib canvas
- ✅ All existing functionality preserved in new layout
- ✅ Responsive design that adapts to window resizing
- ✅ Log level dropdown moved to status bar
- ✅ Fitting options in horizontal bar above canvas
- ✅ Results panel below canvas
- ✅ Parameter panel on left side

## Risk Assessment

### Low Risk
- Widget functionality remains unchanged
- Signal architecture preserved
- Existing tests can be adapted

### Medium Risk
- Layout complexity increases
- Window resize handling more complex
- Potential UI/UX issues during transition

### Mitigation Strategies
- Incremental implementation
- Extensive testing at each step
- User feedback during development
- Fallback to current implementation if needed

## Conclusion

This amendment addresses the critical layout issues identified in the current implementation and proposes a more intuitive, functional layout that better integrates with the matplotlib canvas. The new design follows a natural workflow and makes efficient use of screen space while maintaining all existing functionality.

**Hand control back to human - Layout amendment complete.**
