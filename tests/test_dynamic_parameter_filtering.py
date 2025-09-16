"""Tests for dynamic parameter filtering based on PINT's parameter system."""

from unittest.mock import Mock, patch

import pytest

from pylk.core.models.pulsar import PulsarModel


class TestDynamicParameterFiltering:
    """Test dynamic parameter filtering functionality."""

    def test_get_fittable_parameters_pint_available(self):
        """Test getting fittable parameters when PINT is available."""
        model = PulsarModel(backend="pint")

        # Mock the pulsar and model
        mock_pulsar = Mock()
        mock_pint_model = Mock()
        mock_pint_model.fittable_params = ["F0", "F1", "RAJ", "DECJ"]
        mock_pulsar.model = mock_pint_model
        model._pulsar = mock_pulsar

        # Test getting fittable parameters
        fittable = model.get_fittable_parameters()
        assert fittable == ["F0", "F1", "RAJ", "DECJ"]

    def test_get_fittable_parameters_no_model(self):
        """Test getting fittable parameters when no model is loaded."""
        model = PulsarModel()
        fittable = model.get_fittable_parameters()
        assert fittable == []

    def test_get_parameters_for_gui_no_model(self):
        """Test getting parameters for GUI when no model is loaded."""
        model = PulsarModel()
        params = model.get_parameters_for_gui()
        assert params == []

    def test_get_parameter_groups_no_model(self):
        """Test getting parameter groups when no model is loaded."""
        model = PulsarModel()
        groups = model.get_parameter_groups()
        assert groups == {}

    def test_get_parameter_info_nonexistent(self):
        """Test getting parameter info for non-existent parameter."""
        model = PulsarModel(backend="pint")

        # Create a custom mock model class that raises AttributeError
        class MockModel:
            def __init__(self):
                self.params = ["F0"]
                self.fittable_params = ["F0"]

            def __getattr__(self, name):
                raise AttributeError("No attribute BAD_PARAM")

        # Set up model
        mock_pulsar = Mock()
        mock_pint_model = MockModel()
        mock_pulsar.model = mock_pint_model
        model._pulsar = mock_pulsar

        info = model.get_parameter_info("BAD_PARAM")
        assert info == {}

    @patch("pint.models.timing_model.ignore_params", {"TZRMJD", "TZRFRQ"})
    def test_get_parameters_for_gui_with_ignore_params(self):
        """Test GUI parameter filtering with PINT's ignore_params."""
        model = PulsarModel(backend="pint")

        # Create a custom mock model class
        class MockModel:
            def __init__(self):
                self.params = ["F0", "TZRMJD", "TZRFRQ"]
                self.fittable_params = ["F0", "TZRMJD", "TZRFRQ"]

                # Mock parameters
                self._f0 = Mock()
                self._f0.paramType = "floatParameter"
                self._f0.quantity = 100.0

                self._tzrmjd = Mock()
                self._tzrmjd.paramType = "floatParameter"
                self._tzrmjd.quantity = 55000.0

                self._tzrfrq = Mock()
                self._tzrfrq.paramType = "floatParameter"
                self._tzrfrq.quantity = 1400.0

                self._param_objects = {
                    "F0": self._f0,
                    "TZRMJD": self._tzrmjd,
                    "TZRFRQ": self._tzrfrq,
                }

            def __getattr__(self, name):
                if name in self._param_objects:
                    return self._param_objects[name]
                raise AttributeError(f"No attribute {name}")

        # Set up model
        mock_pulsar = Mock()
        mock_pint_model = MockModel()
        mock_pulsar.model = mock_pint_model
        model._pulsar = mock_pulsar

        gui_params = model.get_parameters_for_gui()

        # Should exclude TZRMJD and TZRFRQ (in ignore list) but include F0
        assert gui_params == ["F0"]

    def test_get_parameter_info_basic(self):
        """Test getting detailed parameter information."""
        model = PulsarModel(backend="pint")

        # Create a custom mock model class
        class MockModel:
            def __init__(self):
                self.params = ["F0"]
                self.fittable_params = ["F0"]

                # Mock parameter
                self._f0 = Mock()
                self._f0.paramType = "floatParameter"
                self._f0.quantity = 100.0
                self._f0.frozen = False
                self._f0.units = "Hz"
                self._f0.uncertainty = 0.1
                self._f0.description = "Spin frequency"

                self._param_objects = {"F0": self._f0}

            def __getattr__(self, name):
                if name in self._param_objects:
                    return self._param_objects[name]
                raise AttributeError(f"No attribute {name}")

        # Set up model
        mock_pulsar = Mock()
        mock_pint_model = MockModel()
        mock_pulsar.model = mock_pint_model
        model._pulsar = mock_pulsar

        with patch("pint.models.timing_model.ignore_params", set()):
            info = model.get_parameter_info("F0")

            assert info["name"] == "F0"
            assert info["fittable"] is True
            assert info["frozen"] is False
            assert info["has_quantity"] is True
            assert info["is_func_param"] is False
            assert info["is_mask_param"] is False
            assert info["in_ignore_list"] is False
            assert info["units"] == "Hz"
            assert info["value"] == 100.0
            assert info["uncertainty"] == 0.1
            assert info["description"] == "Spin frequency"

    def test_get_parameter_groups(self):
        """Test getting parameters grouped by component."""
        model = PulsarModel(backend="pint")

        # Create a custom mock model class
        class MockModel:
            def __init__(self):
                self.params = ["F0", "F1", "RAJ", "DECJ"]
                self.fittable_params = ["F0", "F1", "RAJ", "DECJ"]

                # Mock components
                self.components = {
                    "Spindown": Mock(params=["F0", "F1"]),
                    "Astrometry": Mock(params=["RAJ", "DECJ"]),
                }

                # Mock parameters
                self._param_objects = {}
                for param_name in self.params:
                    param = Mock()
                    param.paramType = "floatParameter"
                    param.quantity = 100.0
                    self._param_objects[param_name] = param

            def __getattr__(self, name):
                if name in self._param_objects:
                    return self._param_objects[name]
                raise AttributeError(f"No attribute {name}")

        # Set up model
        mock_pulsar = Mock()
        mock_pint_model = MockModel()
        mock_pulsar.model = mock_pint_model
        model._pulsar = mock_pulsar

        with patch("pint.models.timing_model.ignore_params", set()):
            groups = model.get_parameter_groups()

            assert "Spindown" in groups
            assert "Astrometry" in groups
            assert set(groups["Spindown"]) == {"F0", "F1"}
            assert set(groups["Astrometry"]) == {"RAJ", "DECJ"}

    def test_parameter_filtering_with_func_parameters(self):
        """Test that function parameters are properly filtered out."""
        model = PulsarModel(backend="pint")

        # Create a custom mock model class
        class MockModel:
            def __init__(self):
                self.params = ["F0", "AGE"]
                self.fittable_params = ["F0", "AGE"]

                # Mock parameters
                self._f0 = Mock()
                self._f0.paramType = "floatParameter"
                self._f0.quantity = 100.0

                self._age = Mock()
                self._age.paramType = "funcParameter"  # This should be filtered out
                self._age.quantity = 1000.0

                self._param_objects = {
                    "F0": self._f0,
                    "AGE": self._age,
                }

            def __getattr__(self, name):
                if name in self._param_objects:
                    return self._param_objects[name]
                raise AttributeError(f"No attribute {name}")

        # Set up model
        mock_pulsar = Mock()
        mock_pint_model = MockModel()
        mock_pulsar.model = mock_pint_model
        model._pulsar = mock_pulsar

        with patch("pint.models.timing_model.ignore_params", set()):
            gui_params = model.get_parameters_for_gui()

            # Should exclude AGE (func parameter) but include F0
            assert gui_params == ["F0"]


class TestParameterFilteringIntegration:
    """Integration tests for parameter filtering with real PINT models."""

    @pytest.mark.skipif(not PulsarModel.PINT_AVAILABLE, reason="PINT not available")
    def test_real_pint_model_parameter_filtering(self):
        """Test parameter filtering with a real PINT model."""
        model = PulsarModel(backend="pint")
        model.load_mock_data()  # Use mock data for testing

        # Test that we can get parameter information
        fittable = model.get_fittable_parameters()
        assert isinstance(fittable, list)

        gui_params = model.get_parameters_for_gui()
        assert isinstance(gui_params, list)

        groups = model.get_parameter_groups()
        assert isinstance(groups, dict)

        # Test parameter info for a known parameter
        if gui_params:
            param_info = model.get_parameter_info(gui_params[0])
            assert isinstance(param_info, dict)
            assert "name" in param_info
            assert "fittable" in param_info
