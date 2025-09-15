# Astropy Units Guide for Pylk

This guide explains how Pylk handles Astropy units throughout the pulsar data pipeline, ensuring consistent and correct physical quantities.

## Overview

Pylk uses Astropy units to ensure all physical quantities have proper units throughout the data pipeline. This prevents unit conversion errors and makes the code more robust and self-documenting.

## Core Principles

### 1. Units Are Preserved, Not Converted
- **DO**: Preserve units throughout the pipeline
- **DON'T**: Strip units except at the final plotting step
- **EXCEPTION**: Only convert units using `.to()` method

### 2. Units Are Created at Data Generation
- **MockPulsar**: Creates quantities with units during data generation
- **PintPulsar**: Receives quantities with units from PINT
- **GUI**: Converts units only for plotting display

### 3. Units Are Validated in Tests
- All functions returning physical quantities are tested for units presence
- Time-based quantities are validated for time units
- Parameter values are validated for appropriate units

## Supported Units

### Time Units
- `u.s` - Seconds
- `u.us` - Microseconds (preferred for residuals)
- `u.ms` - Milliseconds
- `u.d` - Days (preferred for MJDs)
- `u.yr` - Years

### Frequency Units
- `u.Hz` - Hertz
- `u.MHz` - Megahertz
- `u.GHz` - Gigahertz

### Angular Units
- `u.rad` - Radians
- `u.deg` - Degrees
- `u.hourangle` - Hours of right ascension
- `u.arcsec` - Arcseconds
- `u.mas` - Milliarcseconds

### Angular Velocity Units
- `u.rad/u.s` - Radians per second
- `u.mas/u.yr` - Milliarcseconds per year

### Frequency Rate Units
- `u.Hz/u.s` - Hertz per second

## Usage Examples

### Creating Quantities with Units

```python
import astropy.units as u
import numpy as np

# Time quantities
mjds = np.array([56000.0, 56001.0, 56002.0]) * u.d
residuals = np.array([0.1, -0.2, 0.3]) * u.us
errors = np.array([1.0, 1.5, 2.0]) * u.us

# Frequency quantities
f0 = 100.0 * u.Hz
f1 = -1e-15 * u.Hz / u.s
freqs = np.array([1400.0, 1500.0, 1600.0]) * u.MHz

# Angular quantities
raj = 12.0 * u.hourangle
decj = 30.0 * u.deg
pmra = 10.0 * u.mas / u.yr
pmdec = -5.0 * u.mas / u.yr
```

### Working with Quantities

```python
# Access values and units
value = f0.value  # 100.0
unit = f0.unit    # Unit("Hz")

# Convert units
f0_mhz = f0.to(u.MHz)  # 0.0001 MHz
residuals_s = residuals.to(u.s)  # Convert to seconds

# Check if quantities have units
from pylk.core.models.pulsar import PulsarModel
model = PulsarModel(backend="mock")
model.load_mock_data()

# All these have proper units
mjds = model.toas.get_mjds()  # Quantity with u.d
residuals = model.residuals.time_resids  # Quantity with u.us
f0 = model.model.F0.value  # Quantity with u.Hz
```

### Unit Conversion for Plotting

```python
# Convert to display units before plotting
mjd_days = mjds.to(u.d).value  # Extract values for matplotlib
residuals_us = residuals.to(u.us).value  # Extract values for matplotlib

# Plot with proper units
import matplotlib.pyplot as plt
plt.plot(mjd_days, residuals_us)
plt.xlabel("MJD (days)")
plt.ylabel("Residuals (μs)")
```

## Backend-Specific Units

### MockPulsar Units
MockPulsar creates quantities with consistent units:

```python
from pylk.core.models import MockPulsar

pulsar = MockPulsar(complexity="simple", n_toas=100)

# All quantities have proper units
mjds = pulsar.toas.get_mjds()  # u.d
errors = pulsar.toas.get_errors()  # u.us
freqs = pulsar.toas.freqs  # u.MHz
residuals = pulsar.residuals.time_resids  # u.us

# Model parameters have units
f0 = pulsar.model.F0.value  # u.Hz
f1 = pulsar.model.F1.value  # u.Hz/u.s
raj = pulsar.model.RAJ.value  # u.hourangle
decj = pulsar.model.DECJ.value  # u.deg
```

### PintPulsar Units
PintPulsar preserves units from PINT:

```python
from pylk.core.models import PintPulsar

pulsar = PintPulsar(par_path="pulsar.par", tim_path="pulsar.tim")

# Units depend on PINT's internal representation
mjds = pulsar.toas.get_mjds()  # Usually u.d
errors = pulsar.toas.get_errors()  # Usually u.s
residuals = pulsar.residuals.time_resids  # Usually u.s
```

## Units Testing

Pylk includes comprehensive units testing to ensure all physical quantities have proper units:

```python
from tests.test_units_utils import assert_has_units, assert_is_time_quantity

# Test that a quantity has units
assert_has_units(mjds, "MJD data")

# Test that a quantity has time units
assert_is_time_quantity(residuals, "residuals data")

# Test arrays
from tests.test_units_utils import assert_array_has_units
assert_array_has_units(freqs, "frequency data")
```

## Common Patterns

### Checking for Units

```python
def has_units(value):
    """Check if a value has Astropy units"""
    return hasattr(value, "unit") and hasattr(value, "value")

# Usage
if has_units(mjds):
    print(f"MJD has units: {mjds.unit}")
else:
    print("MJD has no units")
```

### Safe Unit Conversion

```python
def safe_to_days(value):
    """Safely convert to days, handling both quantities and arrays"""
    if hasattr(value, "to"):
        return value.to(u.d)
    else:
        return value

# Usage
mjd_days = safe_to_days(mjds)
```

### Units-Aware Plotting

```python
def plot_residuals(mjds, residuals, errors):
    """Plot residuals with proper units"""
    # Convert to display units
    if hasattr(mjds, "to"):
        mjd_vals = mjds.to(u.d).value
    else:
        mjd_vals = mjds
    
    if hasattr(residuals, "to"):
        res_vals = residuals.to(u.us).value
    else:
        res_vals = residuals
    
    if hasattr(errors, "to"):
        err_vals = errors.to(u.us).value
    else:
        err_vals = errors
    
    # Plot
    plt.errorbar(mjd_vals, res_vals, yerr=err_vals)
    plt.xlabel("MJD (days)")
    plt.ylabel("Residuals (μs)")
```

## Troubleshooting

### Common Issues

1. **Unit Conversion Error**
   ```python
   # Error: Cannot convert between incompatible units
   residuals.to(u.Hz)  # Wrong!
   
   # Solution: Use appropriate units
   residuals.to(u.us)  # Correct
   ```

2. **Missing Units**
   ```python
   # Error: 'numpy.ndarray' object has no attribute 'unit'
   mjds.unit  # Wrong if mjds is plain array
   
   # Solution: Check for units first
   if hasattr(mjds, "unit"):
       print(mjds.unit)
   ```

3. **Units Mismatch in Operations**
   ```python
   # Error: Cannot add quantities with incompatible units
   mjd1 + mjd2  # If units don't match
   
   # Solution: Convert to same units first
   mjd1 + mjd2.to(mjd1.unit)
   ```

### Debug Mode

Enable units debugging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)

# This will log units information
pulsar = MockPulsar(complexity="simple", n_toas=10)
```

## Best Practices

1. **Always use units** for physical quantities
2. **Convert units only when necessary** (e.g., for plotting)
3. **Test units presence** in all functions returning physical quantities
4. **Use `.to()` method** for unit conversion
5. **Preserve units** throughout the data pipeline
6. **Document expected units** in function docstrings

## Migration from Unitless Code

If you have existing code without units:

```python
# Old code
mjds = np.array([56000.0, 56001.0])
residuals = np.array([0.1, -0.2])

# New code with units
mjds = np.array([56000.0, 56001.0]) * u.d
residuals = np.array([0.1, -0.2]) * u.us

# Update functions to handle units
def process_data(mjds, residuals):
    if hasattr(mjds, "to"):
        mjd_vals = mjds.to(u.d).value
    else:
        mjd_vals = mjds
    
    if hasattr(residuals, "to"):
        res_vals = residuals.to(u.us).value
    else:
        res_vals = residuals
    
    # Process data...
    return mjd_vals, res_vals
```

This ensures your code works with both unitless and units-aware data.
