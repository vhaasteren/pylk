"""Mock PINT timing model for testing purposes."""

from __future__ import annotations


class MockModel:
    """Mock PINT timing model that satisfies the PINT interface requirements.

    This class provides a minimal implementation of the PINT timing model interface
    needed for the Pylk GUI to function with synthetic data.
    """

    def __init__(self, psr_name: str = "MOCK") -> None:
        """Initialize the mock model.

        Args:
            psr_name: Name of the mock pulsar (default: "MOCK")
        """
        # Create a mock PSR attribute that mimics PINT's model.PSR.value
        self.PSR = type("PSR", (), {"value": psr_name})()

        # Add other minimal attributes that might be accessed
        # These are set to None or empty values to avoid errors
        self.F0 = None
        self.F1 = None
        self.PEPOCH = None

        # Add components attribute for parameter selection widget compatibility
        self.components = self._create_mock_components()

        # Add fittable_params for parameter filtering
        self.fittable_params = ["F0", "F1", "RA", "DEC", "PMRA", "PMDEC"]

        # Add params attribute (list of all parameters)
        self.params = ["F0", "F1", "F2", "RA", "DEC", "PMRA", "PMDEC", "DM", "DM1"]

        # Add mock parameter objects with frozen attribute
        self._create_mock_parameters()

    def __str__(self) -> str:
        """String representation of the mock model."""
        return f"MockModel(PSR={self.PSR.value})"

    def __repr__(self) -> str:
        """Detailed string representation of the mock model."""
        return f"MockModel(psr_name='{self.PSR.value}')"

    def _create_mock_components(self) -> dict:
        """Create mock components for parameter selection widget compatibility."""

        # Create mock component classes that mimic PINT component structure
        class MockComponent:
            def __init__(self, name: str, params: list[str]) -> None:
                self.name = name
                self.params = params

        # Create components similar to real PINT models
        components = {
            "Spindown": MockComponent("Spindown", ["F0", "F1", "F2"]),
            "Astrometry": MockComponent("Astrometry", ["RA", "DEC", "PMRA", "PMDEC"]),
            "Dispersion": MockComponent("Dispersion", ["DM", "DM1"]),
        }

        return components

    def _create_mock_parameters(self) -> None:
        """Create mock parameter objects with frozen attribute."""

        class MockParameter:
            def __init__(self, name: str, frozen: bool = False) -> None:
                self.name = name
                self.frozen = frozen
                # Add quantity attribute that parameter widget expects
                self.quantity = 1.0  # Mock value

        # Create mock parameters - most are not frozen (fittable)
        for param_name in self.params:
            # F2 and DM1 are typically frozen in real models
            frozen = param_name in ["F2", "DM1"]
            setattr(self, param_name, MockParameter(param_name, frozen))

    def __getitem__(self, key: str):
        """Enable subscriptable access like model[param_name]."""
        if hasattr(self, key):
            return getattr(self, key)
        else:
            # Return a mock parameter if not found
            class MockParameter:
                def __init__(self, name: str) -> None:
                    self.name = name
                    self.frozen = True
                    self.quantity = None

            return MockParameter(key)
