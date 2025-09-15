# Testing Guide for Pylk Pulsar Backends

This guide explains how to write effective tests for the Pylk pulsar backend system, including units testing, performance testing, and integration testing.

## Overview

Pylk includes comprehensive testing infrastructure for:
- **Units Testing**: Ensure all physical quantities have proper Astropy units
- **Backend Testing**: Test both MockPulsar and PintPulsar implementations
- **Integration Testing**: Test backend-agnostic code
- **Performance Testing**: Ensure MockPulsar is significantly faster than PintPulsar

## Test Structure

### Test Files Organization

```
tests/
├── test_units_*.py          # Units testing for all components
├── test_*_pulsar.py         # Backend-specific tests
├── test_pulsar_integration.py  # Integration tests
└── test_units_utils.py      # Units testing utilities
```

### Test Categories

1. **Units Tests**: Verify Astropy units throughout the pipeline
2. **Backend Tests**: Test individual backend implementations
3. **Integration Tests**: Test backend-agnostic functionality
4. **Performance Tests**: Verify performance characteristics

## Writing Units Tests

### Basic Units Testing

```python
from tests.test_units_utils import assert_has_units, assert_is_time_quantity

def test_residuals_have_units():
    """Test that residuals have proper units."""
    pulsar = MockPulsar(complexity="simple", n_toas=10)
    residuals = pulsar.residuals.time_resids
    
    # Check that residuals have units
    assert_has_units(residuals, "residuals")
    
    # Check that residuals have time units
    assert_is_time_quantity(residuals, "residuals")
```

### Testing Different Quantity Types

```python
from tests.test_units_utils import (
    assert_is_frequency_quantity,
    assert_is_angle_quantity,
    assert_is_dimensionless_quantity
)

def test_model_parameters_have_units():
    """Test that model parameters have appropriate units."""
    pulsar = MockPulsar(complexity="simple", n_toas=10)
    model = pulsar.model
    
    # Frequency parameters
    assert_is_frequency_quantity(model.F0.value, "F0")
    assert_is_frequency_quantity(model.F1.value, "F1")
    
    # Angular parameters
    assert_is_angle_quantity(model.RAJ.value, "RAJ")
    assert_is_angle_quantity(model.DECJ.value, "DECJ")
    
    # Dimensionless parameters
    assert_is_dimensionless_quantity(model.chi2, "chi2")
```

### Testing Array Quantities

```python
from tests.test_units_utils import assert_array_has_units, assert_array_is_time_quantity

def test_toas_have_units():
    """Test that TOA data has proper units."""
    pulsar = MockPulsar(complexity="simple", n_toas=10)
    
    # Test MJDs
    mjds = pulsar.toas.get_mjds()
    assert_array_has_units(mjds, "TOA MJDs")
    assert_array_is_time_quantity(mjds, "TOA MJDs")
    
    # Test errors
    errors = pulsar.toas.get_errors()
    assert_array_has_units(errors, "TOA errors")
    assert_array_is_time_quantity(errors, "TOA errors")
    
    # Test frequencies
    freqs = pulsar.toas.freqs
    assert_array_has_units(freqs, "TOA frequencies")
    assert_is_frequency_quantity(freqs, "TOA frequencies")
```

## Writing Backend Tests

### MockPulsar Tests

```python
def test_mock_pulsar_creation():
    """Test MockPulsar creation with different complexity levels."""
    for complexity in ["simple", "medium", "complex"]:
        pulsar = MockPulsar(complexity=complexity, n_toas=50)
        
        # Test basic properties
        assert pulsar.model is not None
        assert pulsar.toas is not None
        assert pulsar.fitter is not None
        assert pulsar.residuals is not None
        
        # Test data consistency
        assert pulsar.toas.ntoas == 50
        assert len(pulsar.residuals.time_resids) == 50
```

### PintPulsar Tests

```python
from unittest.mock import patch, Mock
import astropy.units as u

@patch("pint.models.get_model_and_toas")
@patch("pint.fitter.Fitter.auto")
@patch("pint.residuals.Residuals")
def test_pint_pulsar_creation(mock_residuals, mock_fitter, mock_get_model):
    """Test PintPulsar creation with mocked PINT objects."""
    # Mock PINT objects
    mock_model = Mock()
    mock_model.F0 = Mock()
    mock_model.F0.value = 100.0 * u.Hz
    
    mock_toas = Mock()
    mock_toas.get_mjds.return_value = np.array([56000.0, 56001.0]) * u.d
    mock_toas.get_errors.return_value = np.array([1e-6, 2e-6]) * u.s
    
    mock_fitter_instance = Mock()
    mock_fitter_instance.resids = Mock()
    mock_fitter_instance.resids.time_resids = np.array([1e-6, 2e-6]) * u.s
    
    # Set up mocks
    mock_get_model.return_value = (mock_model, mock_toas)
    mock_fitter.return_value = mock_fitter_instance
    mock_residuals.return_value = Mock()
    
    # Create PintPulsar
    pulsar = PintPulsar(par_content="F0 100.0", tim_content="FORMAT 1")
    
    # Test properties
    assert pulsar.model is mock_model
    assert pulsar.toas is mock_toas
    assert pulsar.fitter is mock_fitter_instance
```

## Writing Integration Tests

### Backend-Agnostic Tests

```python
def test_backend_agnostic_usage():
    """Test that PulsarModel works with different backends."""
    for backend in ["mock", "pint"]:
        model = PulsarModel(backend=backend)
        
        if backend == "mock":
            model.load_mock_data(complexity="simple", n_toas=20)
        else:
            # Mock PINT for testing
            with patch("pint.models.get_model_and_toas"):
                model.load_from_strings("F0 100.0", "FORMAT 1")
        
        # Test unified interface
        assert model.is_loaded
        assert model.backend_type == backend
        assert model.model is not None
        assert model.toas is not None
        assert model.residuals is not None
```

### Units Consistency Tests

```python
def test_units_consistency_across_backends():
    """Test that units are consistent across different backends."""
    # Test MockPulsar
    mock_model = PulsarModel(backend="mock")
    mock_model.load_mock_data(complexity="simple", n_toas=10)
    
    mock_mjds = mock_model.toas.get_mjds()
    mock_residuals = mock_model.residuals.time_resids
    
    # Test PintPulsar (mocked)
    with patch("pint.models.get_model_and_toas") as mock_get_model:
        # Mock PINT to return same units as MockPulsar
        mock_model_pint = Mock()
        mock_toas_pint = Mock()
        mock_toas_pint.get_mjds.return_value = mock_mjds
        mock_toas_pint.get_errors.return_value = np.array([1e-6] * 10) * u.us
        mock_get_model.return_value = (mock_model_pint, mock_toas_pint)
        
        pint_model = PulsarModel(backend="pint")
        pint_model.load_from_strings("F0 100.0", "FORMAT 1")
        
        pint_mjds = pint_model.toas.get_mjds()
        pint_residuals = pint_model.residuals.time_resids
        
        # Verify units are consistent
        assert mock_mjds.unit == pint_mjds.unit
        assert mock_residuals.unit == pint_residuals.unit
```

## Writing Performance Tests

### Speed Comparison Tests

```python
import time

def test_performance_comparison():
    """Test that MockPulsar is significantly faster than PintPulsar."""
    # Test MockPulsar performance
    start_time = time.time()
    mock_pulsar = MockPulsar(complexity="simple", n_toas=1000)
    mock_pulsar.fit()
    mock_time = time.time() - start_time
    
    # Test PintPulsar performance (mocked)
    with patch("pint.models.get_model_and_toas"):
        start_time = time.time()
        pint_pulsar = PintPulsar(par_content="F0 100.0", tim_content="FORMAT 1")
        pint_pulsar.fit()
        pint_time = time.time() - start_time
    
    # MockPulsar should be at least 10x faster
    assert mock_time < pint_time / 10, f"MockPulsar too slow: {mock_time:.3f}s vs {pint_time:.3f}s"
```

### Memory Usage Tests

```python
import psutil
import os

def test_memory_usage():
    """Test that memory usage is reasonable."""
    process = psutil.Process(os.getpid())
    initial_memory = process.memory_info().rss
    
    # Create multiple MockPulsar instances
    pulsars = []
    for i in range(10):
        pulsar = MockPulsar(complexity="simple", n_toas=100)
        pulsars.append(pulsar)
    
    final_memory = process.memory_info().rss
    memory_increase = final_memory - initial_memory
    
    # Should use less than 100MB for 10 pulsars
    assert memory_increase < 100 * 1024 * 1024, f"Memory usage too high: {memory_increase / 1024 / 1024:.1f}MB"
```

## Test Utilities

### Custom Assertions

```python
from tests.test_units_utils import assert_has_units, assert_is_time_quantity

def test_custom_assertions():
    """Test custom assertion functions."""
    # Test with quantities
    quantity = 100.0 * u.Hz
    assert_has_units(quantity, "frequency")
    assert_is_frequency_quantity(quantity, "frequency")
    
    # Test with arrays
    array = np.array([1, 2, 3]) * u.s
    assert_array_has_units(array, "time array")
    assert_array_is_time_quantity(array, "time array")
```

### Test Fixtures

```python
import pytest

@pytest.fixture
def mock_pulsar():
    """Create a mock pulsar for testing."""
    return MockPulsar(complexity="simple", n_toas=50)

@pytest.fixture
def pint_pulsar():
    """Create a mocked PintPulsar for testing."""
    with patch("pint.models.get_model_and_toas") as mock_get_model:
        # Set up mocks...
        yield PintPulsar(par_content="F0 100.0", tim_content="FORMAT 1")

def test_with_fixtures(mock_pulsar, pint_pulsar):
    """Test using fixtures."""
    assert mock_pulsar.model is not None
    assert pint_pulsar.model is not None
```

## Running Tests

### Run All Tests

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_units_mock_pulsar.py

# Run specific test
pytest tests/test_units_mock_pulsar.py::TestMockPulsarUnits::test_initialization_units
```

### Run Units Tests Only

```bash
# Run all units tests
pytest tests/test_units_*.py

# Run with coverage
pytest tests/test_units_*.py --cov=pylk.core.models
```

### Run Performance Tests

```bash
# Run performance tests
pytest tests/test_pulsar_performance.py -v

# Run with timing
pytest tests/test_pulsar_performance.py --durations=10
```

## Test Best Practices

### 1. Test Units Consistently

```python
def test_function_returns_units():
    """Always test that functions return quantities with units."""
    result = some_function()
    assert_has_units(result, "function result")
```

### 2. Test Both Backends

```python
def test_both_backends():
    """Test functionality with both MockPulsar and PintPulsar."""
    for backend in ["mock", "pint"]:
        # Test with each backend
        pass
```

### 3. Use Appropriate Mocks

```python
# Good: Mock at the right level
@patch("pint.models.get_model_and_toas")

# Bad: Mock too broadly
@patch("pint")
```

### 4. Test Error Conditions

```python
def test_error_handling():
    """Test that errors are handled gracefully."""
    with pytest.raises(ValueError):
        PulsarModel(backend="invalid")
    
    with pytest.raises(FileNotFoundError):
        PintPulsar(par_path="nonexistent.par", tim_path="nonexistent.tim")
```

### 5. Test Performance Characteristics

```python
def test_performance():
    """Test that performance meets requirements."""
    start_time = time.time()
    # Perform operation
    elapsed = time.time() - start_time
    assert elapsed < 1.0, f"Operation too slow: {elapsed:.3f}s"
```

## Debugging Tests

### Enable Debug Logging

```python
import logging
logging.basicConfig(level=logging.DEBUG)

def test_with_debug():
    """Test with debug logging enabled."""
    pulsar = MockPulsar(complexity="simple", n_toas=10)
    # Debug information will be printed
```

### Use pytest-sugar for Better Output

```bash
pip install pytest-sugar
pytest --tb=short
```

### Use pytest-xdist for Parallel Testing

```bash
pip install pytest-xdist
pytest -n auto  # Run tests in parallel
```

This testing guide provides comprehensive coverage for the Pylk pulsar backend system, ensuring robust and reliable functionality across all components.
