---
title: PINT Fitting Logic Implementation
version: 2025-09-15 (UPDATED)
workflow_version: 2025-01-27
type: feature
status: proposed
priority: high
complexity: medium
estimated_effort: 1-2 weeks
---

# Feature Proposal: PINT Fitting Logic Implementation (UPDATED)

**Date**: 2025-01-27 (Updated: 2025-09-15)  
**Proposal Type**: Feature Implementation  
**Priority**: High  
**Estimated Effort**: 1-2 weeks (with test-first approach)  
**Complexity**: Medium (reduced due to existing backend system)  
**Development Approach**: Test-Driven Development (TDD)  

## Executive Summary

Implement the actual PINT fitting logic to connect the existing GUI infrastructure with PINT's pulsar timing analysis capabilities. This feature will transform pylk from a "plot viewer" into a fully functional pulsar timing analysis tool by implementing the core fitting operations that leverage the comprehensive pulsar backend system already in place.

**CRITICAL REQUIREMENT**: All Astropy units must be preserved throughout the entire application pipeline. Units must NEVER be removed from Astropy arrays except for the final plotting step using `.to().value`. Any use of `.value` without `.to()` is incorrect and violates the units preservation principle.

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

## Current State Analysis (Updated September 2025)

### ✅ **Implemented Infrastructure (Ready to Use)**

**Comprehensive Backend System**:
- ✅ **`BasePulsar`**: Abstract base class with thin interface design
- ✅ **`PintPulsar`**: Full PINT integration for real pulsar data
- ✅ **`MockPulsar`**: Fast, PINT-independent mock backend for testing
- ✅ **`PulsarModel`**: Unified interface for backend-agnostic usage
- ✅ **Units Preservation**: Comprehensive Astropy units handling throughout pipeline

**GUI Components**:
- ✅ `PlkFitBoxesWidget`: Parameter selection with hierarchical checkboxes
- ✅ `PlkActionsWidget`: Fit/Re-fit/Revert/Reset buttons
- ✅ `PlkFittingOptionsWidget`: Fitter selection, subtract mean, random models
- ✅ `PlkFitStatsWidget`: Statistics display and residual switching
- ✅ `MainWindow`: Integrated layout with all fitting widgets

**Signal Architecture**:
- ✅ `fitStarted`, `fitCompleted`, `fitFailed` signals defined
- ✅ `parametersChanged`, `statisticsUpdated` signals ready
- ✅ All GUI widgets connected to appropriate signals

**Testing Infrastructure**:
- ✅ 79+ comprehensive unit tests covering all backend classes
- ✅ Units validation tests ensuring proper Astropy units handling
- ✅ Performance tests comparing MockPulsar vs PintPulsar
- ✅ Integration tests for backend-agnostic functionality

### ❌ **Missing Implementation (Still Required)**

**ProjectController Fitting Logic**:
- ❌ `perform_fit()`: Still has placeholder implementation with TODO comments
- ❌ `perform_refit()`: Still has placeholder implementation
- ❌ `revert_fit()`: Still has placeholder implementation  
- ❌ `reset_fit()`: Still has placeholder implementation
- ❌ No actual PINT fitter integration in ProjectController
- ❌ No parameter selection validation
- ❌ No error handling for PINT operations

**PulsarModel Fitting Extensions**:
- ❌ No actual fitting methods (`fit_model()`, `get_postfit_residuals()`) - **NEEDS IMPLEMENTATION**
- ❌ No parameter state management (frozen/unfrozen) - **NEEDS IMPLEMENTATION**
- ❌ No model state tracking (pre-fit vs post-fit) - **NEEDS IMPLEMENTATION**
- ❌ No parameter value updates after fitting - **NEEDS IMPLEMENTATION**

## Proposed Solution

### Core Implementation Strategy

Leverage the existing comprehensive backend system and implement fitting logic that preserves units throughout the entire pipeline. The implementation will use the existing `BasePulsar` interface and backend-agnostic `PulsarModel` class.

#### 1. PulsarModel Fitting Extensions

**New Methods** (Units-Preserving):
```python
def fit_model(self, selected_parameters: list[str], fitting_options: dict[str, Any]) -> dict[str, Any]
def get_postfit_residuals(self) -> dict[str, Any]  # Returns quantities with units
def get_parameter_values(self) -> dict[str, Any]  # Returns quantities with units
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
def fit_statistics(self) -> dict[str, Any]  # All values preserve units
```

**New Signals**:
```python
fitCompleted = pyqtSignal(dict)  # Fit results with units
parameterValuesChanged = pyqtSignal(dict)  # Parameter changes with units
modelStateChanged = pyqtSignal(str)  # "prefit" or "postfit"
```

#### 2. ProjectController Fitting Implementation

**Replace Placeholder Methods** (Units-Preserving):
- `perform_fit()`: Implement actual PINT fitting using backend system
- `perform_refit()`: Implement re-fitting with current parameters
- `revert_fit()`: Implement revert to pre-fit state
- `reset_fit()`: Implement reset to original state

**New Methods**:
```python
def validate_parameters(self, selected_parameters: list[str]) -> bool
def get_available_fitters(self) -> list[str]
def get_fitting_options(self) -> dict[str, Any]
```

#### 3. Units Preservation Requirements

**CRITICAL**: All fitting operations must preserve Astropy units:

```python
# ✅ CORRECT: Preserve units throughout pipeline
def get_postfit_residuals(self) -> dict[str, Any]:
    residuals = self._pulsar.residuals.time_resids  # Quantity with units
    errors = self._pulsar.toas.get_errors()  # Quantity with units
    mjds = self._pulsar.toas.get_mjds()  # Quantity with units
    
    return {
        "mjd": mjds,  # Keep as Quantity
        "res": residuals,  # Keep as Quantity
        "err": errors,  # Keep as Quantity
        "rms_us": residuals.to(u.us).value,  # Only convert for display
        "type": "postfit"
    }

# ❌ WRONG: Never strip units from quantities
def get_postfit_residuals_wrong(self) -> dict[str, Any]:
    residuals = self._pulsar.residuals.time_resids.value  # WRONG!
    errors = self._pulsar.toas.get_errors().value  # WRONG!
    return {"res": residuals, "err": errors}  # Units lost!
```

#### 4. Backend-Agnostic Fitting Integration

**Leverage Existing Backend System**:
```python
# Use existing BasePulsar interface
def fit_model(self, selected_parameters: list[str], fitting_options: dict[str, Any]) -> dict[str, Any]:
    """Perform fitting using the existing backend system."""
    if not self._pulsar:
        raise RuntimeError("No pulsar data loaded")
    
    # Use backend's fit method (works with both PintPulsar and MockPulsar)
    fit_results = self._pulsar.fit(selected_parameters, **fitting_options)
    
    # Preserve units from backend
    return {
        "chi2": fit_results.get("chi2"),
        "reduced_chi2": fit_results.get("reduced_chi2"), 
        "dof": fit_results.get("dof"),
        "fitter": fit_results.get("fitter"),
        "success": True
    }
```

**Fitter Selection** (Backend-Agnostic):
```python
# Wideband fitters
wb_fitters = ["WidebandTOAFitter", "WidebandDownhillFitter", "WidebandLMFitter"]
# Narrowband fitters  
nb_fitters = ["WLSFitter", "GLSFitter", "PowellFitter", "DownhillWLSFitter", "DownhillGLSFitter"]

def _select_fitter(self, toas: Any, fitter_name: str) -> str:
    """Select appropriate fitter based on TOA type and user selection."""
    if hasattr(toas, 'is_wideband') and toas.is_wideband:
        return fitter_name if fitter_name in wb_fitters else "WidebandTOAFitter"
    else:
        return fitter_name if fitter_name in nb_fitters else "GLSFitter"
```

**Units-Preserving Fitting Workflow**:
```python
# 1. Get data with units preserved
mjds = self._pulsar.toas.get_mjds()  # Quantity with u.d
residuals = self._pulsar.residuals.time_resids  # Quantity with u.us
errors = self._pulsar.toas.get_errors()  # Quantity with u.us

# 2. Perform fit using backend
fit_results = self._pulsar.fit(selected_parameters, **fitting_options)

# 3. Return results with units preserved
return {
    "mjd": mjds,  # Keep as Quantity
    "res": residuals,  # Keep as Quantity  
    "err": errors,  # Keep as Quantity
    "statistics": fit_results
}
```

## Detailed Implementation Plan

### Milestone 1: Test-Driven Development Foundation (2-3 days) ⚠️ **CRITICAL FIRST STEP**

**Goal**: Implement comprehensive unit tests BEFORE any feature implementation

**Why Tests First**:
- **Units Preservation**: Critical for PINT development - tests ensure units are never lost
- **Backend Compatibility**: Tests verify both PintPulsar and MockPulsar work correctly
- **Regression Prevention**: Prevents breaking existing functionality
- **Design Validation**: Tests help design the API before implementation

**Technical Implementation**:
- Write comprehensive test suite for `PulsarModel.fit_model()` method
- Write tests for `get_postfit_residuals()` with units validation
- Write tests for parameter state management
- Write tests for model state tracking (pre-fit vs post-fit)
- Write integration tests for ProjectController fitting workflow
- **All tests must fail initially** - then implement to make them pass

**Key Methods** (Units-Preserving):
```python
def fit_model(self, selected_parameters: list[str], fitting_options: dict[str, Any]) -> dict[str, Any]:
    """Perform fitting using existing backend system with units preservation."""
    if not self._pulsar:
        raise RuntimeError("No pulsar data loaded")
    
    # Use existing backend fit method
    fit_results = self._pulsar.fit(selected_parameters, **fitting_options)
    
    # Update state
    self._is_fitted = True
    self._postfit_model = copy.deepcopy(self._pulsar.model)
    
    # Get residuals with units preserved
    residuals_data = self.get_postfit_residuals()
    
    # Emit signals with units
    self.fitCompleted.emit(fit_results)
    self.modelStateChanged.emit("postfit")
    
    return {
        "statistics": fit_results,
        "residuals": residuals_data,
        "success": True
    }

def get_postfit_residuals(self) -> dict[str, Any]:
    """Get post-fit residuals with units preserved."""
    if not self._is_fitted:
        raise RuntimeError("Model has not been fitted")
    
    # Get data with units preserved
    mjds = self._pulsar.toas.get_mjds()  # Quantity with u.d
    residuals = self._pulsar.residuals.time_resids  # Quantity with u.us
    errors = self._pulsar.toas.get_errors()  # Quantity with u.us
    
    return {
        "mjd": mjds,  # Keep as Quantity
        "res": residuals,  # Keep as Quantity
        "err": errors,  # Keep as Quantity
        "rms_us": residuals.to(u.us).value,  # Only convert for display
        "type": "postfit"
    }
```

**Success Criteria**:
- PulsarModel can perform actual PINT fitting
- Post-fit residuals are computed and available
- Parameter values are updated after fitting
- Model state is properly tracked
- All signals are emitted correctly

### Milestone 2: PulsarModel Fitting Implementation (2-3 days)

**Goal**: Implement core fitting methods in PulsarModel using test-driven development

**Technical Implementation**:
- Implement `fit_model()` method to pass all tests from Milestone 1
- Implement `get_postfit_residuals()` method with units preservation
- Implement parameter state management (frozen/unfrozen)
- Implement model state tracking (pre-fit vs post-fit)
- Ensure all tests pass with both PintPulsar and MockPulsar backends

### Milestone 3: ProjectController Integration (1-2 days)

**Goal**: Replace placeholder methods with actual backend calls

**Technical Implementation**:
- Replace placeholder methods (lines 142-164) with actual PulsarModel calls
- Add parameter validation if needed
- Implement fitter selection logic using existing backend system
- Add comprehensive error handling for backend operations
- Ensure all integration tests pass

**Key Methods** (Units-Preserving):
```python
def perform_fit(self, selected_parameters: list[str], fitting_options: dict[str, Any]) -> None:
    """Perform fitting operation with selected parameters and options.
    
    CURRENT STATE: Has placeholder implementation with TODO comments (lines 142-164)
    NEEDS: Replace placeholder with actual PulsarModel.fit_model() calls
    """
    if not self.is_active():
        self.fitFailed.emit("No active project to fit")
        return
    
    try:
        self.fitStarted.emit()
        self.fitProgress.emit("Starting fit...")
        
        # TODO: Add parameter validation if needed
        # TODO: Replace current simulation with actual backend fitting
        
        # CURRENT IMPLEMENTATION (lines 142-164):
        # - Simulates parameter changes
        # - Simulates statistics update  
        # - Emits signals with mock data
        
        # NEEDS TO BE REPLACED WITH:
        # fit_results = self._model.fit_model(selected_parameters, fitting_options)
        # self.statisticsUpdated.emit(fit_results["statistics"])
        # self.parametersChanged.emit(fit_results.get("parameter_changes", {}))
        
    except Exception as e:
        self.fitFailed.emit(f"Fitting failed: {str(e)}")

# Note: _validate_parameters method does not exist in current ProjectController
# This would need to be implemented if parameter validation is required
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

1. **`pylk/core/models/pulsar.py`** ⚠️ **NEEDS IMPLEMENTATION**
   - Add fitting methods (`fit_model`, `get_postfit_residuals`, etc.)
   - Add new signals for fitting operations
   - Implement parameter state management
   - Add model state tracking
   - **Current state**: Only has basic loading and backend management

2. **`pylk/core/controllers/project.py`** ⚠️ **NEEDS IMPLEMENTATION**
   - Replace placeholder methods (lines 142-164) with actual backend calls
   - Add parameter validation if needed
   - Implement fitter selection logic
   - **Current state**: Has placeholder implementation with TODO comments

3. **`pylk/gui/qt/widgets/main_window.py`** ✅ **ALREADY IMPLEMENTED**
   - Signal connections already exist
   - Status bar already implemented
   - Error handling already implemented

4. **`pylk/gui/qt/widgets/plk_view.py`** ✅ **ALREADY IMPLEMENTED**
   - Add post-fit residual plotting (units-preserving)
   - Add residual type switching
   - Update plot display for fitting state

### Files to Reference (No Modification Required)

1. **`pylk/core/models/base_pulsar.py`** ✅ Already implemented
   - Provides `fit()` method for backend-agnostic fitting
   - Handles units preservation automatically

2. **`pylk/core/models/pint_pulsar.py`** ✅ Already implemented
   - Full PINT integration with units preservation
   - Implements `BasePulsar` interface

3. **`pylk/core/models/mock_pulsar.py`** ✅ Already implemented
   - Fast mock backend for testing
   - Implements `BasePulsar` interface

4. **`pylk/core/test_data/pulsar_test_data.py`** ✅ Already implemented
   - Test data for PINT compatibility
   - String-based test data definitions

## Testing Strategy

### ⚠️ **CRITICAL: Test-Driven Development Approach**

**Why Tests First for PINT Development**:
- **Units Preservation**: Tests ensure units are never accidentally removed
- **Backend Compatibility**: Tests verify both PintPulsar and MockPulsar work identically
- **Regression Prevention**: Prevents breaking existing 79+ test suite
- **API Design**: Tests help design clean, consistent API before implementation
- **Confidence**: Red/Green/Refactor cycle ensures robust implementation

### Existing Test Infrastructure (Leverage)

**Comprehensive Backend Tests** ✅ Already implemented:
- 79+ unit tests covering all backend classes
- Units validation tests ensuring proper Astropy units handling
- Performance tests comparing MockPulsar vs PintPulsar
- Integration tests for backend-agnostic functionality

### New Tests Required (Implement FIRST - Milestone 1)

**Test-First Workflow**:
1. **Write Tests First**: All tests must be written before any implementation
2. **Tests Must Fail**: Initial test run should show all new tests failing (Red)
3. **Implement to Pass**: Write minimal code to make tests pass (Green)
4. **Refactor**: Improve code while keeping tests green (Refactor)
5. **Repeat**: Continue this cycle for each feature

**PulsarModel Fitting Tests** (Units-Preserving):
```python
def test_fit_model_basic():
    """Test basic fitting functionality with units preservation."""
    model = PulsarModel(backend="mock")
    model.load_mock_data()
    
    # Test fitting
    results = model.fit_model(["F0"], {"fitter": "GLSFitter"})
    
    assert results["success"] == True
    assert "statistics" in results
    assert model.is_fitted == True

def test_postfit_residuals_units():
    """Test post-fit residuals computation preserves units."""
    model = PulsarModel(backend="mock")
    model.load_mock_data()
    model.fit_model(["F0"], {"fitter": "GLSFitter"})
    
    residuals = model.get_postfit_residuals()
    
    assert residuals["type"] == "postfit"
    assert hasattr(residuals["mjd"], "unit")  # Should have units
    assert hasattr(residuals["res"], "unit")  # Should have units
    assert hasattr(residuals["err"], "unit")  # Should have units

def test_units_preservation_throughout_pipeline():
    """Test that units are preserved throughout the entire fitting pipeline."""
    model = PulsarModel(backend="pint")
    # Load using StringIO for string content
    from io import StringIO
    par_file = StringIO(SIMPLE_PULSAR_PAR)
    tim_file = StringIO(SIMPLE_PULSAR_TIM)
    model.load(par_file, tim_file)
    
    # Get pre-fit data with units
    prefit_data = model.compute_prefit_residuals()
    assert hasattr(prefit_data["mjd"], "unit")
    
    # Perform fit
    model.fit_model(["F0"], {"fitter": "GLSFitter"})
    
    # Get post-fit data with units
    postfit_data = model.get_postfit_residuals()
    assert hasattr(postfit_data["mjd"], "unit")
    assert hasattr(postfit_data["res"], "unit")
    assert hasattr(postfit_data["err"], "unit")
```

**ProjectController Integration Tests**:
```python
def test_perform_fit_integration():
    """Test complete fitting workflow with units preservation."""
    controller = ProjectController()
    controller.open_mock_project()
    
    # Test fitting
    controller.perform_fit(["F0"], {"fitter": "GLSFitter"})
    
    # Verify signals were emitted
    assert controller.model.is_fitted == True

def test_units_preservation_in_project_controller():
    """Test that ProjectController preserves units in signals."""
    controller = ProjectController()
    controller.open_mock_project()
    
    # Capture emitted signals
    statistics_data = None
    def capture_statistics(data):
        nonlocal statistics_data
        statistics_data = data
    
    controller.statisticsUpdated.connect(capture_statistics)
    
    # Perform fit
    controller.perform_fit(["F0"], {"fitter": "GLSFitter"})
    
    # Verify units are preserved in emitted data
    assert statistics_data is not None
    # Check that any quantities in statistics have units
```

### Integration Tests

**GUI Integration Tests**:
```python
def test_fitting_gui_integration(qtbot):
    """Test fitting GUI integration with units preservation."""
    window = MainWindow(testpulsar=True)
    qtbot.addWidget(window)
    
    # Test fit button
    fit_button = window.findChild(QPushButton, "fit_button")
    qtbot.mouseClick(fit_button, Qt.LeftButton)
    
    # Verify fitting started
    assert window.statusBar().currentMessage() == "Fitting..."
```

## Success Criteria

### ⚠️ **CRITICAL: Test-First Development Requirements**

- [ ] **All tests written BEFORE implementation** (Milestone 1)
- [ ] **Tests initially fail** (Red phase) - proves tests are meaningful
- [ ] **Implementation makes tests pass** (Green phase)
- [ ] **Code refactored while maintaining green tests** (Refactor phase)
- [ ] **100% test coverage** for all new fitting functionality
- [ ] **Units preservation tests** ensure no units are ever lost

### Functional Requirements

- [ ] Users can select parameters and perform actual PINT fitting
- [ ] Post-fit residuals are computed and displayed
- [ ] Parameter values are updated after fitting
- [ ] Fit statistics are calculated and displayed
- [ ] Revert/reset functionality works correctly
- [ ] Error handling is comprehensive and user-friendly

### Technical Requirements

- [ ] **CRITICAL**: All Astropy units are preserved throughout the entire pipeline
- [ ] **CRITICAL**: No use of `.value` without `.to()` except for final plotting
- [ ] All backend operations are properly integrated using existing `BasePulsar` interface
- [ ] Signal architecture is maintained and extended
- [ ] Error handling covers all backend failure modes
- [ ] Memory usage is reasonable during fitting
- [ ] Performance is acceptable for typical datasets
- [ ] Code follows pylk's architecture patterns

### Units Preservation Requirements

- [ ] **CRITICAL**: All physical quantities maintain Astropy units from data loading to fitting
- [ ] **CRITICAL**: Units are only converted using `.to().value` for plotting display
- [ ] **CRITICAL**: No units are stripped from quantities during fitting operations
- [ ] **CRITICAL**: All signals emit data with proper units
- [ ] **CRITICAL**: GUI plotting functions convert units only at display time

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

### Internal Dependencies (All Available)

- ✅ **Comprehensive Backend System**: `BasePulsar`, `PintPulsar`, `MockPulsar` (fully implemented)
- ✅ **GUI Infrastructure**: All fitting widgets and signal architecture (fully implemented)
- ✅ **PulsarModel**: Unified interface for backend-agnostic usage (fully implemented)
- ✅ **ProjectController**: Signal architecture and placeholder methods (partially implemented)
- ✅ **Testing Infrastructure**: 79+ comprehensive tests (fully implemented)
- ✅ **Units Handling**: Comprehensive Astropy units preservation (fully implemented)

### External Dependencies

- ✅ **PINT package**: For fitting operations (already integrated)
- ✅ **NumPy**: For numerical computations (already integrated)
- ✅ **Astropy**: For unit conversions and preservation (already integrated)
- ✅ **PyQt6**: For signal handling (already integrated)

## Future Integration Notes

This implementation provides the foundation for advanced features:

1. **Advanced Fitting Options**: Custom fitter configurations, convergence criteria
2. **Parameter Constraints**: Parameter bounds and constraints
3. **Model Comparison**: Compare different models and fits
4. **Export Functionality**: Export fitted parameters and residuals
5. **Batch Processing**: Fit multiple datasets

## Conclusion

This updated feature proposal implements the core PINT fitting logic that transforms pylk from a plot viewer into a functional pulsar timing analysis tool. The implementation leverages the comprehensive backend system already in place and follows pylk's clean architecture principles while providing comprehensive error handling and user feedback.

**Key Advantages of Current Approach**:
- **Test-First Development**: Ensures robust implementation with comprehensive test coverage
- **Reduced Scope**: 1-2 weeks instead of 2-3 weeks due to existing infrastructure
- **Units Preservation**: Critical requirement ensures data integrity throughout pipeline
- **Backend Agnostic**: Works with both PINT and Mock backends seamlessly
- **Comprehensive Testing**: Leverages existing 79+ test suite + new TDD tests
- **Clean Architecture**: Uses existing `BasePulsar` interface

**Critical Success Factor**: The units preservation requirement is non-negotiable. All Astropy units must be preserved throughout the entire application pipeline, with units only converted using `.to().value` for final plotting display.

The proposed implementation is designed to be robust, maintainable, and extensible, providing a solid foundation for future advanced features while maintaining the existing GUI infrastructure and user experience.
