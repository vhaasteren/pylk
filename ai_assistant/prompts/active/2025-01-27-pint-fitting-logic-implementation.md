---
title: PINT Fitting Logic Implementation
version: 2025-01-27
workflow_version: 2025-01-27
type: feature
status: proposed
priority: high
complexity: high
estimated_effort: 2-3 weeks
---

# Feature Proposal: PINT Fitting Logic Implementation

**Date**: 2025-01-27  
**Proposal Type**: Feature Implementation  
**Priority**: High  
**Estimated Effort**: 2-3 weeks  
**Complexity**: High  

## Executive Summary

Implement the actual PINT fitting logic to connect the existing GUI infrastructure with PINT's pulsar timing analysis capabilities. This feature will transform pylk from a "plot viewer" into a fully functional pulsar timing analysis tool by implementing the core fitting operations that the GUI widgets are already designed to support.

## Problem Statement

Currently, pylk has a complete GUI infrastructure for fitting operations but lacks the actual PINT integration to perform real fitting. The existing implementation includes:

- ✅ **Complete GUI Infrastructure**: Parameter selection, fitting controls, options, and statistics display
- ✅ **Signal Architecture**: All fitting signals are defined and connected
- ✅ **Mock Data Support**: Testing infrastructure with synthetic data
- ❌ **Actual PINT Fitting**: No real fitting logic implementation
- ❌ **Post-fit Residuals**: Only pre-fit residuals are computed
- ❌ **Parameter Updates**: No mechanism to update parameter values after fitting
- ❌ **Model State Management**: No revert/reset functionality for model changes

Without actual fitting logic, users cannot perform the core pulsar timing analysis operations that make pylk useful.

## Current State Analysis

### Existing Infrastructure (Ready for Integration)

**GUI Components**:
- `PlkFitBoxesWidget`: Parameter selection with hierarchical checkboxes
- `PlkActionsWidget`: Fit/Re-fit/Revert/Reset buttons
- `PlkFittingOptionsWidget`: Fitter selection, subtract mean, random models
- `PlkFitStatsWidget`: Statistics display and residual switching
- `MainWindow`: Integrated layout with all fitting widgets

**Core Models**:
- `PulsarModel`: Basic PINT integration for loading PAR/TIM files
- `ProjectController`: Fitting signals and placeholder methods

**Signal Architecture**:
- `fitStarted`, `fitCompleted`, `fitFailed` signals defined
- `parametersChanged`, `statisticsUpdated` signals ready
- All GUI widgets connected to appropriate signals

### Missing Implementation

**PulsarModel Extensions**:
- No actual fitting methods (`fit_model()`, `get_postfit_residuals()`)
- No parameter state management (frozen/unfrozen)
- No model state tracking (pre-fit vs post-fit)
- No parameter value updates after fitting

**ProjectController Extensions**:
- Placeholder methods with TODO comments
- No actual PINT fitter integration
- No parameter selection validation
- No error handling for PINT operations

## Proposed Solution

### Core Implementation Strategy

Based on the reference `pintk` implementation and pylk's clean architecture, implement the following:

#### 1. PulsarModel Fitting Extensions

**New Methods**:
```python
def fit_model(self, selected_parameters: list[str], fitting_options: dict[str, Any]) -> dict[str, Any]
def get_postfit_residuals(self) -> dict[str, Any]
def get_parameter_values(self) -> dict[str, Any]
def update_parameter_states(self, selected_parameters: list[str]) -> None
def revert_to_prefit(self) -> None
def reset_to_original(self) -> None
```

**New Properties**:
```python
@property
def is_fitted(self) -> bool
@property
def prefit_model(self) -> Any
@property
def postfit_model(self) -> Any
@property
def fit_statistics(self) -> dict[str, Any]
```

**New Signals**:
```python
fitCompleted = pyqtSignal(dict)  # Fit results
parameterValuesChanged = pyqtSignal(dict)  # Parameter value changes
modelStateChanged = pyqtSignal(str)  # "prefit" or "postfit"
```

#### 2. ProjectController Fitting Implementation

**Replace Placeholder Methods**:
- `perform_fit()`: Implement actual PINT fitting with parameter selection
- `perform_refit()`: Implement re-fitting with current parameters
- `revert_fit()`: Implement revert to pre-fit state
- `reset_fit()`: Implement reset to original state

**New Methods**:
```python
def validate_parameters(self, selected_parameters: list[str]) -> bool
def get_available_fitters(self) -> list[str]
def get_fitting_options(self) -> dict[str, Any]
```

#### 3. PINT Integration Patterns

**Fitter Selection** (based on reference implementation):
```python
# Wideband fitters
wb_fitters = ["WidebandTOAFitter", "WidebandDownhillFitter", "WidebandLMFitter"]
# Narrowband fitters  
nb_fitters = ["WLSFitter", "GLSFitter", "PowellFitter", "DownhillWLSFitter", "DownhillGLSFitter"]
```

**Fitting Workflow** (based on reference):
```python
# 1. Set fitter and options
model.fit_method = fitter_name
model.subtract_mean = subtract_mean_option

# 2. Perform fit with selected parameters
model.fit(selected_toas, selected_parameters)

# 3. Handle random models if requested
if random_models_option:
    model.random_models(selected_toas)

# 4. Compute post-fit residuals
postfit_residuals = Residuals(selected_toas, model)
```

## Detailed Implementation Plan

### Milestone 1: PulsarModel Fitting Core (1 week)

**Goal**: Implement core fitting methods in PulsarModel

**Technical Implementation**:
- Add PINT fitter imports and error handling
- Implement `fit_model()` method with parameter selection
- Add `get_postfit_residuals()` method
- Implement parameter state management (frozen/unfrozen)
- Add model state tracking (pre-fit vs post-fit)

**Key Methods**:
```python
def fit_model(self, selected_parameters: list[str], fitting_options: dict[str, Any]) -> dict[str, Any]:
    """Perform PINT fitting with selected parameters and options."""
    if not PINT_AVAILABLE:
        raise ImportError("PINT is not available")
    
    # Set fitter and options
    fitter_name = fitting_options.get("fitter", "GLSFitter")
    subtract_mean = fitting_options.get("subtract_mean", False)
    random_models = fitting_options.get("random_models", False)
    
    # Configure model
    self._model.fit_method = fitter_name
    self._model.subtract_mean = subtract_mean
    
    # Perform fit
    self._model.fit(self._selected_toas, selected_parameters)
    
    # Handle random models if requested
    if random_models:
        self._model.random_models(self._selected_toas)
    
    # Update state
    self._is_fitted = True
    self._postfit_model = copy.deepcopy(self._model)
    
    # Emit signals
    self.fitCompleted.emit(self._get_fit_results())
    self.modelStateChanged.emit("postfit")
    
    return self._get_fit_results()
```

**Success Criteria**:
- PulsarModel can perform actual PINT fitting
- Post-fit residuals are computed and available
- Parameter values are updated after fitting
- Model state is properly tracked
- All signals are emitted correctly

### Milestone 2: ProjectController Integration (1 week)

**Goal**: Connect ProjectController to PulsarModel fitting methods

**Technical Implementation**:
- Replace placeholder methods with actual PINT calls
- Add parameter validation and error handling
- Implement fitter selection logic
- Add comprehensive error handling for PINT operations

**Key Methods**:
```python
def perform_fit(self, selected_parameters: list[str], fitting_options: dict[str, Any]) -> None:
    """Perform fitting operation with selected parameters and options."""
    if not self.is_active():
        self.fitFailed.emit("No active project to fit")
        return
    
    try:
        self.fitStarted.emit()
        self.fitProgress.emit("Starting fit...")
        
        # Validate parameters
        if not self._validate_parameters(selected_parameters):
            self.fitFailed.emit("Invalid parameter selection")
            return
        
        # Perform fit
        fit_results = self._model.fit_model(selected_parameters, fitting_options)
        
        # Update statistics
        self.statisticsUpdated.emit(fit_results["statistics"])
        
        # Update parameters
        self.parametersChanged.emit(fit_results["parameter_changes"])
        
        self.fitProgress.emit("Fit completed successfully")
        self.fitCompleted.emit(fit_results)
        
    except Exception as e:
        self.fitFailed.emit(f"Fitting failed: {str(e)}")
```

**Success Criteria**:
- ProjectController methods call actual PINT fitting
- Parameter validation works correctly
- Error handling is comprehensive
- All signals are emitted with correct data
- Fitting options are properly applied

### Milestone 3: Post-fit Residuals and Statistics (1 week)

**Goal**: Implement post-fit residuals and comprehensive statistics

**Technical Implementation**:
- Add post-fit residuals computation
- Implement residual switching (pre-fit vs post-fit)
- Add comprehensive fit statistics calculation
- Update GUI widgets to display post-fit data

**Key Methods**:
```python
def get_postfit_residuals(self) -> dict[str, Any]:
    """Get post-fit residuals data."""
    if not self._is_fitted:
        raise RuntimeError("Model has not been fitted")
    
    # Compute post-fit residuals
    postfit_residuals = Residuals(self._selected_toas, self._postfit_model)
    
    # Convert to microseconds
    res_us = postfit_residuals.time_resids.to(u.us).value
    err_us = self._selected_toas.get_errors().to(u.us).value
    mjd = self._selected_toas.get_mjds().value
    
    # Calculate statistics
    rms_us = np.sqrt(np.mean(res_us**2))
    chi2 = postfit_residuals.chi2
    dof = len(res_us) - len(self._fitted_parameters)
    
    return {
        "mjd": mjd,
        "res": res_us,
        "err": err_us,
        "rms_us": rms_us,
        "chi2": chi2,
        "dof": dof,
        "reduced_chi2": chi2 / dof if dof > 0 else 0,
        "ntoa": len(res_us),
        "npar": len(self._fitted_parameters),
        "type": "postfit"
    }
```

**Success Criteria**:
- Post-fit residuals are computed correctly
- Residual switching works in GUI
- Statistics are accurate and comprehensive
- GUI updates reflect post-fit state

### Milestone 4: Model State Management (1 week)

**Goal**: Implement model state management and revert/reset functionality

**Technical Implementation**:
- Add model state saving and restoration
- Implement revert to pre-fit functionality
- Add reset to original state functionality
- Add undo/redo capabilities

**Key Methods**:
```python
def revert_to_prefit(self) -> None:
    """Revert to pre-fit state."""
    if not self._is_fitted:
        return
    
    # Restore pre-fit model
    self._model = copy.deepcopy(self._prefit_model)
    self._is_fitted = False
    
    # Recompute pre-fit residuals
    self.compute_prefit_residuals()
    
    # Emit signals
    self.modelStateChanged.emit("prefit")
    self.parameterValuesChanged.emit(self._get_parameter_values())

def reset_to_original(self) -> None:
    """Reset to original loaded state."""
    # Restore original model
    self._model = copy.deepcopy(self._original_model)
    self._is_fitted = False
    
    # Clear selection
    self.clear_selection()
    
    # Recompute pre-fit residuals
    self.compute_prefit_residuals()
    
    # Emit signals
    self.modelStateChanged.emit("prefit")
    self.parameterValuesChanged.emit(self._get_parameter_values())
```

**Success Criteria**:
- Model state is properly managed
- Revert functionality works correctly
- Reset functionality works correctly
- GUI reflects state changes
- No memory leaks or state corruption

## Technical Implementation Details

### PINT Integration Patterns

**Fitter Selection** (based on reference):
```python
# Determine fitter based on TOA type
def _select_fitter(self, toas: Any, fitter_name: str) -> str:
    """Select appropriate fitter based on TOA type and user selection."""
    if hasattr(toas, 'is_wideband') and toas.is_wideband:
        if fitter_name in wb_fitters:
            return fitter_name
        else:
            return "WidebandTOAFitter"  # Default wideband fitter
    else:
        if fitter_name in nb_fitters:
            return fitter_name
        else:
            return "GLSFitter"  # Default narrowband fitter
```

**Parameter Validation**:
```python
def _validate_parameters(self, selected_parameters: list[str]) -> bool:
    """Validate that selected parameters are fittable."""
    if not self._model:
        return False
    
    fittable_params = self._model.fittable_params
    for param in selected_parameters:
        if param not in fittable_params:
            logger.warning(f"Parameter {param} is not fittable")
            return False
    
    return True
```

**Error Handling**:
```python
def _handle_fit_error(self, error: Exception) -> None:
    """Handle fitting errors gracefully."""
    error_msg = str(error)
    logger.error(f"Fitting error: {error_msg}")
    
    # Categorize errors
    if "convergence" in error_msg.lower():
        self.fitFailed.emit("Fitting failed to converge. Try different parameters or fitter.")
    elif "singular" in error_msg.lower():
        self.fitFailed.emit("Singular matrix encountered. Check parameter selection.")
    else:
        self.fitFailed.emit(f"Fitting failed: {error_msg}")
```

### Signal Integration

**New Signals in PulsarModel**:
```python
# Fitting signals
fitCompleted = pyqtSignal(dict)  # Fit results
parameterValuesChanged = pyqtSignal(dict)  # Parameter value changes
modelStateChanged = pyqtSignal(str)  # "prefit" or "postfit"

# Statistics signals
statisticsUpdated = pyqtSignal(dict)  # Fit statistics
residualsTypeChanged = pyqtSignal(str)  # "prefit" or "postfit"
```

**Signal Connections in MainWindow**:
```python
def _connect_fitting_signals(self):
    """Connect fitting-related signals."""
    # PulsarModel signals
    self._model.fitCompleted.connect(self._on_fit_completed)
    self._model.parameterValuesChanged.connect(self._on_parameter_values_changed)
    self._model.modelStateChanged.connect(self._on_model_state_changed)
    
    # ProjectController signals
    self._project_controller.fitStarted.connect(self._on_fit_started)
    self._project_controller.fitCompleted.connect(self._on_fit_completed)
    self._project_controller.fitFailed.connect(self._on_fit_failed)
    self._project_controller.statisticsUpdated.connect(self._on_statistics_updated)
```

## File Specifications

### Files to Modify

1. **`pylk/core/models/pulsar.py`**
   - Add fitting methods and properties
   - Add new signals for fitting operations
   - Implement parameter state management
   - Add model state tracking

2. **`pylk/core/controllers/project.py`**
   - Replace placeholder methods with actual PINT calls
   - Add parameter validation and error handling
   - Implement fitter selection logic

3. **`pylk/gui/qt/widgets/main_window.py`**
   - Add signal connections for new fitting signals
   - Update status bar for fitting operations
   - Add error handling for fitting failures

4. **`pylk/gui/qt/widgets/plk_view.py`**
   - Add post-fit residual plotting
   - Add residual type switching
   - Update plot display for fitting state

### Files to Create

1. **`pylk/core/fitting/__init__.py`**
   - Fitting module initialization

2. **`pylk/core/fitting/fitter_registry.py`**
   - Fitter selection and validation logic
   - Fitter-specific configuration

3. **`pylk/core/fitting/statistics.py`**
   - Fit statistics calculation
   - Residual analysis utilities

## Testing Strategy

### Unit Tests

**PulsarModel Fitting Tests**:
```python
def test_fit_model_basic():
    """Test basic fitting functionality."""
    model = PulsarModel()
    model.load_mock_data()
    
    # Test fitting
    results = model.fit_model(["F0"], {"fitter": "GLSFitter"})
    
    assert results["success"] == True
    assert "statistics" in results
    assert model.is_fitted == True

def test_postfit_residuals():
    """Test post-fit residuals computation."""
    model = PulsarModel()
    model.load_mock_data()
    model.fit_model(["F0"], {"fitter": "GLSFitter"})
    
    residuals = model.get_postfit_residuals()
    
    assert residuals["type"] == "postfit"
    assert "mjd" in residuals
    assert "res" in residuals
    assert "err" in residuals
```

**ProjectController Integration Tests**:
```python
def test_perform_fit_integration():
    """Test complete fitting workflow."""
    controller = ProjectController()
    controller.open_mock_project()
    
    # Test fitting
    controller.perform_fit(["F0"], {"fitter": "GLSFitter"})
    
    # Verify signals were emitted
    assert controller.model.is_fitted == True
```

### Integration Tests

**GUI Integration Tests**:
```python
def test_fitting_gui_integration(qtbot):
    """Test fitting GUI integration."""
    window = MainWindow(testpulsar=True)
    qtbot.addWidget(window)
    
    # Test fit button
    fit_button = window.findChild(QPushButton, "fit_button")
    qtbot.mouseClick(fit_button, Qt.LeftButton)
    
    # Verify fitting started
    assert window.statusBar().currentMessage() == "Fitting..."
```

## Success Criteria

### Functional Requirements

- [ ] Users can select parameters and perform actual PINT fitting
- [ ] Post-fit residuals are computed and displayed
- [ ] Parameter values are updated after fitting
- [ ] Fit statistics are calculated and displayed
- [ ] Revert/reset functionality works correctly
- [ ] Error handling is comprehensive and user-friendly

### Technical Requirements

- [ ] All PINT operations are properly integrated
- [ ] Signal architecture is maintained and extended
- [ ] Error handling covers all PINT failure modes
- [ ] Memory usage is reasonable during fitting
- [ ] Performance is acceptable for typical datasets
- [ ] Code follows pylk's architecture patterns

### User Experience Requirements

- [ ] Fitting operations provide clear feedback
- [ ] Error messages are helpful and actionable
- [ ] GUI remains responsive during fitting
- [ ] Results are immediately visible after fitting
- [ ] State changes are clearly indicated

## Risk Assessment

### High Risk

- **PINT Integration Complexity**: PINT fitting can be complex with many edge cases
- **Error Handling**: PINT errors can be cryptic and need proper handling
- **Performance**: Fitting operations can be slow for large datasets

### Medium Risk

- **Signal Coordination**: Complex signal flow between multiple components
- **State Management**: Model state can become inconsistent if not managed carefully
- **Memory Usage**: Deep copying of models can use significant memory

### Mitigation Strategies

- **Comprehensive Testing**: Test with various datasets and edge cases
- **Error Categorization**: Categorize and handle different types of PINT errors
- **Progress Feedback**: Provide clear progress indicators during long operations
- **State Validation**: Validate model state before and after operations
- **Memory Management**: Use efficient copying strategies and cleanup

## Dependencies

### Internal Dependencies

- Existing GUI infrastructure (already implemented)
- PulsarModel basic functionality (already implemented)
- ProjectController signal architecture (already implemented)
- Mock data system for testing (already implemented)

### External Dependencies

- PINT package for fitting operations
- NumPy for numerical computations
- Astropy for unit conversions
- PyQt6 for signal handling

## Future Integration Notes

This implementation provides the foundation for advanced features:

1. **Advanced Fitting Options**: Custom fitter configurations, convergence criteria
2. **Parameter Constraints**: Parameter bounds and constraints
3. **Model Comparison**: Compare different models and fits
4. **Export Functionality**: Export fitted parameters and residuals
5. **Batch Processing**: Fit multiple datasets

## Conclusion

This feature proposal implements the core PINT fitting logic that transforms pylk from a plot viewer into a functional pulsar timing analysis tool. The implementation follows pylk's clean architecture principles while providing comprehensive error handling and user feedback.

The proposed implementation is designed to be robust, maintainable, and extensible, providing a solid foundation for future advanced features while maintaining the existing GUI infrastructure and user experience.
