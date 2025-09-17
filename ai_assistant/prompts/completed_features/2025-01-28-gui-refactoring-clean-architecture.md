# GUI Refactoring: Clean Architecture Implementation

**Date**: 2025-09-16  
**Author**: Proposal Writer  
**Status**: Proposed  
**Priority**: High  
**Estimated Effort**: 1-2 weeks  

## Executive Summary

The current GUI implementation suffers from code duplication, mixed concerns, and tight coupling that makes maintenance difficult. This proposal outlines a focused refactoring to eliminate code duplication while maintaining the existing functionality and design patterns.

## Problem Statement

### Current Architecture Analysis

#### Current UML Class Diagram
```mermaid
classDiagram
    class MainWindow {
        -canvas: PlkView
        -parameter_panel: ParameterSelectionWidget
        -project_controller: ProjectController
        +_on_parameter_changed()
        +_update_plot_after_fit()
        +_update_plot_after_parameter_change()
        +_ensure_posepoch_for_astrometry()
    }
    
    class ProjectController {
        -_model: PulsarModel
        +perform_fit()
        +perform_refit()
    }
    
    class PulsarModel {
        -_pulsar: BasePulsar
        -_is_fitted: bool
        -_prefit_model: Any
        -_postfit_model: Any
        +fit_model()
        +get_prefit_residuals()
        +get_postfit_residuals()
        +_ensure_posepoch_for_astrometry()
    }
    
    class PlkView {
        +on_residuals_changed()
        +_update_plot_with_selection()
    }
    
    class ParameterSelectionWidget {
        +get_selected_parameters()
    }
    
    MainWindow --> ProjectController
    MainWindow --> PlkView
    MainWindow --> ParameterSelectionWidget
    ProjectController --> PulsarModel
    MainWindow --> PulsarModel : "Direct access to _pulsar"
```

#### Current Issues Identified

1. **Code Duplication in Plot Updates**
   - `_update_plot_after_fit()` and `_update_plot_after_parameter_change()` contain nearly identical logic
   - Both methods have the same error handling, validation, and selection update patterns
   - Duplicated residual data source selection logic

2. **Mixed Concerns in PulsarModel**
   - `_ensure_posepoch_for_astrometry()` is GUI-specific logic in a supposedly GUI-agnostic model
   - Model contains UI-specific parameter validation logic

3. **Tight Coupling**
   - `MainWindow` directly accesses `_pulsar` private attributes
   - Business logic mixed with presentation logic
   - Hard to test and maintain

4. **Inconsistent Data Flow**
   - Different methods use different residual sources (`get_prefit_residuals()` vs `get_postfit_residuals()`)
   - No clear pattern for when to use which data source
   - Confusing state management

## Proposed Solution

### Proposed Architecture

#### Proposed UML Class Diagram
```mermaid
classDiagram
    class MainWindow {
        -canvas: PlkView
        -parameter_panel: ParameterSelectionWidget
        -project_controller: ProjectController
        +_on_parameter_changed()
        +_on_fit_completed()
        +_update_plot()
        +_ensure_posepoch_for_astrometry()
    }
    
    class ProjectController {
        -_model: PulsarModel
        +perform_fit()
        +perform_refit()
    }
    
    class PulsarModel {
        -_pulsar: BasePulsar
        -_is_fitted: bool
        -_prefit_model: Any
        -_postfit_model: Any
        +fit_model()
        +get_prefit_residuals()
        +get_postfit_residuals()
        +get_current_residuals()
    }
    
    class PlkView {
        +on_residuals_changed()
        +_update_plot_with_selection()
    }
    
    class ParameterSelectionWidget {
        +get_selected_parameters()
    }
    
    MainWindow --> ProjectController
    MainWindow --> PlkView
    MainWindow --> ParameterSelectionWidget
    ProjectController --> PulsarModel
    MainWindow --> PulsarModel : "Clean interface"
```

### Core Principle: Extract Common Logic, Not Architecture

**Key Insight**: The current architecture is sound. We need to eliminate duplication without changing the fundamental design patterns.

### Specific Changes

#### 1. Extract Common Plot Update Logic

**File**: `pylk/gui/qt/widgets/main_window.py`

**Current Duplication Analysis**:

The two methods contain nearly identical code with only minor differences:

```python
# _update_plot_after_fit() - lines 691-727 (36 lines)
def _update_plot_after_fit(self) -> None:
    """Update the plot after fitting is completed."""
    if not self._project_controller.is_active():
        return

    model = self._project_controller._model
    if not hasattr(model, "_pulsar") or not model._pulsar:
        return

    try:
        # Get post-fit residuals if available
        if model.is_fitted and hasattr(model, "get_postfit_residuals"):
            residuals_data = model.get_postfit_residuals()
        else:
            # Fall back to pre-fit residuals
            residuals_data = model.get_prefit_residuals()

        # Update the plot if canvas is available
        if hasattr(self, "canvas") and self.canvas and residuals_data:
            if hasattr(self.canvas, "on_residuals_changed"):
                self.canvas.on_residuals_changed(residuals_data)
                logger.debug("Updated plot after fitting completion")

            # Also update selection if available
            if hasattr(model, "_selected_mask") and model._selected_mask is not None:
                if hasattr(self.canvas, "_update_plot_with_selection"):
                    self.canvas._update_plot_with_selection(
                        model._selected_mask, residuals_data
                    )
                    logger.debug("Updated plot selection after fitting completion")

    except Exception as e:
        logger.error(f"Failed to update plot after fitting: {e}")

# _update_plot_after_parameter_change() - lines 838-870 (32 lines)
def _update_plot_after_parameter_change(self) -> None:
    """Update the plot after parameter state changes."""
    if not self._project_controller.is_active():
        return

    model = self._project_controller._model
    if not hasattr(model, "_pulsar") or not model._pulsar:
        return

    try:
        # Get current residuals data and update the plot
        if hasattr(self, "canvas") and self.canvas:
            # Get current residuals data
            residuals_data = model.get_prefit_residuals()
            if residuals_data and hasattr(self.canvas, "on_residuals_changed"):
                self.canvas.on_residuals_changed(residuals_data)
                logger.debug("Updated plot after parameter state change")

            # Also update selection if available (same logic as _update_plot_after_fit)
            if hasattr(model, "_selected_mask") and model._selected_mask is not None:
                if hasattr(self.canvas, "_update_plot_with_selection"):
                    self.canvas._update_plot_with_selection(
                        model._selected_mask, residuals_data
                    )
                    logger.debug("Updated plot selection after parameter change")

    except Exception as e:
        logger.error(f"Failed to update plot after parameter change: {e}")
```

**Duplication Metrics**:
- **Total Lines**: 68 lines of nearly identical code
- **Duplicated Logic**: Validation, error handling, plot update, selection update
- **Only Difference**: Data source selection (postfit vs prefit)

**Proposed Solution**:
```python
def _update_plot(self, use_postfit: bool = False) -> None:
    """Unified plot update method with consistent logic."""
    if not self._project_controller.is_active():
        return

    model = self._project_controller._model
    if not hasattr(model, "_pulsar") or not model._pulsar:
        return

    try:
        # Get residuals data based on context
        if use_postfit and model.is_fitted and hasattr(model, "get_postfit_residuals"):
            residuals_data = model.get_postfit_residuals()
        else:
            residuals_data = model.get_prefit_residuals()

        # Update plot
        if hasattr(self, "canvas") and self.canvas and residuals_data:
            if hasattr(self.canvas, "on_residuals_changed"):
                self.canvas.on_residuals_changed(residuals_data)
                logger.debug("Updated plot")

            # Update selection if available
            if hasattr(model, "_selected_mask") and model._selected_mask is not None:
                if hasattr(self.canvas, "_update_plot_with_selection"):
                    self.canvas._update_plot_with_selection(
                        model._selected_mask, residuals_data
                    )
                    logger.debug("Updated plot selection")

    except Exception as e:
        logger.error(f"Failed to update plot: {e}")

def _update_plot_after_fit(self) -> None:
    """Update plot after fitting - uses postfit residuals."""
    self._update_plot(use_postfit=True)

def _update_plot_after_parameter_change(self) -> None:
    """Update plot after parameter change - uses prefit residuals."""
    self._update_plot(use_postfit=False)
```

**Benefits**:
- Eliminates ~40 lines of duplicated code
- Single source of truth for plot update logic
- Clear parameter to control data source
- Maintains existing method signatures

#### 2. Move GUI-Specific Logic from PulsarModel

**File**: `pylk/core/models/pulsar.py`

**Current Issue - Mixed Concerns**:

The `PulsarModel` class is supposed to be GUI-agnostic but contains GUI-specific logic:

```python
# Lines 813-850 in pylk/core/models/pulsar.py
def _ensure_posepoch_for_astrometry(self) -> None:
    """Ensure POSEPOCH is defined when fitting astrometric parameters.

    PINT requires POSEPOCH to be defined when fitting proper motion parameters
    (PMRA, PMDEC) or parallax (PX). If not defined, it defaults to PEPOCH.
    Similar epoch parameters include PEPOCH (pulse epoch) and DMEPOCH (dispersion measure epoch).
    """
    if not self._pulsar or not self._pulsar.model:
        return

    model = self._pulsar.model

    # Check if we have astrometric parameters that are free
    astrometric_params = ["PMRA", "PMDEC", "PX"]
    has_free_astrometric = any(
        param_name in model.free_params for param_name in astrometric_params
    )

    if has_free_astrometric:
        # Check if POSEPOCH is defined
        if not hasattr(model, "POSEPOCH") or model.POSEPOCH.quantity is None:
            # Set POSEPOCH to PEPOCH if available
            if hasattr(model, "PEPOCH") and model.PEPOCH.quantity is not None:
                try:
                    from pint.models.parameter import floatParameter
                    from pint.models.timing_model import TimingModel
                    
                    # Create POSEPOCH parameter with PEPOCH value
                    posepoch = floatParameter(
                        name="POSEPOCH",
                        value=model.PEPOCH.quantity.value,
                        units=model.PEPOCH.units,
                        description="Position epoch",
                        frozen=True
                    )
                    
                    # Add to model
                    model.add_param(posepoch, setup=True)
                    logger.debug(f"Set POSEPOCH = {model.PEPOCH.quantity.value} for astrometric fitting")
                    
                except Exception as e:
                    logger.warning(f"Failed to set POSEPOCH: {e}")
                    # Try to set it directly
                    try:
                        model.POSEPOCH.value = model.PEPOCH.value
                        model.POSEPOCH.frozen = True
                        logger.debug(f"Set POSEPOCH = {model.PEPOCH.value} for astrometric fitting")
                    except Exception as e2:
                        logger.error(f"Failed to set POSEPOCH directly: {e2}")
```

**Problems with Current Implementation**:
1. **GUI-Specific Logic**: This method is called from GUI parameter change handlers
2. **Model Layer Violation**: PulsarModel should not contain UI-specific parameter validation
3. **Tight Coupling**: Model knows about GUI parameter states (`free_params`)
4. **Hard to Test**: GUI logic mixed with model logic makes unit testing difficult

**Proposed Solution**:
Move `_ensure_posepoch_for_astrometry()` to `MainWindow` class where it belongs.

**File**: `pylk/gui/qt/widgets/main_window.py`

```python
def _ensure_posepoch_for_astrometry(self, model: PulsarModel) -> None:
    """Ensure POSEPOCH is defined when fitting astrometric parameters.
    
    This is GUI-specific logic that should not be in the model layer.
    Similar epoch parameters include PEPOCH (pulse epoch) and DMEPOCH (dispersion measure epoch).
    """
    if not model._pulsar or not model._pulsar.model:
        return

    pint_model = model._pulsar.model
    astrometric_params = ["PMRA", "PMDEC", "PX"]
    has_free_astrometric = any(
        param_name in pint_model.free_params for param_name in astrometric_params
    )

    if has_free_astrometric:
        if not hasattr(pint_model, "POSEPOCH") or pint_model.POSEPOCH.quantity is None:
            if hasattr(pint_model, "PEPOCH") and pint_model.PEPOCH.quantity is not None:
                pint_model.POSEPOCH.value = pint_model.PEPOCH.value
                pint_model.POSEPOCH.frozen = True
                logger.debug(f"Set POSEPOCH = {pint_model.PEPOCH.value} for astrometric fitting")
```

**Update parameter change handler**:
```python
def _on_parameter_changed(self, parameter_name: str, is_checked: bool) -> None:
    """Handle parameter changed signal from parameter panel."""
    # ... existing validation ...
    
    # Handle astrometric parameters that need POSEPOCH
    if is_checked and parameter_name in ['PMRA', 'PMDEC', 'PX']:
        self._ensure_posepoch_for_astrometry(model)
    
    # ... rest of method ...
```

#### 3. Simplify Residual Data Source Selection

**Current Issue**: Inconsistent logic for choosing prefit vs postfit residuals.

**Proposed Solution**: Create a clear method in PulsarModel for current residuals.

**File**: `pylk/core/models/pulsar.py`

```python
def get_current_residuals(self) -> dict[str, Any]:
    """Get current residuals based on model state.
    
    Returns postfit residuals if fitted, otherwise prefit residuals.
    This provides a consistent data source for the GUI.
    """
    if self._is_fitted and hasattr(self, 'get_postfit_residuals'):
        return self.get_postfit_residuals()
    else:
        return self.get_prefit_residuals()
```

**Update MainWindow**:
```python
def _update_plot(self, use_postfit: bool = False) -> None:
    """Unified plot update method with consistent logic."""
    # ... validation ...
    
    # Get residuals data based on context
    if use_postfit:
        residuals_data = model.get_postfit_residuals()
    else:
        residuals_data = model.get_current_residuals()  # Clearer than get_prefit_residuals()
    
    # ... rest of method ...
```

## Implementation Plan

### Phase 1: Extract Common Plot Logic (2-3 days)

#### Step 1.1: Create `_update_plot()` method
**Location**: `pylk/gui/qt/widgets/main_window.py` line ~690
**Action**: Add new method before existing `_update_plot_after_fit()` method

```python
def _update_plot(self, use_postfit: bool = False) -> None:
    """Unified plot update method with consistent logic.
    
    Args:
        use_postfit: If True, use postfit residuals; otherwise use current residuals
    """
    if not self._project_controller.is_active():
        return

    model = self._project_controller._model
    if not hasattr(model, "_pulsar") or not model._pulsar:
        return

    try:
        # Get residuals data based on context
        if use_postfit and model.is_fitted and hasattr(model, "get_postfit_residuals"):
            residuals_data = model.get_postfit_residuals()
        else:
            residuals_data = model.get_prefit_residuals()

        # Update plot
        if hasattr(self, "canvas") and self.canvas and residuals_data:
            if hasattr(self.canvas, "on_residuals_changed"):
                self.canvas.on_residuals_changed(residuals_data)
                logger.debug("Updated plot")

            # Update selection if available
            if hasattr(model, "_selected_mask") and model._selected_mask is not None:
                if hasattr(self.canvas, "_update_plot_with_selection"):
                    self.canvas._update_plot_with_selection(
                        model._selected_mask, residuals_data
                    )
                    logger.debug("Updated plot selection")

    except Exception as e:
        logger.error(f"Failed to update plot: {e}")
```

#### Step 1.2: Update existing methods
**Location**: `pylk/gui/qt/widgets/main_window.py` lines 691-727 and 838-870
**Action**: Replace method bodies with calls to `_update_plot()`

```python
def _update_plot_after_fit(self) -> None:
    """Update plot after fitting - uses postfit residuals."""
    self._update_plot(use_postfit=True)

def _update_plot_after_parameter_change(self) -> None:
    """Update plot after parameter change - uses prefit residuals."""
    self._update_plot(use_postfit=False)
```

#### Step 1.3: Add unit tests
**File**: `tests/test_main_window_plot_updates.py`
**Action**: Create comprehensive test suite

### Phase 2: Move GUI Logic (1-2 days)

#### Step 2.1: Move `_ensure_posepoch_for_astrometry()` to MainWindow
**From**: `pylk/core/models/pulsar.py` lines 813-850
**To**: `pylk/gui/qt/widgets/main_window.py` (new method)
**Action**: Copy method and update parameter handling

#### Step 2.2: Update parameter change handler
**Location**: `pylk/gui/qt/widgets/main_window.py` `_on_parameter_changed()` method
**Action**: Add astrometric parameter handling

#### Step 2.3: Remove method from PulsarModel
**Location**: `pylk/core/models/pulsar.py` lines 813-850
**Action**: Delete the entire method

### Phase 3: Simplify Data Source Selection (1 day)

#### Step 3.1: Add `get_current_residuals()` to PulsarModel
**Location**: `pylk/core/models/pulsar.py` (new method)
**Action**: Add method after existing residual methods

```python
def get_current_residuals(self) -> dict[str, Any]:
    """Get current residuals based on model state.
    
    Returns postfit residuals if fitted, otherwise prefit residuals.
    This provides a consistent data source for the GUI.
    """
    if self._is_fitted and hasattr(self, 'get_postfit_residuals'):
        return self.get_postfit_residuals()
    else:
        return self.get_prefit_residuals()
```

#### Step 3.2: Update MainWindow to use new method
**Location**: `pylk/gui/qt/widgets/main_window.py` `_update_plot()` method
**Action**: Replace `get_prefit_residuals()` with `get_current_residuals()`

### Phase 4: Cleanup and Documentation (1 day)

#### Step 4.1: Remove duplicated code
**Action**: Verify no remaining duplicated logic

#### Step 4.2: Update docstrings
**Action**: Ensure all new methods have proper documentation

#### Step 4.3: Add integration tests
**Action**: Test complete workflows

#### Step 4.4: Performance verification
**Action**: Ensure plot updates remain fast

## Testing Strategy

### Unit Tests

#### 1. Plot Update Logic Tests
**File**: `tests/test_main_window_plot_updates.py`

```python
class TestMainWindowPlotUpdates:
    def test_update_plot_with_prefit_residuals(self):
        """Test plot update with prefit residuals."""
        window = MainWindow()
        # Mock model and canvas
        # Test _update_plot(use_postfit=False)
        
    def test_update_plot_with_postfit_residuals(self):
        """Test plot update with postfit residuals."""
        window = MainWindow()
        # Mock fitted model and canvas
        # Test _update_plot(use_postfit=True)
        
    def test_update_plot_with_selection(self):
        """Test plot update with selection mask."""
        window = MainWindow()
        # Mock model with selection mask
        # Test selection update logic
        
    def test_update_plot_error_handling(self):
        """Test plot update error handling."""
        window = MainWindow()
        # Mock model that raises exceptions
        # Test error handling and logging
        
    def test_units_preservation_in_plot_updates(self):
        """Test that plot updates preserve units throughout pipeline."""
        from astropy import units as u
        import numpy as np
        
        window = MainWindow()
        model = Mock()  # Mock PulsarModel
        
        # Mock residuals with units
        residuals_data = {
            'mjd': np.array([50000.0, 50001.0]) * u.d,
            'res': np.array([0.1, 0.2]) * u.us,
            'err': np.array([0.01, 0.02]) * u.us,
            'type': 'prefit',
            'n': 2,
            'rms_us': 0.0
        }
        
        model.get_prefit_residuals.return_value = residuals_data
        model.is_fitted = False
        window._project_controller = Mock()
        window._project_controller.is_active.return_value = True
        window._project_controller._model = model
        
        # Mock canvas
        canvas = Mock()
        window.canvas = canvas
        
        # Test plot update
        window._update_plot(use_postfit=False)
        
        # Verify units are preserved in residuals data
        assert hasattr(residuals_data['mjd'], 'unit')
        assert hasattr(residuals_data['res'], 'unit')
        assert hasattr(residuals_data['err'], 'unit')
        
        # Verify canvas received data with units
        canvas.on_residuals_changed.assert_called_once()
        call_args = canvas.on_residuals_changed.call_args[0][0]
        assert hasattr(call_args['mjd'], 'unit')
        assert hasattr(call_args['res'], 'unit')
        assert hasattr(call_args['err'], 'unit')
        
    def test_units_preservation_with_postfit_residuals(self):
        """Test units preservation with postfit residuals."""
        from astropy import units as u
        import numpy as np
        
        window = MainWindow()
        model = Mock()
        
        # Mock postfit residuals with units
        postfit_data = {
            'mjd': np.array([50000.0, 50001.0]) * u.d,
            'res': np.array([0.05, 0.15]) * u.us,
            'err': np.array([0.01, 0.02]) * u.us,
            'type': 'postfit',
            'n': 2,
            'rms_us': 0.0
        }
        
        model.get_postfit_residuals.return_value = postfit_data
        model.is_fitted = True
        window._project_controller = Mock()
        window._project_controller.is_active.return_value = True
        window._project_controller._model = model
        
        canvas = Mock()
        window.canvas = canvas
        
        # Test plot update with postfit
        window._update_plot(use_postfit=True)
        
        # Verify units are preserved
        call_args = canvas.on_residuals_changed.call_args[0][0]
        assert hasattr(call_args['mjd'], 'unit')
        assert hasattr(call_args['res'], 'unit')
        assert hasattr(call_args['err'], 'unit')
```

#### 2. Astrometric Parameter Logic Tests
**File**: `tests/test_main_window_astrometric_logic.py`

```python
class TestMainWindowAstrometricLogic:
    def test_ensure_posepoch_for_astrometry_with_pmra(self):
        """Test POSEPOCH setting when PMRA is free."""
        window = MainWindow()
        # Mock model with free PMRA parameter
        # Test POSEPOCH creation
        
    def test_ensure_posepoch_for_astrometry_with_pmdec(self):
        """Test POSEPOCH setting when PMDEC is free."""
        window = MainWindow()
        # Mock model with free PMDEC parameter
        # Test POSEPOCH creation
        
    def test_ensure_posepoch_for_astrometry_no_astrometric(self):
        """Test no POSEPOCH setting when no astrometric parameters are free."""
        window = MainWindow()
        # Mock model without free astrometric parameters
        # Test no POSEPOCH creation
        
    def test_epoch_parameter_handling(self):
        """Test handling of various epoch parameters (POSEPOCH, PEPOCH, DMEPOCH)."""
        window = MainWindow()
        # Mock model with different epoch parameters
        # Test that POSEPOCH, PEPOCH, and DMEPOCH are handled appropriately
```

#### 3. Residual Data Source Tests
**File**: `tests/test_pulsar_model_residuals.py`

```python
class TestPulsarModelResiduals:
    def test_get_current_residuals_prefit(self):
        """Test get_current_residuals returns prefit when not fitted."""
        model = PulsarModel(backend="mock")
        # Test prefit residuals
        
    def test_get_current_residuals_postfit(self):
        """Test get_current_residuals returns postfit when fitted."""
        model = PulsarModel(backend="mock")
        model.fit_model(["F0"], {})
        # Test postfit residuals
        
    def test_get_current_residuals_consistency(self):
        """Test get_current_residuals provides consistent data structure."""
        model = PulsarModel(backend="mock")
        # Test data structure consistency
        
    def test_units_preservation_in_get_current_residuals(self):
        """Test that get_current_residuals preserves units."""
        from astropy import units as u
        import numpy as np
        
        model = PulsarModel(backend="mock")
        model.load_mock_data()
        
        # Test prefit residuals with units
        residuals = model.get_current_residuals()
        
        # Verify units are preserved
        assert hasattr(residuals['mjd'], 'unit')
        assert hasattr(residuals['res'], 'unit')
        assert hasattr(residuals['err'], 'unit')
        
        # Verify correct units
        assert residuals['mjd'].unit == u.d
        assert residuals['res'].unit == u.us
        assert residuals['err'].unit == u.us
        
    def test_units_preservation_after_fitting(self):
        """Test units preservation after fitting."""
        from astropy import units as u
        
        model = PulsarModel(backend="mock")
        model.load_mock_data()
        
        # Perform fit
        model.fit_model(["F0"], {})
        
        # Test postfit residuals with units
        residuals = model.get_current_residuals()
        
        # Verify units are still preserved
        assert hasattr(residuals['mjd'], 'unit')
        assert hasattr(residuals['res'], 'unit')
        assert hasattr(residuals['err'], 'unit')
        
        # Verify correct units
        assert residuals['mjd'].unit == u.d
        assert residuals['res'].unit == u.us
        assert residuals['err'].unit == u.us
```

### Integration Tests

#### 1. End-to-End Plot Update Tests
**File**: `tests/test_integration_plot_updates.py`

```python
class TestIntegrationPlotUpdates:
    def test_parameter_change_triggers_plot_update(self):
        """Test that parameter changes trigger plot updates."""
        # Load real data
        # Change parameter
        # Verify plot updates
        
    def test_fit_completion_triggers_plot_update(self):
        """Test that fit completion triggers plot updates."""
        # Load real data
        # Perform fit
        # Verify plot shows postfit residuals
        
    def test_astrometric_parameter_handling(self):
        """Test astrometric parameter handling in real scenario."""
        # Load data with astrometric parameters
        # Toggle PMRA parameter
        # Verify POSEPOCH handling
        
    def test_epoch_parameter_integration(self):
        """Test integration of POSEPOCH, PEPOCH, and DMEPOCH parameters."""
        # Load data with various epoch parameters
        # Test parameter interactions and dependencies
        # Verify proper epoch parameter handling
```

### Performance Tests

#### 1. Plot Update Performance
**File**: `tests/test_performance_plot_updates.py`

```python
class TestPerformancePlotUpdates:
    def test_plot_update_performance(self):
        """Test that plot updates are fast enough."""
        # Time plot updates with large datasets
        # Ensure updates complete within acceptable time
        
    def test_memory_usage_plot_updates(self):
        """Test that plot updates don't cause memory leaks."""
        # Monitor memory usage during repeated plot updates
        # Ensure no memory leaks
```

### Test Coverage Requirements

- **Unit Tests**: 100% coverage for new methods
- **Integration Tests**: All user workflows covered
- **Performance Tests**: Plot updates under 100ms for typical datasets
- **Error Handling**: All exception paths tested

## Code Modification Constraints

### Files That MUST NOT Be Modified
- `pylk/core/models/base_pulsar.py`: Core backend interface - NO CHANGES
- `pylk/core/models/mock_pulsar.py`: Mock implementation - NO CHANGES  
- `pylk/core/models/pint_pulsar.py`: PINT integration - NO CHANGES
- `pylk/gui/qt/widgets/plk_view.py`: Plot rendering logic - NO CHANGES
- `pylk/gui/qt/widgets/parameter_selection_widget.py`: Parameter UI - NO CHANGES
- `pylk/core/controllers/project.py`: Project controller - NO CHANGES

### Files That CAN Be Modified
- `pylk/gui/qt/widgets/main_window.py`: ONLY the specified methods
- `pylk/core/models/pulsar.py`: ONLY add `get_current_residuals()`, remove `_ensure_posepoch_for_astrometry()`

### Methods That MUST NOT Be Modified
- Any method in `PlkView` class
- Any method in `BasePulsar` or its subclasses
- Any method in `ProjectController`
- Any method in `ParameterSelectionWidget`
- Any existing method signatures in `MainWindow` (only internal implementation can change)

## Physical Units Preservation Requirements

### CRITICAL: Units Must Never Be Converted
- **NEVER** use `.value` without `.to()` on Astropy quantities
- **NEVER** remove units from residuals data
- **ALWAYS** preserve units through the entire pipeline
- **ONLY** convert units for final plotting display using `.to().value`

### Units Testing Requirements
- All new methods MUST include units preservation tests
- Test that residuals data maintains proper units
- Test that parameter values maintain units
- Test that plot data conversion preserves units correctly

### Example Units Test
```python
def test_units_preservation_in_plot_updates(self):
    """Test that plot updates preserve units throughout pipeline."""
    # Test that residuals maintain units
    residuals = model.get_current_residuals()
    assert hasattr(residuals['mjd'], 'unit')
    assert hasattr(residuals['res'], 'unit') 
    assert hasattr(residuals['err'], 'unit')
    
    # Test that plot update doesn't strip units
    window._update_plot()
    # Verify units are preserved in plot data
```

## Files to be Modified

### Core Changes
- `pylk/gui/qt/widgets/main_window.py`: Extract common plot logic, move astrometric logic
- `pylk/core/models/pulsar.py`: Add `get_current_residuals()`, remove `_ensure_posepoch_for_astrometry()`

### Test Files
- `tests/test_main_window_plot_updates.py`: New tests for plot update logic
- `tests/test_pulsar_model_residuals.py`: Tests for new residual method
- Update existing tests to reflect moved methods

## Success Criteria

1. **Code Duplication Eliminated**: No duplicated plot update logic
2. **Separation of Concerns**: GUI logic moved out of model layer
3. **Consistent Data Flow**: Clear pattern for residual data selection
4. **Units Preservation**: All physical units preserved throughout pipeline
5. **No Functionality Changes**: All existing behavior preserved
6. **Improved Testability**: Easier to test individual components
7. **Maintainability**: Changes to plot logic only need to be made in one place
8. **Test Coverage**: 100% coverage for all new methods
9. **Performance**: Plot updates complete within 100ms for typical datasets

## Risk Assessment

### Risk Analysis

#### High Risk
- **Breaking Changes**: Existing functionality might break during refactoring
- **Regression Bugs**: Plot updates might stop working correctly
- **Performance Impact**: New abstraction might introduce overhead

#### Medium Risk
- **Test Coverage**: New methods need comprehensive testing
- **Integration Issues**: Moving methods between classes might break connections
- **User Experience**: Plot update behavior might change subtly

#### Low Risk
- **Incremental Changes**: Each phase can be tested independently
- **Preserved Interfaces**: Existing method signatures maintained
- **Clear Rollback**: Easy to revert individual changes

### Mitigation Strategies

#### 1. Comprehensive Testing
- **Unit Tests**: 100% coverage for all new methods
- **Integration Tests**: End-to-end workflow testing
- **Regression Tests**: Verify existing functionality unchanged
- **Performance Tests**: Ensure no performance degradation

#### 2. Incremental Implementation
- **Phase-by-Phase**: Each phase can be tested and rolled back independently
- **Feature Flags**: Optional flags to enable/disable new functionality
- **A/B Testing**: Compare old vs new behavior side-by-side

#### 3. Code Review Process
- **Detailed Review**: Every change reviewed by multiple developers
- **Automated Checks**: CI/CD pipeline with comprehensive tests
- **Manual Testing**: Manual verification of all user workflows

#### 4. Rollback Plan
- **Git Branches**: Each phase in separate branch for easy rollback
- **Database Backups**: Backup of any configuration changes
- **Documentation**: Clear rollback procedures documented

### Specific Risk Mitigation

#### Plot Update Logic Changes
**Risk**: Plot updates might stop working or show incorrect data
**Mitigation**:
- Extensive unit tests for all plot update scenarios
- Integration tests with real data
- Visual regression testing to catch display issues
- Performance monitoring to ensure updates remain fast

#### Astrometric Logic Movement
**Risk**: POSEPOCH handling might break for astrometric parameters
**Mitigation**:
- Specific tests for all astrometric parameter combinations
- Validation that POSEPOCH is set correctly
- Error handling tests for edge cases
- Documentation of expected behavior
- Consideration of related epoch parameters (PEPOCH, DMEPOCH)

#### Data Source Selection Changes
**Risk**: Wrong residual data might be displayed
**Mitigation**:
- Clear method naming (`get_current_residuals()`)
- Comprehensive tests for all data source scenarios
- Validation that correct residuals are returned
- Logging to track data source selection

### Success Metrics

#### Functional Metrics
- **Plot Updates**: All plot updates work correctly
- **Parameter Changes**: Parameter toggles work as expected
- **Fitting Workflow**: Complete fitting workflow functions
- **Error Handling**: Graceful handling of all error conditions

#### Performance Metrics
- **Plot Update Time**: < 100ms for typical datasets
- **Memory Usage**: No memory leaks during repeated updates
- **CPU Usage**: No significant increase in CPU usage
- **Response Time**: UI remains responsive during updates

#### Quality Metrics
- **Code Coverage**: > 95% for new code
- **Test Coverage**: All user workflows covered
- **Documentation**: All new methods documented
- **Code Review**: All changes reviewed and approved

## Design Rationale

### Why Not Full Architecture Refactoring?

1. **Current Architecture is Sound**: The existing MVC pattern works well
2. **Minimal Risk**: Focused changes reduce chance of introducing bugs
3. **Incremental Improvement**: Address specific problems without over-engineering
4. **Maintainability**: Simple solutions are easier to understand and maintain

### Why These Specific Changes?

1. **Eliminate Duplication**: The plot update methods are clearly duplicated
2. **Fix Separation of Concerns**: Astrometric logic doesn't belong in the model
3. **Clarify Data Flow**: Consistent method for getting current residuals
4. **Preserve Patterns**: Keep existing design patterns that work well

## Conclusion

### Summary of Benefits

This refactoring addresses the specific maintenance issues identified while preserving the existing architecture and functionality. The changes are focused, testable, and provide immediate benefits in code maintainability without introducing unnecessary complexity.

#### Immediate Benefits
1. **Eliminates Code Duplication**: Removes 68 lines of duplicated plot update logic
2. **Improves Separation of Concerns**: Moves GUI logic out of model layer
3. **Clarifies Data Flow**: Consistent method for residual data selection
4. **Enhances Testability**: Easier to test individual components
5. **Reduces Maintenance Burden**: Changes to plot logic only need to be made in one place

#### Long-term Benefits
1. **Easier Debugging**: Clear separation makes issues easier to trace
2. **Faster Development**: New features can be added more quickly
3. **Better Code Quality**: Cleaner, more maintainable codebase
4. **Reduced Bug Risk**: Less duplication means fewer places for bugs to hide
5. **Improved Documentation**: Clear method responsibilities and data flow

### Implementation Readiness

The proposal is ready for implementation with:
- **Clear Scope**: Specific files and methods identified
- **Detailed Plan**: 4-phase implementation with concrete deliverables
- **Comprehensive Testing**: Unit, integration, and performance tests specified
- **Risk Mitigation**: Detailed risk assessment and mitigation strategies
- **Success Metrics**: Clear criteria for measuring success

## Proposal Completion Process

### Post-Implementation Steps
1. **Implementation Verification**: All success criteria must be met
2. **Testing Completion**: All tests must pass with 100% coverage
3. **Code Review**: All changes must be reviewed and approved
4. **Documentation Update**: All new methods must be documented
5. **Proposal Archive**: Move this proposal to `./ai_assistant/prompts/completed_features/`

### Completion Checklist
- [ ] All code duplication eliminated
- [ ] GUI logic moved out of model layer
- [ ] Units preservation verified
- [ ] All tests passing
- [ ] Code review completed
- [ ] Proposal moved to completed_features

### Verification Criteria
- **Code Duplication**: No duplicated plot update logic remains
- **Separation of Concerns**: `_ensure_posepoch_for_astrometry()` moved to MainWindow
- **Units Preservation**: All residuals data maintains proper units
- **Test Coverage**: 100% coverage for all new methods
- **Performance**: Plot updates complete within 100ms for typical datasets
- **Functionality**: All existing behavior preserved

### Next Steps

1. **Review and Approval**: Technical review of the proposal
2. **Implementation Planning**: Detailed task breakdown and scheduling
3. **Test Environment Setup**: Prepare testing infrastructure
4. **Phase 1 Implementation**: Begin with plot logic extraction
5. **Continuous Testing**: Test each phase thoroughly before proceeding
6. **Completion Verification**: Ensure all success criteria are met
7. **Proposal Archive**: Move to completed_features after successful implementation

This refactoring represents a focused, practical approach to improving code quality while maintaining the existing functionality and architecture that works well for the project.
