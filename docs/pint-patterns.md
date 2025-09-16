# PINT Integration Patterns and Best Practices

This document outlines the key patterns, APIs, and design principles we use when integrating with PINT (Pulsar Timing) in the Pylk application. It serves as a reference for developers working on PINT-related features and ensures consistent, maintainable code.

## Table of Contents

1. [Core PINT Integration Principles](#core-pint-integration-principles)
2. [Parameter Management Patterns](#parameter-management-patterns)
3. [Model Loading and Initialization](#model-loading-and-initialization)
4. [Fitting and Optimization](#fitting-and-optimization)
5. [Units and Quantities](#units-and-quantities)
6. [Error Handling and Validation](#error-handling-and-validation)
7. [Testing Patterns](#testing-patterns)
8. [Performance Considerations](#performance-considerations)
9. [Common Pitfalls and Solutions](#common-pitfalls-and-solutions)

## Core PINT Integration Principles

### 1. PINT-First Design
- **Always use PINT's native APIs** rather than hardcoded lists or assumptions
- **Leverage PINT's parameter system** for determining fittability, types, and constraints
- **Follow PINT's conventions** for parameter names, units, and data structures

### 2. Dynamic Parameter Filtering
Instead of hardcoded parameter lists, use PINT's built-in parameter analysis:

```python
# ❌ BAD: Hardcoded parameter lists
nofitboxpars = ["PSR", "START", "FINISH", "POSEPOCH", "PEPOCH", ...]

# ✅ GOOD: Dynamic filtering using PINT's system
def get_parameters_for_gui(self) -> list[str]:
    """Get parameters suitable for GUI using PINT's own logic."""
    model = self._pulsar.model
    gui_params = []
    
    for param_name in model.params:
        param = getattr(model, param_name)
        
        # Use PINT's ignore_params
        if param_name in model.ignore_params:
            continue
            
        # Filter out function parameters (derived)
        if hasattr(param, 'paramType') and param.paramType == 'funcParameter':
            continue
            
        # Only include fittable parameters with values
        if (param_name in model.fittable_params and 
            hasattr(param, 'quantity') and param.quantity is not None):
            gui_params.append(param_name)
    
    return gui_params
```

### 3. Backend Abstraction
Use our backend abstraction layer to maintain PINT independence:

```python
class PulsarModel(QObject):
    """GUI-agnostic model that can work with PINT or mock backends."""
    
    def __init__(self, backend: str = "pint"):
        if backend == "pint":
            self._pulsar = PintPulsar()
        elif backend == "mock":
            self._pulsar = MockPulsar()
```

## Parameter Management Patterns

### 1. Parameter Type Classification
PINT has several parameter types that require different handling:

```python
def get_parameter_info(self, param_name: str) -> dict[str, Any]:
    """Get comprehensive parameter information."""
    param = getattr(self._pulsar.model, param_name)
    
    return {
        'name': param_name,
        'fittable': param_name in self._pulsar.model.fittable_params,
        'frozen': param.frozen,
        'has_quantity': hasattr(param, 'quantity') and param.quantity is not None,
        'is_func_param': hasattr(param, 'paramType') and param.paramType == 'funcParameter',
        'is_mask_param': hasattr(param, 'paramType') and param.paramType == 'maskParameter',
        'units': getattr(param, 'units', ''),
        'value': getattr(param, 'quantity', None),
    }
```

### 2. Parameter Filtering Criteria
Parameters should be excluded from GUI if they are:

1. **In `ignore_params`** - PINT's system-level exclusions
2. **`funcParameter` instances** - Derived/computed parameters
3. **Missing quantity values** - Parameters without actual values
4. **Not in `fittable_params`** - Parameters without derivative implementations

### 3. Component-Based Organization
Group parameters by PINT components for better organization:

```python
def get_parameter_groups(self) -> dict[str, list[str]]:
    """Get parameters grouped by PINT component."""
    model = self._pulsar.model
    gui_params = self.get_parameters_for_gui()
    groups = {}
    
    for comp_name, comp in model.components.items():
        comp_params = [p for p in gui_params if p in comp.params]
        if comp_params:
            groups[comp_name] = comp_params
    
    return groups
```

## Model Loading and Initialization

### 1. PINT Model Creation
Always use PINT's model builder for consistent initialization:

```python
from pint.models.model_builder import get_model

def load_pint_model(self, par_path: str, tim_path: str):
    """Load PINT model with proper initialization."""
    model = get_model(par_path, allow_tcb=True, allow_T2=True)
    toas = get_TOAs(tim_path, model=model, usepickle=True)
    return model, toas
```

### 2. Pre-processing Steps
Follow PINT's recommended pre-processing sequence:

```python
def initialize_pint_model(self, model, toas):
    """Initialize PINT model with required pre-processing."""
    # 1. Phase jump processing
    if "PhaseJump" in model.components:
        model.jump_params_to_flags(toas)
        model.jump_flags_to_params(toas)
    
    # 2. TOA clustering
    toas.get_clusters(add_column=True)
    
    # 3. Add model parameters
    self._add_model_params(model)
    
    # 4. Validate model
    model.validate()
```

### 3. StringIO Support
Support both file paths and StringIO objects for flexibility:

```python
def load(self, par_source, tim_source, **kwargs):
    """Load from file paths or StringIO objects."""
    if hasattr(par_source, 'read'):
        # StringIO object - create temporary files
        with tempfile.NamedTemporaryFile(mode='w', suffix='.par', delete=False) as f:
            f.write(par_source.read())
            par_path = f.name
    else:
        # File path
        par_path = str(Path(par_source).resolve())
    
    # Similar handling for tim_source...
```

## Fitting and Optimization

### 1. Fitter Selection
Use PINT's automatic fitter selection:

```python
def get_default_fitter(self, model, toas, downhill=False):
    """Get appropriate fitter based on model and TOA characteristics."""
    if toas.wideband:
        return "WidebandDownhillFitter" if downhill else "WidebandTOAFitter"
    if model.has_correlated_errors:
        return "DownhillGLSFitter" if downhill else "GLSFitter"
    else:
        return "DownhillWLSFitter" if downhill else "WLSFitter"
```

### 2. Parameter Validation
Validate parameters before fitting:

```python
def validate_fit_parameters(self, selected_params: list[str]) -> bool:
    """Validate that selected parameters can be fitted."""
    model = self._pulsar.model
    
    # Check all parameters are fittable
    unfittable = set(selected_params) - set(model.fittable_params)
    if unfittable:
        raise ValueError(f"Parameters not fittable: {unfittable}")
    
    # Check for conflicting parameters
    free_unfittable = set(model.free_params) - set(model.fittable_params)
    if free_unfittable:
        raise ValueError(f"Free but unfittable parameters: {free_unfittable}")
    
    return True
```

### 3. Fitting State Management
Maintain proper pre-fit and post-fit state:

```python
def fit_model(self, selected_parameters: list[str], fitting_options: dict):
    """Perform model fitting with proper state management."""
    # Store pre-fit state
    self._prefit_model = copy.deepcopy(self._pulsar.model)
    
    # Perform fit
    fit_results = self._pulsar.fit(
        params=selected_parameters,
        **fitting_options
    )
    
    # Update state
    self._is_fitted = True
    self._postfit_model = self._pulsar.model
    self._fit_statistics = fit_results.get("statistics", {})
    
    return fit_results
```

## Units and Quantities

### 1. Units Preservation
**CRITICAL**: Always preserve Astropy units throughout the pipeline:

```python
# ❌ BAD: Removing units
value = param.quantity.value  # Loses units!

# ✅ GOOD: Preserving units
value = param.quantity  # Keeps units
value_in_us = param.quantity.to(u.us)  # Convert units
value_for_plot = param.quantity.to(u.us).value  # Only for plotting
```

### 2. Unit-Aware Operations
Always work with quantities, not raw values:

```python
def compute_residuals(self) -> dict[str, Any]:
    """Compute residuals with units preserved."""
    residuals = self._pulsar.compute_residuals()
    
    return {
        "mjd": residuals["mjd"],  # Already has units
        "res": residuals["res"],  # Already has units
        "err": residuals["err"],  # Already has units
        "type": "postfit",
        "statistics": self._fit_statistics
    }
```

### 3. Unit Conversion for Display
Convert units only for final display:

```python
def format_parameter_value(self, param, target_unit=None):
    """Format parameter value for display with optional unit conversion."""
    if not hasattr(param, 'quantity') or param.quantity is None:
        return "N/A"
    
    value = param.quantity
    if target_unit:
        value = value.to(target_unit)
    
    return f"{value.value:.6f} {value.unit}"
```

## Error Handling and Validation

### 1. PINT Import Handling
Gracefully handle PINT availability:

```python
try:
    import pint
    from pint.models import get_model
    PINT_AVAILABLE = True
except ImportError:
    PINT_AVAILABLE = False
    
    # Create dummy classes for type hints
    class _DummyPint:
        class models:
            @staticmethod
            def get_model(*args, **kwargs):
                raise ImportError("PINT not available")
    
    pint = _DummyPint()
```

### 2. Model Validation
Validate models before operations:

```python
def validate_model_state(self) -> bool:
    """Validate that model is in a valid state for operations."""
    if not self._pulsar or not self._pulsar.model:
        raise RuntimeError("No model loaded")
    
    if not self._pulsar.toas:
        raise RuntimeError("No TOAs loaded")
    
    # Validate model
    try:
        self._pulsar.model.validate()
    except Exception as e:
        raise RuntimeError(f"Invalid model: {e}")
    
    return True
```

### 3. Fitting Error Handling
Provide meaningful error messages for fitting failures:

```python
def fit_model(self, selected_parameters: list[str], fitting_options: dict):
    """Perform fitting with comprehensive error handling."""
    try:
        # Validate inputs
        self.validate_model_state()
        self.validate_fit_parameters(selected_parameters)
        
        # Perform fit
        fit_results = self._pulsar.fit(
            params=selected_parameters,
            **fitting_options
        )
        
        return fit_results
        
    except ValueError as e:
        logger.error(f"Parameter validation failed: {e}")
        raise
    except RuntimeError as e:
        logger.error(f"Model state error: {e}")
        raise
    except Exception as e:
        logger.error(f"Fitting failed: {e}")
        raise RuntimeError(f"Fitting failed: {e}")
```

## Testing Patterns

### 1. Mock PINT Models
Use mock models for testing without PINT dependency:

```python
def test_parameter_filtering_with_mock(self):
    """Test parameter filtering with mocked PINT model."""
    model = PulsarModel(backend="mock")
    
    # Mock PINT model
    mock_pulsar = Mock()
    mock_pint_model = Mock()
    mock_pint_model.fittable_params = ["F0", "F1"]
    mock_pint_model.params = ["F0", "F1", "PSR"]
    mock_pulsar.model = mock_pint_model
    model._pulsar = mock_pulsar
    
    # Test filtering
    fittable = model.get_fittable_parameters()
    assert fittable == ["F0", "F1"]
```

### 2. Parameter Type Testing
Test different parameter types:

```python
def test_func_parameter_filtering(self):
    """Test that function parameters are filtered out."""
    # Create mock function parameter
    mock_func_param = Mock()
    mock_func_param.paramType = "funcParameter"
    mock_func_param.quantity = 1000.0
    
    # Test that it's excluded from GUI
    gui_params = model.get_parameters_for_gui()
    assert "FUNC_PARAM" not in gui_params
```

### 3. Integration Testing
Test with real PINT models when available:

```python
@pytest.mark.skipif(not PulsarModel.PINT_AVAILABLE, reason="PINT not available")
def test_real_pint_integration(self):
    """Test with real PINT model."""
    model = PulsarModel(backend="pint")
    model.load_mock_data()  # Use mock data for testing
    
    # Test real PINT integration
    fittable = model.get_fittable_parameters()
    assert isinstance(fittable, list)
```

## Performance Considerations

### 1. Lazy Loading
Load PINT modules only when needed:

```python
def _get_pint_model(self):
    """Lazy load PINT model."""
    if not hasattr(self, '_pint_model'):
        from pint.models import get_model
        self._pint_model = get_model(self._par_path)
    return self._pint_model
```

### 2. Caching Parameter Information
Cache expensive parameter analysis:

```python
def get_parameter_info(self, param_name: str) -> dict[str, Any]:
    """Get parameter info with caching."""
    if not hasattr(self, '_param_cache'):
        self._param_cache = {}
    
    if param_name not in self._param_cache:
        # Expensive analysis here
        self._param_cache[param_name] = self._analyze_parameter(param_name)
    
    return self._param_cache[param_name]
```

### 3. Efficient Parameter Filtering
Use PINT's built-in filtering rather than custom logic:

```python
# ❌ BAD: Custom filtering logic
def is_fittable(self, param_name):
    # Complex custom logic...

# ✅ GOOD: Use PINT's built-in filtering
def is_fittable(self, param_name):
    return param_name in self._pulsar.model.fittable_params
```

## Common Pitfalls and Solutions

### 1. Hardcoded Parameter Lists
**Problem**: Maintaining hardcoded lists of parameters
**Solution**: Use PINT's dynamic parameter system

```python
# ❌ BAD
nofitboxpars = ["PSR", "START", "FINISH", ...]  # Hard to maintain

# ✅ GOOD
def get_parameters_for_gui(self):
    return [p for p in self._pulsar.model.params 
            if p in self._pulsar.model.fittable_params 
            and not self._is_excluded_parameter(p)]
```

### 2. Units Loss
**Problem**: Accidentally removing units from quantities
**Solution**: Always preserve units until final display

```python
# ❌ BAD
value = param.quantity.value  # Loses units!

# ✅ GOOD
value = param.quantity  # Preserves units
display_value = param.quantity.to(u.us).value  # Only for display
```

### 3. Missing Pre-processing
**Problem**: Not following PINT's initialization sequence
**Solution**: Follow PINT's recommended pre-processing steps

```python
# ✅ GOOD: Complete PINT initialization
def initialize_pint_model(self, model, toas):
    # Phase jump processing
    if "PhaseJump" in model.components:
        model.jump_params_to_flags(toas)
        model.jump_flags_to_params(toas)
    
    # TOA clustering
    toas.get_clusters(add_column=True)
    
    # Model validation
    model.validate()
```

### 4. Inconsistent Error Handling
**Problem**: Different error handling patterns across the codebase
**Solution**: Use consistent error handling patterns

```python
# ✅ GOOD: Consistent error handling
def fit_model(self, selected_parameters: list[str], fitting_options: dict):
    try:
        self.validate_model_state()
        self.validate_fit_parameters(selected_parameters)
        return self._pulsar.fit(params=selected_parameters, **fitting_options)
    except ValueError as e:
        logger.error(f"Parameter validation failed: {e}")
        raise
    except Exception as e:
        logger.error(f"Fitting failed: {e}")
        raise RuntimeError(f"Fitting failed: {e}")
```

## Conclusion

Following these patterns ensures that our PINT integration is:
- **Maintainable**: Uses PINT's own systems rather than hardcoded assumptions
- **Robust**: Handles edge cases and errors gracefully
- **Performant**: Leverages PINT's optimized implementations
- **Future-proof**: Adapts to PINT updates automatically
- **Consistent**: Follows established patterns throughout the codebase

By adhering to these principles, we create a more reliable and maintainable pulsar timing application that properly leverages PINT's sophisticated parameter and fitting systems.
