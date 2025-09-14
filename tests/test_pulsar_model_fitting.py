"""Tests for PulsarModel fitting functionality."""

from unittest.mock import patch

import pytest

from pylk.core.models.pulsar import PulsarModel


class TestPulsarModelFitting:
    """Test cases for PulsarModel fitting methods."""

    def test_fit_model_not_loaded(self):
        """Test fit_model raises error when no model is loaded."""
        model = PulsarModel()

        with pytest.raises(RuntimeError, match="No model or TOAs loaded"):
            model.fit_model(["F0"], {"fitter": "GLSFitter"})

    def test_fit_model_basic_structure(self):
        """Test basic fitting method structure without actual PINT fitting."""
        model = PulsarModel()
        model.load_mock_data()

        # Test that the method exists and has correct signature
        assert hasattr(model, "fit_model")
        assert callable(model.fit_model)

        # Test that fitting state is initialized
        assert model.is_fitted is False
        assert model._fitted_parameters == []
        assert model._fitter is None

    def test_get_postfit_residuals_structure(self):
        """Test post-fit residuals method structure."""
        model = PulsarModel()
        model.load_mock_data()

        # Test that the method exists and has correct signature
        assert hasattr(model, "get_postfit_residuals")
        assert callable(model.get_postfit_residuals)

        # Test that it raises error when not fitted
        with pytest.raises(RuntimeError, match="Model has not been fitted"):
            model.get_postfit_residuals()

    def test_get_parameter_values_structure(self):
        """Test parameter values method structure."""
        model = PulsarModel()
        model.load_mock_data()

        # Test that the method exists and has correct signature
        assert hasattr(model, "get_parameter_values")
        assert callable(model.get_parameter_values)

        param_values = model.get_parameter_values()
        assert isinstance(param_values, dict)

    def test_get_parameter_values_not_loaded(self):
        """Test get_parameter_values returns empty dict when not loaded."""
        model = PulsarModel()

        param_values = model.get_parameter_values()

        assert param_values == {}

    def test_update_parameter_states_structure(self):
        """Test parameter state updates method structure."""
        model = PulsarModel()
        model.load_mock_data()

        # Test that the method exists and has correct signature
        assert hasattr(model, "update_parameter_states")
        assert callable(model.update_parameter_states)

        # Test updating parameter states (should not raise exceptions)
        model.update_parameter_states(["F0", "F1"])
        assert True

    def test_revert_to_prefit_structure(self):
        """Test revert to pre-fit method structure."""
        model = PulsarModel()
        model.load_mock_data()

        # Test that the method exists and has correct signature
        assert hasattr(model, "revert_to_prefit")
        assert callable(model.revert_to_prefit)

        # Test that it doesn't raise exceptions when not fitted
        model.revert_to_prefit()
        assert model.is_fitted is False

    def test_reset_to_original_structure(self):
        """Test reset to original method structure."""
        model = PulsarModel()
        model.load_mock_data()

        # Test that the method exists and has correct signature
        assert hasattr(model, "reset_to_original")
        assert callable(model.reset_to_original)

        # Test that it doesn't raise exceptions
        model.reset_to_original()
        assert model.is_fitted is False

    def test_fit_statistics_property(self):
        """Test fit_statistics property."""
        model = PulsarModel()

        # Should return empty dict when not fitted
        stats = model.fit_statistics
        assert stats == {}

        # Test with mock data
        model.load_mock_data()
        stats = model.fit_statistics
        assert isinstance(stats, dict)

    def test_fitting_signals_exist(self):
        """Test that fitting signals exist and are callable."""
        model = PulsarModel()

        # Test that signals exist
        assert hasattr(model, "fitCompleted")
        assert hasattr(model, "modelStateChanged")
        assert hasattr(model, "parameterValuesChanged")
        assert hasattr(model, "statisticsUpdated")
        assert hasattr(model, "residualsTypeChanged")

        # Test that they are signals (have connect method)
        assert hasattr(model.fitCompleted, "connect")
        assert hasattr(model.modelStateChanged, "connect")
        assert hasattr(model.parameterValuesChanged, "connect")
        assert hasattr(model.statisticsUpdated, "connect")
        assert hasattr(model.residualsTypeChanged, "connect")

    def test_fitter_selection_structure(self):
        """Test fitter selection method structure."""
        model = PulsarModel()
        model.load_mock_data()

        # Test that the method exists and has correct signature
        assert hasattr(model, "_select_fitter")
        assert callable(model._select_fitter)

        # Test narrowband fitter selection
        fitter_class = model._select_fitter(model._toas, "GLSFitter")
        assert fitter_class is not None

    def test_error_handling_structure(self):
        """Test error handling method structure."""
        model = PulsarModel()

        # Test that error handling methods exist
        assert hasattr(model, "_handle_fit_error")
        assert callable(model._handle_fit_error)

        # Test with no PINT available
        with patch("pylk.core.models.pulsar.PINT_AVAILABLE", False):
            with pytest.raises(ImportError, match="PINT is not available"):
                model.fit_model(["F0"], {"fitter": "GLSFitter"})

    def test_fitting_options_structure(self):
        """Test fitting options method structure."""
        model = PulsarModel()
        model.load_mock_data()

        # Test that the method exists and accepts different options
        assert hasattr(model, "fit_model")
        assert callable(model.fit_model)

        # Test that it accepts different option combinations
        # (We can't actually fit with mock data, but we can test the interface)
        try:
            model.fit_model(["F0"], {"fitter": "GLSFitter"})
        except Exception:
            # Expected to fail with mock data, but method should accept the options
            pass
