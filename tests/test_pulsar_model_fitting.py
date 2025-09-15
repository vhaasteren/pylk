"""Tests for PulsarModel fitting functionality.

This test file implements the test-first development approach for PINT fitting logic.
All tests are written BEFORE implementation and should initially fail (Red phase).
"""

import pytest
from unittest.mock import Mock, patch
from io import StringIO

from pylk.core.models.pulsar import PulsarModel
from pylk.core.models.mock_pulsar import MockPulsar
from pylk.core.models.pint_pulsar import PintPulsar


class TestPulsarModelFitting:
    """Test PulsarModel fitting functionality with units preservation."""

    def test_fit_model_basic_mock(self) -> None:
        """Test basic fitting functionality with MockPulsar backend."""
        model = PulsarModel(backend="mock")
        model.load_mock_data()
        
        # Test fitting
        results = model.fit_model(["F0"], {"fitter": "GLSFitter"})
        
        assert results["success"] is True
        assert "statistics" in results
        assert "parameters" in results
        assert model.is_fitted is True

    def test_fit_model_basic_pint(self) -> None:
        """Test basic fitting functionality with PintPulsar backend."""
        if not PulsarModel.PINT_AVAILABLE:
            pytest.skip("PINT not available")
            
        model = PulsarModel(backend="pint")
        # Load test data using StringIO
        from pylk.core.test_data.pulsar_test_data import SIMPLE_PULSAR_PAR, SIMPLE_PULSAR_TIM
        par_file = StringIO(SIMPLE_PULSAR_PAR)
        tim_file = StringIO(SIMPLE_PULSAR_TIM)
        model.load(par_file, tim_file)
        
        # Test fitting
        results = model.fit_model(["F0"], {"fitter": "GLSFitter"})
        
        assert results["success"] is True
        assert "statistics" in results
        assert "parameters" in results
        assert model.is_fitted is True

    def test_fit_model_units_preservation(self) -> None:
        """Test that units are preserved during fitting."""
        model = PulsarModel(backend="mock")
        model.load_mock_data()
        
        # Get pre-fit data with units
        prefit_data = model.compute_prefit_residuals()
        assert hasattr(prefit_data["mjd"], "unit")
        assert hasattr(prefit_data["res"], "unit")
        assert hasattr(prefit_data["err"], "unit")
        
        # Perform fit
        results = model.fit_model(["F0"], {"fitter": "GLSFitter"})
        
        # Get post-fit data with units
        postfit_data = model.get_postfit_residuals()
        assert hasattr(postfit_data["mjd"], "unit")
        assert hasattr(postfit_data["res"], "unit")
        assert hasattr(postfit_data["err"], "unit")
        
        # Units should be preserved
        assert prefit_data["mjd"].unit == postfit_data["mjd"].unit
        assert prefit_data["res"].unit == postfit_data["res"].unit
        assert prefit_data["err"].unit == postfit_data["err"].unit

    def test_fit_model_multiple_parameters(self) -> None:
        """Test fitting multiple parameters."""
        model = PulsarModel(backend="mock")
        model.load_mock_data()
        
        # Test fitting multiple parameters
        results = model.fit_model(["F0", "F1"], {"fitter": "GLSFitter"})
        
        assert results["success"] is True
        assert "F0" in results["parameters"]
        assert "F1" in results["parameters"]
        assert model.is_fitted is True

    def test_fit_model_different_fitters(self) -> None:
        """Test different fitters work correctly."""
        model = PulsarModel(backend="mock")
        model.load_mock_data()
        
        fitters = ["GLSFitter", "WLSFitter", "PowellFitter"]
        
        for fitter in fitters:
            results = model.fit_model(["F0"], {"fitter": fitter})
            assert results["success"] is True
            assert model.is_fitted is True

    def test_fit_model_fitting_options(self) -> None:
        """Test fitting with different options."""
        model = PulsarModel(backend="mock")
        model.load_mock_data()
        
        # Test with subtract_mean option
        results = model.fit_model(["F0"], {
            "fitter": "GLSFitter",
            "subtract_mean": True,
            "random_models": False
        })
        
        assert results["success"] is True
        assert model.is_fitted is True

    def test_fit_model_error_handling(self) -> None:
        """Test error handling in fitting."""
        model = PulsarModel(backend="mock")
        model.load_mock_data()
        
        # Test with invalid parameter
        with pytest.raises(ValueError, match="Invalid parameter"):
            model.fit_model(["INVALID_PARAM"], {"fitter": "GLSFitter"})
        
        # Test with invalid fitter
        with pytest.raises(ValueError, match="Invalid fitter"):
            model.fit_model(["F0"], {"fitter": "INVALID_FITTER"})

    def test_get_postfit_residuals(self) -> None:
        """Test getting post-fit residuals."""
        model = PulsarModel(backend="mock")
        model.load_mock_data()
        
        # Initially no post-fit residuals
        with pytest.raises(RuntimeError, match="No fit performed"):
            model.get_postfit_residuals()
        
        # Perform fit
        model.fit_model(["F0"], {"fitter": "GLSFitter"})
        
        # Now should have post-fit residuals
        residuals = model.get_postfit_residuals()
        assert "mjd" in residuals
        assert "res" in residuals
        assert "err" in residuals
        assert residuals["type"] == "postfit"
        
        # Check units are preserved
        assert hasattr(residuals["mjd"], "unit")
        assert hasattr(residuals["res"], "unit")
        assert hasattr(residuals["err"], "unit")

    def test_get_parameter_values(self) -> None:
        """Test getting parameter values with units."""
        model = PulsarModel(backend="mock")
        model.load_mock_data()
        
        # Get parameter values
        params = model.get_parameter_values()
        
        assert "F0" in params
        assert "F1" in params
        assert "RAJ" in params
        assert "DECJ" in params
        
        # Check that values have units
        for param_name, param_value in params.items():
            assert hasattr(param_value, "unit")

    def test_update_parameter_states(self) -> None:
        """Test updating parameter states (frozen/unfrozen)."""
        model = PulsarModel(backend="mock")
        model.load_mock_data()
        
        # Test freezing parameters
        model.update_parameter_states(["F0", "F1"])
        
        # Test unfreezing parameters
        model.update_parameter_states(["F0"])
        
        # Should not raise any errors
        assert True

    def test_revert_to_prefit(self) -> None:
        """Test reverting to pre-fit state."""
        model = PulsarModel(backend="mock")
        model.load_mock_data()
        
        # Initially no pre-fit to revert to
        with pytest.raises(RuntimeError, match="No pre-fit state"):
            model.revert_to_prefit()
        
        # Perform fit
        model.fit_model(["F0"], {"fitter": "GLSFitter"})
        
        # Now should be able to revert
        model.revert_to_prefit()
        assert not model.is_fitted

    def test_reset_to_original(self) -> None:
        """Test resetting to original state."""
        model = PulsarModel(backend="mock")
        model.load_mock_data()
        
        # Initially no original to reset to
        with pytest.raises(RuntimeError, match="No original state"):
            model.reset_to_original()
        
        # Perform fit
        model.fit_model(["F0"], {"fitter": "GLSFitter"})
        
        # Now should be able to reset
        model.reset_to_original()
        assert not model.is_fitted

    def test_fit_model_signals(self) -> None:
        """Test that fitting emits appropriate signals."""
        model = PulsarModel(backend="mock")
        model.load_mock_data()
        
        # Mock signal handlers
        fit_completed_called = False
        parameter_values_changed_called = False
        model_state_changed_called = False
        
        def on_fit_completed(results):
            nonlocal fit_completed_called
            fit_completed_called = True
            assert results["success"] is True
        
        def on_parameter_values_changed(params):
            nonlocal parameter_values_changed_called
            parameter_values_changed_called = True
            assert "F0" in params
        
        def on_model_state_changed(state):
            nonlocal model_state_changed_called
            model_state_changed_called = True
            assert state == "postfit"
        
        # Connect signals
        model.fitCompleted.connect(on_fit_completed)
        model.parameterValuesChanged.connect(on_parameter_values_changed)
        model.modelStateChanged.connect(on_model_state_changed)
        
        # Perform fit
        model.fit_model(["F0"], {"fitter": "GLSFitter"})
        
        # Check signals were emitted
        assert fit_completed_called
        assert parameter_values_changed_called
        assert model_state_changed_called

    def test_fit_model_backend_agnostic(self) -> None:
        """Test that fitting works with both backends identically."""
        # Test with MockPulsar
        mock_model = PulsarModel(backend="mock")
        mock_model.load_mock_data()
        
        mock_results = mock_model.fit_model(["F0"], {"fitter": "GLSFitter"})
        
        # Test with PintPulsar (if available)
        if PulsarModel.PINT_AVAILABLE:
            pint_model = PulsarModel(backend="pint")
            from pylk.core.test_data.pulsar_test_data import SIMPLE_PULSAR_PAR, SIMPLE_PULSAR_TIM
            par_file = StringIO(SIMPLE_PULSAR_PAR)
            tim_file = StringIO(SIMPLE_PULSAR_TIM)
            pint_model.load(par_file, tim_file)
            
            pint_results = pint_model.fit_model(["F0"], {"fitter": "GLSFitter"})
            
            # Both should succeed
            assert mock_results["success"] is True
            assert pint_results["success"] is True
            
            # Both should have same structure
            assert "statistics" in mock_results
            assert "statistics" in pint_results
            assert "parameters" in mock_results
            assert "parameters" in pint_results

    def test_fit_model_units_throughout_pipeline(self) -> None:
        """Test that units are preserved throughout the entire fitting pipeline."""
        model = PulsarModel(backend="mock")
        model.load_mock_data()
        
        # Get initial data with units
        initial_data = model.compute_prefit_residuals()
        initial_units = {
            "mjd": initial_data["mjd"].unit,
            "res": initial_data["res"].unit,
            "err": initial_data["err"].unit
        }
        
        # Perform fit
        results = model.fit_model(["F0"], {"fitter": "GLSFitter"})
        
        # Check that results contain units
        assert "statistics" in results
        stats = results["statistics"]
        
        # Check that parameter values have units
        params = model.get_parameter_values()
        for param_name, param_value in params.items():
            assert hasattr(param_value, "unit")
        
        # Check that post-fit residuals have units
        postfit_data = model.get_postfit_residuals()
        assert postfit_data["mjd"].unit == initial_units["mjd"]
        assert postfit_data["res"].unit == initial_units["res"]
        assert postfit_data["err"].unit == initial_units["err"]

    def test_fit_model_no_backend(self) -> None:
        """Test fitting when no backend is loaded."""
        model = PulsarModel(backend="mock")
        # Don't load any data
        
        with pytest.raises(RuntimeError, match="No backend available"):
            model.fit_model(["F0"], {"fitter": "GLSFitter"})

    def test_fit_model_invalid_backend(self) -> None:
        """Test fitting with invalid backend."""
        model = PulsarModel(backend="invalid")
        model.load_mock_data()
        
        with pytest.raises(ValueError, match="Invalid backend"):
            model.fit_model(["F0"], {"fitter": "GLSFitter"})


class TestPulsarModelFittingProperties:
    """Test PulsarModel fitting-related properties."""

    def test_is_fitted_property(self) -> None:
        """Test is_fitted property."""
        model = PulsarModel(backend="mock")
        model.load_mock_data()
        
        # Initially not fitted
        assert not model.is_fitted
        
        # After fitting, should be fitted
        model.fit_model(["F0"], {"fitter": "GLSFitter"})
        assert model.is_fitted
        
        # After revert, should not be fitted
        model.revert_to_prefit()
        assert not model.is_fitted

    def test_prefit_model_property(self) -> None:
        """Test prefit_model property."""
        model = PulsarModel(backend="mock")
        model.load_mock_data()
        
        # Initially no prefit model
        assert model.prefit_model is None
        
        # After fitting, should have prefit model
        model.fit_model(["F0"], {"fitter": "GLSFitter"})
        assert model.prefit_model is not None

    def test_postfit_model_property(self) -> None:
        """Test postfit_model property."""
        model = PulsarModel(backend="mock")
        model.load_mock_data()
        
        # Initially no postfit model
        assert model.postfit_model is None
        
        # After fitting, should have postfit model
        model.fit_model(["F0"], {"fitter": "GLSFitter"})
        assert model.postfit_model is not None

    def test_fit_statistics_property(self) -> None:
        """Test fit_statistics property."""
        model = PulsarModel(backend="mock")
        model.load_mock_data()
        
        # Initially no statistics
        assert model.fit_statistics is None
        
        # After fitting, should have statistics
        model.fit_model(["F0"], {"fitter": "GLSFitter"})
        stats = model.fit_statistics
        assert stats is not None
        assert "chi2" in stats
        assert "rms" in stats
        assert "dof" in stats


class TestPulsarModelFittingIntegration:
    """Test PulsarModel fitting integration with existing functionality."""

    def test_fitting_with_toa_selection(self) -> None:
        """Test fitting with TOA selection."""
        model = PulsarModel(backend="mock")
        model.load_mock_data()
        
        # Select some TOAs
        import numpy as np
        mask = np.ones(len(model.selected_toas), dtype=bool)
        mask[::2] = False  # Select every other TOA
        model.set_selection(mask)
        
        # Fit with selected TOAs
        results = model.fit_model(["F0"], {"fitter": "GLSFitter"})
        
        assert results["success"] is True
        assert model.is_fitted is True

    def test_fitting_with_residual_computation(self) -> None:
        """Test fitting with residual computation."""
        model = PulsarModel(backend="mock")
        model.load_mock_data()
        
        # Get pre-fit residuals
        prefit_residuals = model.compute_prefit_residuals()
        
        # Perform fit
        model.fit_model(["F0"], {"fitter": "GLSFitter"})
        
        # Get post-fit residuals
        postfit_residuals = model.get_postfit_residuals()
        
        # Both should have same structure
        assert "mjd" in prefit_residuals
        assert "mjd" in postfit_residuals
        assert "res" in prefit_residuals
        assert "res" in postfit_residuals
        assert "err" in prefit_residuals
        assert "err" in postfit_residuals
        
        # Units should be preserved
        assert prefit_residuals["mjd"].unit == postfit_residuals["mjd"].unit
        assert prefit_residuals["res"].unit == postfit_residuals["res"].unit
        assert prefit_residuals["err"].unit == postfit_residuals["err"].unit

    def test_fitting_workflow_complete(self) -> None:
        """Test complete fitting workflow."""
        model = PulsarModel(backend="mock")
        model.load_mock_data()
        
        # 1. Get initial state
        initial_params = model.get_parameter_values()
        initial_residuals = model.compute_prefit_residuals()
        
        # 2. Perform fit
        results = model.fit_model(["F0", "F1"], {
            "fitter": "GLSFitter",
            "subtract_mean": True
        })
        
        # 3. Check results
        assert results["success"] is True
        assert model.is_fitted is True
        
        # 4. Get post-fit data
        postfit_params = model.get_parameter_values()
        postfit_residuals = model.get_postfit_residuals()
        
        # 5. Verify units are preserved
        for param_name in ["F0", "F1"]:
            assert hasattr(initial_params[param_name], "unit")
            assert hasattr(postfit_params[param_name], "unit")
            assert initial_params[param_name].unit == postfit_params[param_name].unit
        
        # 6. Revert to pre-fit
        model.revert_to_prefit()
        assert not model.is_fitted
        
        # 7. Reset to original
        model.reset_to_original()
        assert not model.is_fitted
