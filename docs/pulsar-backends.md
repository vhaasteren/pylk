# Pulsar Backend System

This document describes the comprehensive pulsar backend system implemented in Pylk, providing a unified interface for different pulsar timing backends.

## Overview

The pulsar backend system provides a thin abstraction layer over different pulsar timing backends, enabling:
- **Backend Independence**: Switch between PINT, Mock, and future backends
- **IPython Integration**: Direct access to backend objects for interactive widgets
- **Units Consistency**: Proper Astropy units throughout the data pipeline
- **Fast Testing**: Mock backends for rapid test execution

## Architecture

### BasePulsar (Abstract Base Class)

The `BasePulsar` class defines the common interface that all pulsar backends must implement:

```python
class BasePulsar(ABC):
    @property
    @abstractmethod
    def model(self) -> Any:
        """Direct access to timing model object"""
        pass
    
    @property
    @abstractmethod
    def toas(self) -> Any:
        """Direct access to TOAs object"""
        pass
    
    @property
    @abstractmethod
    def fitter(self) -> Any:
        """Direct access to fitter object"""
        pass
    
    @property
    @abstractmethod
    def residuals(self) -> Any:
        """Direct access to residuals object"""
        pass
```

### Concrete Implementations

#### PintPulsar
- **Purpose**: PINT integration for real pulsar data
- **Use Case**: Production analysis with actual PAR/TIM files
- **Performance**: Slower but full-featured
- **Dependencies**: Requires PINT installation

#### MockPulsar
- **Purpose**: Fast mock testing and development
- **Use Case**: Unit tests, rapid prototyping, demos
- **Performance**: 100x faster than PINT
- **Dependencies**: None (PINT-independent)

## Usage Examples

### Basic Usage

```python
from pylk.core.models import PintPulsar, MockPulsar

# Load real pulsar data with PINT
pulsar = PintPulsar(par_path="pulsar.par", tim_path="pulsar.tim")

# Or load from string content
pulsar = PintPulsar(par_content=par_string, tim_content=tim_string)

# Create mock data for testing
mock_pulsar = MockPulsar(complexity="simple", n_toas=100)
```

### Backend-Agnostic Usage

```python
from pylk.core.models.pulsar import PulsarModel

# Use PINT backend
model = PulsarModel(backend="pint")
model.load("pulsar.par", "pulsar.tim")

# Use Mock backend
model = PulsarModel(backend="mock")
model.load_mock_data(complexity="medium", n_toas=50)

# Access backend objects directly
timing_model = model.model
toas = model.toas
residuals = model.residuals
```

### IPython Widget Integration

```python
# Direct access to backend objects for widgets
pulsar = PintPulsar(par_path="pulsar.par", tim_path="pulsar.tim")

# Access PINT objects directly
model = pulsar.model  # PINT TimingModel
toas = pulsar.toas    # PINT TOAs
fitter = pulsar.fitter # PINT Fitter
residuals = pulsar.residuals # PINT Residuals

# Use in IPython widgets
from ipywidgets import interact

@interact
def plot_residuals():
    return residuals.time_resids
```

## Units Handling

All backends ensure proper Astropy units throughout the data pipeline:

```python
# All quantities have proper units
mjds = pulsar.toas.get_mjds()  # astropy.units.Quantity with u.d
errors = pulsar.toas.get_errors()  # astropy.units.Quantity with u.s
freqs = pulsar.toas.freqs  # astropy.units.Quantity with u.MHz
residuals = pulsar.residuals.time_resids  # astropy.units.Quantity with u.s

# Parameter values have units
f0 = pulsar.model.F0.value  # astropy.units.Quantity with u.Hz
f1 = pulsar.model.F1.value  # astropy.units.Quantity with u.Hz/u.s
```

## Performance Guidelines

### MockPulsar Performance
- **Creation**: <1ms for simple complexity
- **Fitting**: <1ms for 100 TOAs
- **Memory**: <1MB for 1000 TOAs
- **Use Case**: Unit tests, rapid prototyping

### PintPulsar Performance
- **Creation**: 100-500ms for typical datasets
- **Fitting**: 1-10s for 100 TOAs
- **Memory**: 10-100MB for typical datasets
- **Use Case**: Production analysis

### Performance Comparison
```python
import time

# MockPulsar - Fast
start = time.time()
mock_pulsar = MockPulsar(complexity="simple", n_toas=100)
mock_pulsar.fit()
mock_time = time.time() - start  # ~1ms

# PintPulsar - Slower but full-featured
start = time.time()
pint_pulsar = PintPulsar(par_path="pulsar.par", tim_path="pulsar.tim")
pint_pulsar.fit()
pint_time = time.time() - start  # ~100-1000ms
```

## Error Handling

The system provides robust error handling for different scenarios:

```python
try:
    # PINT not available
    pulsar = PintPulsar(par_path="pulsar.par", tim_path="pulsar.tim")
except ImportError:
    print("PINT not available, using MockPulsar")
    pulsar = MockPulsar(complexity="simple", n_toas=100)

try:
    # Invalid file paths
    pulsar = PintPulsar(par_path="nonexistent.par", tim_path="nonexistent.tim")
except FileNotFoundError:
    print("Files not found")

try:
    # Invalid backend
    model = PulsarModel(backend="invalid")
except ValueError:
    print("Invalid backend specified")
```

## Testing

The system includes comprehensive test coverage:

```bash
# Run all backend tests
pytest tests/test_units_*.py

# Run specific backend tests
pytest tests/test_units_mock_pulsar.py
pytest tests/test_units_pint_pulsar.py

# Run integration tests
pytest tests/test_units_pulsar_model.py
```

## Future Extensions

The backend system is designed for easy extension:

1. **Tempo2 Backend**: Add `Tempo2Pulsar` class
2. **libstempo Backend**: Add `LibstempoPulsar` class
3. **Custom Backends**: Implement `BasePulsar` interface

```python
class CustomPulsar(BasePulsar):
    def __init__(self, ...):
        # Custom implementation
        pass
    
    @property
    def model(self):
        # Return custom model object
        pass
    
    # Implement other abstract methods...
```

## Migration Guide

### From Old PulsarModel

```python
# Old way
from pylk.core.models.pulsar import PulsarModel
model = PulsarModel()
model.load("pulsar.par", "pulsar.tim")

# New way - same interface, better backend support
from pylk.core.models.pulsar import PulsarModel
model = PulsarModel(backend="pint")  # Explicit backend
model.load("pulsar.par", "pulsar.tim")
```

### Adding Mock Data

```python
# Old way - no mock support
# Had to create fake PAR/TIM files

# New way - built-in mock support
model = PulsarModel(backend="mock")
model.load_mock_data(complexity="simple", n_toas=100)
```

## Troubleshooting

### Common Issues

1. **PINT Import Error**
   ```python
   # Solution: Install PINT or use MockPulsar
   pip install pint-pulsar
   ```

2. **Units Mismatch**
   ```python
   # Solution: Always use .to() for unit conversion
   residuals_us = residuals.to(u.us)
   ```

3. **Performance Issues**
   ```python
   # Solution: Use MockPulsar for testing
   mock_pulsar = MockPulsar(complexity="simple", n_toas=10)
   ```

### Debug Mode

Enable debug logging for troubleshooting:

```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Now all backend operations will be logged
pulsar = PintPulsar(par_path="pulsar.par", tim_path="pulsar.tim")
```
