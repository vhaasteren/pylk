"""
Units testing utilities for comprehensive units validation.

This module provides utilities for testing that all functions returning
physical quantities have proper Astropy units.
"""

from typing import Any, List, Union

import astropy.units as u
import numpy as np
import pytest


def has_units(value: Any) -> bool:
    """Check if a value has Astropy units."""
    return hasattr(value, "unit") and hasattr(value, "value")


def is_time_quantity(value: Any) -> bool:
    """Check if a value is a time quantity (any time unit)."""
    if not has_units(value):
        return False

    # Check if the unit is equivalent to a time unit
    try:
        # Try to convert to seconds - if it works, it's a time quantity
        value.to(u.s)
        return True
    except (u.UnitConversionError, AttributeError):
        return False


def is_frequency_quantity(value: Any) -> bool:
    """Check if a value is a frequency quantity (Hz, MHz, etc.)."""
    if not has_units(value):
        return False

    try:
        # Try to convert to Hz - if it works, it's a frequency quantity
        value.to(u.Hz)
        return True
    except (u.UnitConversionError, AttributeError):
        return False


def is_frequency_rate_quantity(value: Any) -> bool:
    """Check if a value is a frequency rate quantity (Hz/s, MHz/yr, etc.)."""
    if not has_units(value):
        return False

    try:
        # Try to convert to Hz/s - if it works, it's a frequency rate quantity
        value.to(u.Hz / u.s)
        return True
    except (u.UnitConversionError, AttributeError):
        return False


def is_angle_quantity(value: Any) -> bool:
    """Check if a value is an angle quantity (rad, deg, arcsec, etc.)."""
    if not has_units(value):
        return False

    try:
        # Try to convert to radians - if it works, it's an angle quantity
        value.to(u.rad)
        return True
    except (u.UnitConversionError, AttributeError):
        return False


def is_angular_velocity_quantity(value: Any) -> bool:
    """Check if a value is an angular velocity quantity (rad/s, deg/yr, mas/yr, etc.)."""
    if not has_units(value):
        return False

    try:
        # Try to convert to rad/s - if it works, it's an angular velocity quantity
        value.to(u.rad / u.s)
        return True
    except (u.UnitConversionError, AttributeError):
        return False


def is_dimensionless_quantity(value: Any) -> bool:
    """Check if a value is dimensionless (no units or dimensionless units)."""
    if not has_units(value):
        return True

    return value.unit.is_equivalent(u.dimensionless_unscaled)


def validate_units(value: Any, expected_type: str = None) -> bool:
    """
    Validate that a value has appropriate units for its expected type.

    Parameters:
    -----------
    value : Any
        The value to validate
    expected_type : str, optional
        Expected type: 'time', 'frequency', 'angle', 'dimensionless', or None for any units

    Returns:
    --------
    bool
        True if units are appropriate, False otherwise
    """
    if expected_type is None:
        return has_units(value)
    elif expected_type == "time":
        return is_time_quantity(value)
    elif expected_type == "frequency":
        return is_frequency_quantity(value)
    elif expected_type == "angle":
        return is_angle_quantity(value)
    elif expected_type == "dimensionless":
        return is_dimensionless_quantity(value)
    else:
        raise ValueError(f"Unknown expected_type: {expected_type}")


def assert_has_units(value: Any, name: str = "value") -> None:
    """Assert that a value has Astropy units."""
    assert has_units(value), f"{name} must have Astropy units, got {type(value)}"


def assert_is_time_quantity(value: Any, name: str = "value") -> None:
    """Assert that a value is a time quantity."""
    assert_has_units(value, name)
    assert is_time_quantity(value), f"{name} must be a time quantity, got {value.unit}"


def assert_is_frequency_quantity(value: Any, name: str = "value") -> None:
    """Assert that a value is a frequency quantity."""
    assert_has_units(value, name)
    assert is_frequency_quantity(value), f"{name} must be a frequency quantity, got {value.unit}"


def assert_is_frequency_rate_quantity(value: Any, name: str = "value") -> None:
    """Assert that a value is a frequency rate quantity."""
    assert_has_units(value, name)
    assert is_frequency_rate_quantity(
        value
    ), f"{name} must be a frequency rate quantity, got {value.unit}"


def assert_is_angle_quantity(value: Any, name: str = "value") -> None:
    """Assert that a value is an angle quantity."""
    assert_has_units(value, name)
    assert is_angle_quantity(value), f"{name} must be an angle quantity, got {value.unit}"


def assert_is_angular_velocity_quantity(value: Any, name: str = "value") -> None:
    """Assert that a value is an angular velocity quantity."""
    assert_has_units(value, name)
    assert is_angular_velocity_quantity(
        value
    ), f"{name} must be an angular velocity quantity, got {value.unit}"


def assert_is_dimensionless_quantity(value: Any, name: str = "value") -> None:
    """Assert that a value is dimensionless."""
    assert is_dimensionless_quantity(value), f"{name} must be dimensionless, got {type(value)}"


def validate_array_units(array: Union[np.ndarray, List], expected_type: str = None) -> bool:
    """
    Validate that all elements in an array have appropriate units.

    Parameters:
    -----------
    array : array-like
        The array to validate
    expected_type : str, optional
        Expected type for all elements

    Returns:
    --------
    bool
        True if all elements have appropriate units, False otherwise
    """
    if len(array) == 0:
        return True

    # Check first element to determine if it's a quantity array
    first_element = array[0]
    if not has_units(first_element):
        return False

    # Validate all elements have the same unit type
    for i, element in enumerate(array):
        if not validate_units(element, expected_type):
            return False

    return True


def assert_array_has_units(array: Union[np.ndarray, List], name: str = "array") -> None:
    """Assert that all elements in an array have Astropy units."""
    assert len(array) > 0, f"{name} cannot be empty"
    assert has_units(array[0]), f"{name} elements must have Astropy units, got {type(array[0])}"
    assert validate_array_units(array), f"All {name} elements must have consistent units"


def assert_array_is_time_quantity(array: Union[np.ndarray, List], name: str = "array") -> None:
    """Assert that all elements in an array are time quantities."""
    assert_array_has_units(array, name)
    assert validate_array_units(array, "time"), f"All {name} elements must be time quantities"


def assert_array_is_frequency_quantity(array: Union[np.ndarray, List], name: str = "array") -> None:
    """Assert that all elements in an array are frequency quantities."""
    assert_array_has_units(array, name)
    assert validate_array_units(
        array, "frequency"
    ), f"All {name} elements must be frequency quantities"


def assert_array_is_angle_quantity(array: Union[np.ndarray, List], name: str = "array") -> None:
    """Assert that all elements in an array are angle quantities."""
    assert_array_has_units(array, name)
    assert validate_array_units(array, "angle"), f"All {name} elements must be angle quantities"


def get_units_info(value: Any) -> str:
    """Get a string description of the units for a value."""
    if not has_units(value):
        return f"no units ({type(value)})"
    else:
        return f"units: {value.unit}"


def get_array_units_info(array: Union[np.ndarray, List]) -> str:
    """Get a string description of the units for an array."""
    if len(array) == 0:
        return "empty array"

    first_element = array[0]
    if not has_units(first_element):
        return f"no units ({type(first_element)})"
    else:
        return f"units: {first_element.unit}"


# Pytest fixtures for common test scenarios
@pytest.fixture
def time_quantities():
    """Fixture providing various time quantities for testing."""
    return {
        "microseconds": np.array([1.0, 2.0, 3.0]) * u.us,
        "seconds": np.array([1e-6, 2e-6, 3e-6]) * u.s,
        "days": np.array([56000.0, 56001.0, 56002.0]) * u.d,
        "minutes": np.array([1.0, 2.0, 3.0]) * u.min,
        "hours": np.array([1.0, 2.0, 3.0]) * u.h,
    }


@pytest.fixture
def frequency_quantities():
    """Fixture providing various frequency quantities for testing."""
    return {
        "Hz": np.array([100.0, 200.0, 300.0]) * u.Hz,
        "MHz": np.array([100.0, 200.0, 300.0]) * u.MHz,
        "GHz": np.array([1.0, 2.0, 3.0]) * u.GHz,
    }


@pytest.fixture
def angle_quantities():
    """Fixture providing various angle quantities for testing."""
    return {
        "radians": np.array([1.0, 2.0, 3.0]) * u.rad,
        "degrees": np.array([57.3, 114.6, 171.9]) * u.deg,
        "arcseconds": np.array([3600.0, 7200.0, 10800.0]) * u.arcsec,
        "arcminutes": np.array([60.0, 120.0, 180.0]) * u.arcmin,
    }


@pytest.fixture
def dimensionless_quantities():
    """Fixture providing dimensionless quantities for testing."""
    return {
        "plain_array": np.array([1.0, 2.0, 3.0]),
        "dimensionless": np.array([1.0, 2.0, 3.0]) * u.dimensionless_unscaled,
        "ratio": np.array([1.0, 2.0, 3.0]) * u.one,
    }


# Test functions for the utilities
class TestUnitsUtils:
    """Test the units testing utilities."""

    def test_has_units(self):
        """Test has_units function."""
        # Test with units
        assert has_units(1.0 * u.s)
        assert has_units(np.array([1.0, 2.0]) * u.Hz)

        # Test without units
        assert not has_units(1.0)
        assert not has_units(np.array([1.0, 2.0]))

    def test_is_time_quantity(self):
        """Test is_time_quantity function."""
        # Test time quantities
        assert is_time_quantity(1.0 * u.s)
        assert is_time_quantity(1.0 * u.us)
        assert is_time_quantity(1.0 * u.d)
        assert is_time_quantity(np.array([1.0, 2.0]) * u.s)

        # Test non-time quantities
        assert not is_time_quantity(1.0 * u.Hz)
        assert not is_time_quantity(1.0 * u.rad)
        assert not is_time_quantity(1.0)

    def test_is_frequency_quantity(self):
        """Test is_frequency_quantity function."""
        # Test frequency quantities
        assert is_frequency_quantity(1.0 * u.Hz)
        assert is_frequency_quantity(1.0 * u.MHz)
        assert is_frequency_quantity(1.0 * u.GHz)
        assert is_frequency_quantity(np.array([1.0, 2.0]) * u.Hz)

        # Test non-frequency quantities
        assert not is_frequency_quantity(1.0 * u.s)
        assert not is_frequency_quantity(1.0 * u.rad)
        assert not is_frequency_quantity(1.0)

    def test_is_angle_quantity(self):
        """Test is_angle_quantity function."""
        # Test angle quantities
        assert is_angle_quantity(1.0 * u.rad)
        assert is_angle_quantity(1.0 * u.deg)
        assert is_angle_quantity(1.0 * u.arcsec)
        assert is_angle_quantity(np.array([1.0, 2.0]) * u.rad)

        # Test non-angle quantities
        assert not is_angle_quantity(1.0 * u.s)
        assert not is_angle_quantity(1.0 * u.Hz)
        assert not is_angle_quantity(1.0)

    def test_is_dimensionless_quantity(self):
        """Test is_dimensionless_quantity function."""
        # Test dimensionless quantities
        assert is_dimensionless_quantity(1.0)
        assert is_dimensionless_quantity(np.array([1.0, 2.0]))
        assert is_dimensionless_quantity(1.0 * u.dimensionless_unscaled)
        assert is_dimensionless_quantity(1.0 * u.one)

        # Test non-dimensionless quantities
        assert not is_dimensionless_quantity(1.0 * u.s)
        assert not is_dimensionless_quantity(1.0 * u.Hz)
        assert not is_dimensionless_quantity(1.0 * u.rad)

    def test_validate_units(self):
        """Test validate_units function."""
        # Test time validation
        assert validate_units(1.0 * u.s, "time")
        assert validate_units(1.0 * u.us, "time")
        assert not validate_units(1.0 * u.Hz, "time")

        # Test frequency validation
        assert validate_units(1.0 * u.Hz, "frequency")
        assert validate_units(1.0 * u.MHz, "frequency")
        assert not validate_units(1.0 * u.s, "frequency")

        # Test angle validation
        assert validate_units(1.0 * u.rad, "angle")
        assert validate_units(1.0 * u.deg, "angle")
        assert not validate_units(1.0 * u.s, "angle")

        # Test dimensionless validation
        assert validate_units(1.0, "dimensionless")
        assert validate_units(1.0 * u.dimensionless_unscaled, "dimensionless")
        assert not validate_units(1.0 * u.s, "dimensionless")

    def test_assert_functions(self):
        """Test assertion functions."""
        # Test successful assertions
        assert_has_units(1.0 * u.s, "test value")
        assert_is_time_quantity(1.0 * u.s, "test value")
        assert_is_frequency_quantity(1.0 * u.Hz, "test value")
        assert_is_angle_quantity(1.0 * u.rad, "test value")
        assert_is_dimensionless_quantity(1.0, "test value")

        # Test array assertions
        assert_array_has_units(np.array([1.0, 2.0]) * u.s, "test array")
        assert_array_is_time_quantity(np.array([1.0, 2.0]) * u.s, "test array")
        assert_array_is_frequency_quantity(np.array([1.0, 2.0]) * u.Hz, "test array")
        assert_array_is_angle_quantity(np.array([1.0, 2.0]) * u.rad, "test array")

    def test_assert_functions_fail(self):
        """Test that assertion functions fail appropriately."""
        # Test failing assertions
        with pytest.raises(AssertionError):
            assert_has_units(1.0, "test value")

        with pytest.raises(AssertionError):
            assert_is_time_quantity(1.0 * u.Hz, "test value")

        with pytest.raises(AssertionError):
            assert_is_frequency_quantity(1.0 * u.s, "test value")

        with pytest.raises(AssertionError):
            assert_is_angle_quantity(1.0 * u.s, "test value")

        with pytest.raises(AssertionError):
            assert_is_dimensionless_quantity(1.0 * u.s, "test value")

    def test_fixtures(
        self, time_quantities, frequency_quantities, angle_quantities, dimensionless_quantities
    ):
        """Test that fixtures provide correct quantities."""
        # Test time quantities
        for name, quantity in time_quantities.items():
            assert_has_units(quantity, f"time quantity {name}")
            assert_is_time_quantity(quantity, f"time quantity {name}")

        # Test frequency quantities
        for name, quantity in frequency_quantities.items():
            assert_has_units(quantity, f"frequency quantity {name}")
            assert_is_frequency_quantity(quantity, f"frequency quantity {name}")

        # Test angle quantities
        for name, quantity in angle_quantities.items():
            assert_has_units(quantity, f"angle quantity {name}")
            assert_is_angle_quantity(quantity, f"angle quantity {name}")

        # Test dimensionless quantities
        for name, quantity in dimensionless_quantities.items():
            assert_is_dimensionless_quantity(quantity, f"dimensionless quantity {name}")
