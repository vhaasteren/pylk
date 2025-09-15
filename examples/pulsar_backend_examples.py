#!/usr/bin/env python3
"""
Pulsar Backend Examples

This script demonstrates how to use the Pylk pulsar backend system
with both MockPulsar and PintPulsar backends.
"""

from pathlib import Path

import matplotlib.pyplot as plt

# Import Pylk pulsar classes
from pylk.core.models import MockPulsar, PintPulsar, PulsarModel
from pylk.core.test_data import SIMPLE_PULSAR_PAR, SIMPLE_PULSAR_TIM


def example_mock_pulsar():
    """Example using MockPulsar for fast testing."""
    print("=== MockPulsar Example ===")

    # Create mock pulsar with different complexity levels
    for complexity in ["simple", "medium", "complex"]:
        print(f"\nCreating {complexity} mock pulsar...")
        pulsar = MockPulsar(complexity=complexity, n_toas=50)

        # Access backend objects directly
        model = pulsar.model
        toas = pulsar.toas
        residuals = pulsar.residuals

        # Check units
        print(f"  F0: {model.F0.value} (units: {model.F0.value.unit})")
        print(f"  MJDs: {toas.get_mjds()[:3]} (units: {toas.get_mjds().unit})")
        print(f"  Residuals: {residuals.time_resids[:3]} (units: {residuals.time_resids.unit})")

        # Perform fitting
        print(f"  Fitting {complexity} model...")
        pulsar.fit()
        print(f"  Chi-squared: {residuals.chi2:.2f}")


def example_pint_pulsar():
    """Example using PintPulsar with string data."""
    print("\n=== PintPulsar Example ===")

    try:
        # Create PintPulsar from string data
        pulsar = PintPulsar(par_content=SIMPLE_PULSAR_PAR, tim_content=SIMPLE_PULSAR_TIM)

        # Access PINT objects directly
        model = pulsar.model
        toas = pulsar.toas
        residuals = pulsar.residuals

        print(f"  Model type: {type(model).__name__}")
        print(f"  TOAs type: {type(toas).__name__}")
        print(f"  Residuals type: {type(residuals).__name__}")

        # Check units
        f0_val = model.F0.value
        if hasattr(f0_val, "unit"):
            print(f"  F0: {f0_val} (units: {f0_val.unit})")
        else:
            print(f"  F0: {f0_val} (no units)")

        mjds = toas.get_mjds()
        if hasattr(mjds, "unit"):
            print(f"  MJDs: {mjds[:3]} (units: {mjds.unit})")
        else:
            print(f"  MJDs: {mjds[:3]} (no units)")

        res = residuals.time_resids
        if hasattr(res, "unit"):
            print(f"  Residuals: {res[:3]} (units: {res.unit})")
        else:
            print(f"  Residuals: {res[:3]} (no units)")

        # Perform fitting
        print("  Fitting model...")
        pulsar.fit()
        print(f"  Chi-squared: {residuals.chi2:.2f}")

    except ImportError:
        print("  PINT not available, skipping PintPulsar example")


def example_backend_agnostic():
    """Example using PulsarModel for backend-agnostic code."""
    print("\n=== Backend-Agnostic Example ===")

    # Test both backends
    for backend in ["mock", "pint"]:
        print(f"\nUsing {backend} backend...")

        try:
            model = PulsarModel(backend=backend)

            if backend == "mock":
                # Load mock data
                model.load_mock_data(complexity="simple", n_toas=30)
            else:
                # Load PINT data from strings
                model.load_from_strings(SIMPLE_PULSAR_PAR, SIMPLE_PULSAR_TIM)

            # Access data through unified interface
            print(f"  Backend type: {model.backend_type}")
            print(f"  Model loaded: {model.is_loaded}")
            print(f"  Number of TOAs: {model.toas.ntoas}")

            # Get residuals data
            residuals_data = model.compute_prefit_residuals()
            print(f"  Residuals RMS: {residuals_data['rms_us']:.2f} μs")
            print(f"  Chi-squared: {residuals_data['chi2']:.2f}")

        except Exception as e:
            print(f"  Error with {backend} backend: {e}")


def example_units_handling():
    """Example demonstrating proper units handling."""
    print("\n=== Units Handling Example ===")

    # Create mock pulsar
    pulsar = MockPulsar(complexity="simple", n_toas=20)

    # Get data with units
    mjds = pulsar.toas.get_mjds()
    residuals = pulsar.residuals.time_resids
    errors = pulsar.toas.get_errors()
    freqs = pulsar.toas.freqs

    print(f"  MJDs: {mjds[:3]} (units: {mjds.unit})")
    print(f"  Residuals: {residuals[:3]} (units: {residuals.unit})")
    print(f"  Errors: {errors[:3]} (units: {errors.unit})")
    print(f"  Frequencies: {freqs[:3]} (units: {freqs.unit})")

    # Convert units for display
    mjd_days = mjds.to("d").value
    residuals_us = residuals.to("us").value
    errors_us = errors.to("us").value

    print(f"  MJD values: {mjd_days[:3]} (days)")
    print(f"  Residual values: {residuals_us[:3]} (microseconds)")
    print(f"  Error values: {errors_us[:3]} (microseconds)")


def example_plotting():
    """Example demonstrating units-aware plotting."""
    print("\n=== Plotting Example ===")

    # Create mock pulsar
    pulsar = MockPulsar(complexity="medium", n_toas=100)

    # Get data with units
    mjds = pulsar.toas.get_mjds()
    residuals = pulsar.residuals.time_resids
    errors = pulsar.toas.get_errors()

    # Convert to display units
    mjd_days = mjds.to("d").value
    residuals_us = residuals.to("us").value
    errors_us = errors.to("us").value

    # Create plot
    plt.figure(figsize=(10, 6))
    plt.errorbar(mjd_days, residuals_us, yerr=errors_us, fmt="o", alpha=0.7)
    plt.xlabel("MJD (days)")
    plt.ylabel("Residuals (μs)")
    plt.title("Pulsar Residuals with Proper Units")
    plt.grid(True, alpha=0.3)

    # Save plot
    output_path = Path("pulsar_residuals_example.png")
    plt.savefig(output_path, dpi=150, bbox_inches="tight")
    print(f"  Plot saved to: {output_path}")
    plt.close()


def example_performance_comparison():
    """Example comparing performance between backends."""
    print("\n=== Performance Comparison ===")

    import time

    # Test MockPulsar performance
    print("Testing MockPulsar performance...")
    start_time = time.time()

    mock_pulsar = MockPulsar(complexity="simple", n_toas=1000)
    mock_pulsar.fit()

    mock_time = time.time() - start_time
    print(f"  MockPulsar: {mock_time:.3f} seconds")

    # Test PintPulsar performance (if available)
    try:
        print("Testing PintPulsar performance...")
        start_time = time.time()

        pint_pulsar = PintPulsar(par_content=SIMPLE_PULSAR_PAR, tim_content=SIMPLE_PULSAR_TIM)
        pint_pulsar.fit()

        pint_time = time.time() - start_time
        print(f"  PintPulsar: {pint_time:.3f} seconds")
        print(f"  Speedup: {pint_time/mock_time:.1f}x faster with MockPulsar")

    except ImportError:
        print("  PINT not available, skipping PintPulsar performance test")


def example_error_handling():
    """Example demonstrating error handling."""
    print("\n=== Error Handling Example ===")

    # Test invalid backend
    try:
        model = PulsarModel(backend="invalid")
    except ValueError as e:
        print(f"  Invalid backend error: {e}")

    # Test file not found
    try:
        model = PulsarModel(backend="pint")
        model.load("nonexistent.par", "nonexistent.tim")
    except FileNotFoundError as e:
        print(f"  File not found error: {e}")

    # Test PINT not available
    try:
        import pint  # noqa: F401

        print("  PINT is available")
    except ImportError:
        print("  PINT not available, using MockPulsar for testing")
        model = PulsarModel(backend="mock")
        model.load_mock_data(complexity="simple", n_toas=10)
        print("  Successfully created MockPulsar as fallback")


def main():
    """Run all examples."""
    print("Pylk Pulsar Backend Examples")
    print("=" * 40)

    # Run examples
    example_mock_pulsar()
    example_pint_pulsar()
    example_backend_agnostic()
    example_units_handling()
    example_plotting()
    example_performance_comparison()
    example_error_handling()

    print("\n" + "=" * 40)
    print("Examples completed!")


if __name__ == "__main__":
    main()
