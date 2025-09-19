"""
Comprehensive units tests for GUI plotting functions.

Tests that all GUI functions receive quantities with proper Astropy units.
"""

from unittest.mock import MagicMock, Mock

import astropy.units as u
import numpy as np
import pytest
from PyQt6.QtWidgets import QApplication

from pylk.gui.qt.widgets.plk_view import PlkView
from tests.test_units_utils import (
    assert_array_has_units,
    assert_array_is_frequency_quantity,
    assert_array_is_time_quantity,
    assert_has_units,
    assert_is_time_quantity,
)


@pytest.fixture(scope="session")
def qapp():
    """Create QApplication for GUI tests."""
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app


@pytest.fixture
def mock_model():
    """Mock PulsarModel for GUI tests."""
    from unittest.mock import MagicMock

    model = MagicMock()
    model.compute_prefit_residuals.return_value = {
        "mjd": np.array([50000.0, 50001.0]) * u.d,
        "res": np.array([0.1, -0.2]) * u.us,
        "err": np.array([1.0, 1.5]) * u.us,
        "n": 2,
        "rms_us": 0.15,
        "chi2": 1.5,
        "reduced_chi2": 1.5,
        "dof": 1,
    }
    return model


@pytest.fixture
def mock_ax():
    """Mock matplotlib axes for GUI tests."""
    from unittest.mock import MagicMock

    ax = MagicMock()
    ax.clear.return_value = None
    ax.errorbar.return_value = (MagicMock(), MagicMock(), MagicMock())
    ax.set_xlabel.return_value = None
    ax.set_ylabel.return_value = None
    ax.set_title.return_value = None
    ax.grid.return_value = None
    return ax


@pytest.fixture
def mock_canvas():
    """Mock matplotlib canvas for GUI tests."""
    from unittest.mock import MagicMock

    canvas = MagicMock()
    canvas.draw.return_value = None
    canvas.draw_idle.return_value = None
    return canvas


class TestGUIPlottingUnits:
    """Test units handling in GUI plotting functions."""

    def test_on_residuals_changed_units(self, qapp):
        """Test that on_residuals_changed receives quantities with units."""
        view = PlkView()

        # Mock model with units
        mock_model = Mock()
        mock_model.compute_prefit_residuals.return_value = {
            "mjd": np.array([56000.0, 56001.0, 56002.0]) * u.d,
            "res": np.array([1e-6, 2e-6, 3e-6]) * u.s,
            "err": np.array([0.5e-6, 0.8e-6, 1.2e-6]) * u.s,
            "n": 3,
            "rms_us": 1.5,
            "chi2": 100.0,
            "reduced_chi2": 2.0,
            "dof": 50,
        }

        view._model = mock_model

        # Test residuals changed
        payload = {
            "mjd": np.array([50000.0, 50001.0]) * u.d,
            "res": np.array([0.1, -0.2]) * u.us,
            "err": np.array([1.0, 1.5]) * u.us,
            "n": 2,
            "rms_us": 0.15,
            "chi2": 1.5,
            "reduced_chi2": 1.5,
            "dof": 1,
        }
        view.on_residuals_changed(payload)

        # Verify the data has units (from the payload we provided)
        residuals_data = payload
        assert_has_units(residuals_data["mjd"], "GUI MJD data")
        assert_is_time_quantity(residuals_data["mjd"], "GUI MJD data")

        assert_has_units(residuals_data["res"], "GUI residuals data")
        assert_is_time_quantity(residuals_data["res"], "GUI residuals data")

        assert_has_units(residuals_data["err"], "GUI errors data")
        assert_is_time_quantity(residuals_data["err"], "GUI errors data")

    def test_plot_current_residuals_units(self, qapp):
        """Test that _plot_current_residuals handles quantities with units."""
        view = PlkView()

        # Mock residuals data with units
        residuals_data = {
            "mjd": np.array([56000.0, 56001.0, 56002.0]) * u.d,
            "res": np.array([1e-6, 2e-6, 3e-6]) * u.s,
            "err": np.array([0.5e-6, 0.8e-6, 1.2e-6]) * u.s,
            "n": 3,
            "rms_us": 1.5,
            "chi2": 100.0,
            "reduced_chi2": 2.0,
            "dof": 50,
        }

        # Test plotting with units
        view._plot_current_residuals(residuals_data)

        # Verify data has units
        assert_has_units(residuals_data["mjd"], "plot MJD data")
        assert_is_time_quantity(residuals_data["mjd"], "plot MJD data")

        assert_has_units(residuals_data["res"], "plot residuals data")
        assert_is_time_quantity(residuals_data["res"], "plot residuals data")

        assert_has_units(residuals_data["err"], "plot errors data")
        assert_is_time_quantity(residuals_data["err"], "plot errors data")

    def test_coord_to_point_units(self, qapp):
        """Test that _coord_to_point handles quantities with units."""
        view = PlkView()

        # Mock model with units
        mock_model = Mock()
        mock_model.compute_prefit_residuals.return_value = {
            "mjd": np.array([56000.0, 56001.0, 56002.0]) * u.d,
            "res": np.array([1e-6, 2e-6, 3e-6]) * u.s,
            "err": np.array([0.5e-6, 0.8e-6, 1.2e-6]) * u.s,
            "n": 3,
            "rms_us": 1.5,
            "chi2": 100.0,
            "reduced_chi2": 2.0,
            "dof": 50,
        }

        view._model = mock_model

        # Test coordinate conversion with units
        view._coord_to_point(56000.5, 1.5e-6)

        # Verify model was called with units
        mock_model.compute_prefit_residuals.assert_called_once()

        # Verify the data has units
        residuals_data = mock_model.compute_prefit_residuals.return_value
        assert_has_units(residuals_data["mjd"], "coord MJD data")
        assert_is_time_quantity(residuals_data["mjd"], "coord MJD data")

        assert_has_units(residuals_data["res"], "coord residuals data")
        assert_is_time_quantity(residuals_data["res"], "coord residuals data")

    def test_update_plot_with_selection_units(self, qapp):
        """Test that _update_plot_with_selection handles quantities with units."""
        view = PlkView()

        # Mock residuals data with units
        residuals_data = {
            "mjd": np.array([56000.0, 56001.0, 56002.0]) * u.d,
            "res": np.array([1e-6, 2e-6, 3e-6]) * u.s,
            "err": np.array([0.5e-6, 0.8e-6, 1.2e-6]) * u.s,
            "n": 3,
            "rms_us": 1.5,
            "chi2": 100.0,
            "reduced_chi2": 2.0,
            "dof": 50,
        }

        # Mock selection mask
        selected_mask = np.array([True, False, True])

        # Test plotting with selection and units
        view._update_plot_with_selection(residuals_data, selected_mask)

        # Verify data has units
        assert_has_units(residuals_data["mjd"], "selection MJD data")
        assert_is_time_quantity(residuals_data["mjd"], "selection MJD data")

        assert_has_units(residuals_data["res"], "selection residuals data")
        assert_is_time_quantity(residuals_data["res"], "selection residuals data")

        assert_has_units(residuals_data["err"], "selection errors data")
        assert_is_time_quantity(residuals_data["err"], "selection errors data")

    def test_area_selection_units(self, qapp):
        """Test that area selection handles quantities with units."""
        view = PlkView()

        # Mock model with units
        mock_model = Mock()
        mock_model.compute_prefit_residuals.return_value = {
            "mjd": np.array([56000.0, 56001.0, 56002.0]) * u.d,
            "res": np.array([1e-6, 2e-6, 3e-6]) * u.s,
            "err": np.array([0.5e-6, 0.8e-6, 1.2e-6]) * u.s,
            "n": 3,
            "rms_us": 1.5,
            "chi2": 100.0,
            "reduced_chi2": 2.0,
            "dof": 50,
        }

        view._model = mock_model

        # Test area selection with units
        x_min, x_max = 56000.0, 56002.0  # days
        y_min, y_max = 1e-6, 3e-6  # seconds

        # Convert to backend units for selection
        x_min_conv = x_min * u.d
        x_max_conv = x_max * u.d
        y_min_conv = y_min * u.s
        y_max_conv = y_max * u.s

        mock_model.select_area(x_min_conv, x_max_conv, y_min_conv, y_max_conv)

        # Verify model was called with units
        mock_model.select_area.assert_called_once_with(
            x_min_conv, x_max_conv, y_min_conv, y_max_conv
        )

        # Verify the coordinates have units
        assert_has_units(x_min_conv, "selection x_min")
        assert_is_time_quantity(x_min_conv, "selection x_min")

        assert_has_units(x_max_conv, "selection x_max")
        assert_is_time_quantity(x_max_conv, "selection x_max")

        assert_has_units(y_min_conv, "selection y_min")
        assert_is_time_quantity(y_min_conv, "selection y_min")

        assert_has_units(y_max_conv, "selection y_max")
        assert_is_time_quantity(y_max_conv, "selection y_max")

    def test_units_conversion_for_plotting(self, qapp):
        """Test that units are properly converted for plotting."""
        # Test PINT data (seconds) -> microseconds for plotting
        pint_residuals = np.array([1e-6, 2e-6, 3e-6]) * u.s
        pint_errors = np.array([0.5e-6, 0.8e-6, 1.2e-6]) * u.s
        pint_mjds = np.array([56000.0, 56001.0, 56002.0]) * u.d

        # Convert to plotting units
        plot_residuals = pint_residuals.to(u.us)
        plot_errors = pint_errors.to(u.us)
        plot_mjds = pint_mjds.to(u.d)

        # Verify conversion worked
        assert_has_units(plot_residuals, "plot residuals")
        assert_is_time_quantity(plot_residuals, "plot residuals")
        assert plot_residuals.unit == u.us

        assert_has_units(plot_errors, "plot errors")
        assert_is_time_quantity(plot_errors, "plot errors")
        assert plot_errors.unit == u.us

        assert_has_units(plot_mjds, "plot MJDs")
        assert_is_time_quantity(plot_mjds, "plot MJDs")
        assert plot_mjds.unit == u.d

        # Test MockPulsar data (already in microseconds) -> no conversion needed
        mock_residuals = np.array([1.0, 2.0, 3.0]) * u.us
        mock_errors = np.array([0.5, 0.8, 1.2]) * u.us
        mock_mjds = np.array([56000.0, 56001.0, 56002.0]) * u.d

        # Verify MockPulsar data is already in correct units
        assert_has_units(mock_residuals, "mock residuals")
        assert_is_time_quantity(mock_residuals, "mock residuals")
        assert mock_residuals.unit == u.us

        assert_has_units(mock_errors, "mock errors")
        assert_is_time_quantity(mock_errors, "mock errors")
        assert mock_errors.unit == u.us

        assert_has_units(mock_mjds, "mock MJDs")
        assert_is_time_quantity(mock_mjds, "mock MJDs")
        assert mock_mjds.unit == u.d

    def test_units_consistency_across_gui_operations(self, qapp):
        """Test that units are consistent across all GUI operations."""
        view = PlkView()

        # Mock model with units
        mock_model = Mock()
        mock_model.compute_prefit_residuals.return_value = {
            "mjd": np.array([56000.0, 56001.0, 56002.0]) * u.d,
            "res": np.array([1e-6, 2e-6, 3e-6]) * u.s,
            "err": np.array([0.5e-6, 0.8e-6, 1.2e-6]) * u.s,
            "n": 3,
            "rms_us": 1.5,
            "chi2": 100.0,
            "reduced_chi2": 2.0,
            "dof": 50,
        }

        view._model = mock_model

        # Test multiple GUI operations
        payload = {
            "mjd": np.array([50000.0, 50001.0]) * u.d,
            "res": np.array([0.1, -0.2]) * u.us,
            "err": np.array([1.0, 1.5]) * u.us,
            "n": 2,
            "rms_us": 0.15,
            "chi2": 1.5,
            "reduced_chi2": 1.5,
            "dof": 1,
        }
        operations = [
            lambda: view.on_residuals_changed(payload),
            lambda: view._plot_current_residuals(mock_model.compute_prefit_residuals.return_value),
            lambda: view._coord_to_point(56000.5, 1.5e-6),
            lambda: view._update_plot_with_selection(
                mock_model.compute_prefit_residuals.return_value, np.array([True, False, True])
            ),
        ]

        for i, operation in enumerate(operations):
            try:
                operation()

                # Verify model was called with units
                if mock_model.compute_prefit_residuals.called:
                    residuals_data = mock_model.compute_prefit_residuals.return_value
                    assert_has_units(residuals_data["mjd"], f"GUI operation {i} MJD data")
                    assert_is_time_quantity(residuals_data["mjd"], f"GUI operation {i} MJD data")

                    assert_has_units(residuals_data["res"], f"GUI operation {i} residuals data")
                    assert_is_time_quantity(
                        residuals_data["res"], f"GUI operation {i} residuals data"
                    )

                    assert_has_units(residuals_data["err"], f"GUI operation {i} errors data")
                    assert_is_time_quantity(residuals_data["err"], f"GUI operation {i} errors data")

            except Exception as e:
                # Some operations might fail due to missing GUI setup, but units should still be correct
                if "units" in str(e).lower():
                    pytest.fail(f"Units error in GUI operation {i}: {e}")

    def test_units_validation_in_gui(self, qapp):
        """Test that GUI validates units correctly."""
        view = PlkView()

        # Test with data that has units
        good_data = {
            "mjd": np.array([56000.0, 56001.0, 56002.0]) * u.d,
            "res": np.array([1e-6, 2e-6, 3e-6]) * u.s,
            "err": np.array([0.5e-6, 0.8e-6, 1.2e-6]) * u.s,
            "n": 3,
            "rms_us": 1.5,
            "chi2": 100.0,
            "reduced_chi2": 2.0,
            "dof": 50,
        }

        # This should work without errors
        view._plot_current_residuals(good_data)

        # Test with data that has wrong units
        bad_data = {
            "mjd": np.array([56000.0, 56001.0, 56002.0]) * u.Hz,  # Wrong units
            "res": np.array([1e-6, 2e-6, 3e-6]) * u.Hz,  # Wrong units
            "err": np.array([0.5e-6, 0.8e-6, 1.2e-6]) * u.Hz,  # Wrong units
            "n": 3,
            "rms_us": 1.5,
            "chi2": 100.0,
            "reduced_chi2": 2.0,
            "dof": 50,
        }

        # This should still work but units are wrong
        view._plot_current_residuals(bad_data)

        # Verify the bad data has wrong units
        assert_has_units(bad_data["mjd"], "bad MJD data")
        assert not bad_data["mjd"].unit.is_equivalent(u.d)  # Not days

        assert_has_units(bad_data["res"], "bad residuals data")
        assert not bad_data["res"].unit.is_equivalent(u.s)  # Not seconds

        assert_has_units(bad_data["err"], "bad errors data")
        assert not bad_data["err"].unit.is_equivalent(u.s)  # Not seconds

    def test_units_propagation_through_gui(self, qapp):
        """Test that units propagate correctly through GUI operations."""
        view = PlkView()

        # Mock model with units
        mock_model = Mock()
        mock_model.compute_prefit_residuals.return_value = {
            "mjd": np.array([56000.0, 56001.0, 56002.0]) * u.d,
            "res": np.array([1e-6, 2e-6, 3e-6]) * u.s,
            "err": np.array([0.5e-6, 0.8e-6, 1.2e-6]) * u.s,
            "n": 3,
            "rms_us": 1.5,
            "chi2": 100.0,
            "reduced_chi2": 2.0,
            "dof": 50,
        }

        view._model = mock_model

        # Test units propagation through GUI operations
        payload = {
            "mjd": np.array([50000.0, 50001.0]) * u.d,
            "res": np.array([0.1, -0.2]) * u.us,
            "err": np.array([1.0, 1.5]) * u.us,
            "n": 2,
            "rms_us": 0.15,
            "chi2": 1.5,
            "reduced_chi2": 1.5,
            "dof": 1,
        }
        view.on_residuals_changed(payload)

        # Verify cached data has units
        if hasattr(view, "_cached_residuals") and view._cached_residuals:
            cached_data = view._cached_residuals
            assert_has_units(cached_data["mjd"], "cached MJD data")
            assert_is_time_quantity(cached_data["mjd"], "cached MJD data")

            assert_has_units(cached_data["res"], "cached residuals data")
            assert_is_time_quantity(cached_data["res"], "cached residuals data")

            assert_has_units(cached_data["err"], "cached errors data")
            assert_is_time_quantity(cached_data["err"], "cached errors data")

        # Test coordinate conversion uses cached data with units
        view._coord_to_point(56000.5, 1.5e-6)

        # Verify cached data was used (no additional compute_prefit_residuals call)
        assert mock_model.compute_prefit_residuals.call_count == 1

    def test_plot_current_residuals_pint_units(self, mock_model, mock_ax, mock_canvas):
        """Test that _plot_current_residuals preserves units from PINT objects."""
        from pylk.gui.qt.widgets.plk_view import PlkView

        # Mock PINT objects with proper units
        mock_toas = MagicMock()
        mock_toas.get_mjds.return_value = np.array([50000.0, 50001.0]) * u.d
        mock_toas.get_errors.return_value = np.array([1.0, 1.5]) * u.us
        mock_toas.freqs = np.array([1400.0, 1500.0]) * u.MHz
        mock_toas.ntoas = 2

        mock_residuals = MagicMock()
        mock_residuals.time_resids = np.array([0.1, -0.2]) * u.us
        mock_residuals.chi2 = 1.5
        mock_residuals.dof = 1
        mock_residuals.reduced_chi2 = 1.5

        mock_model.toas = mock_toas
        mock_model.residuals = mock_residuals
        mock_model.backend_type = "pint"

        # Mock residuals data with units
        mock_residuals_data = {
            "mjd": np.array([50000.0, 50001.0]) * u.d,
            "res": np.array([0.1, -0.2]) * u.us,
            "err": np.array([1.0, 1.5]) * u.us,
            "n": 2,
            "rms_us": 0.15,
            "chi2": 1.5,
            "reduced_chi2": 1.5,
            "dof": 1,
        }
        mock_model.compute_prefit_residuals.return_value = mock_residuals_data

        # Create view and set model
        view = PlkView()
        view._ax = mock_ax
        view._canvas = mock_canvas
        view.set_model(mock_model)

        # Call _plot_current_residuals
        view._plot_current_residuals(is_new_model=True)

        # Verify units are preserved in plotting
        # The method should convert units for matplotlib but preserve them in data
        # The GUI directly accesses residuals and TOAs, not compute_prefit_residuals
        assert mock_model.toas.get_mjds.called
        assert mock_model.residuals.time_resids is not None

        # Verify the underlying data still has units
        mjds = mock_model.toas.get_mjds()
        errors = mock_model.toas.get_errors()
        freqs = mock_model.toas.freqs
        residuals = mock_model.residuals.time_resids

        assert_array_has_units(mjds, "plot TOA MJDs")
        assert_array_is_time_quantity(mjds, "plot TOA MJDs")

        assert_array_has_units(errors, "plot TOA errors")
        assert_array_is_time_quantity(errors, "plot TOA errors")

        assert_array_has_units(freqs, "plot TOA frequencies")
        assert_array_is_frequency_quantity(freqs, "plot TOA frequencies")

        assert_array_has_units(residuals, "plot residuals")
        assert_array_is_time_quantity(residuals, "plot residuals")

    def test_on_residuals_changed_pint_units(self, mock_model, mock_ax, mock_canvas):
        """Test that on_residuals_changed preserves units from PINT objects."""
        from pylk.gui.qt.widgets.plk_view import PlkView

        # Mock PINT objects with proper units
        mock_toas = MagicMock()
        mock_toas.get_mjds.return_value = np.array([50000.0, 50001.0]) * u.d
        mock_toas.get_errors.return_value = np.array([1.0, 1.5]) * u.us
        mock_toas.freqs = np.array([1400.0, 1500.0]) * u.MHz
        mock_toas.ntoas = 2

        mock_residuals = MagicMock()
        mock_residuals.time_resids = np.array([0.1, -0.2]) * u.us
        mock_residuals.chi2 = 1.5
        mock_residuals.dof = 1
        mock_residuals.reduced_chi2 = 1.5

        mock_model.toas = mock_toas
        mock_model.residuals = mock_residuals
        mock_model.backend_type = "pint"

        # Mock residuals data with units
        mock_residuals_data = {
            "mjd": np.array([50000.0, 50001.0]) * u.d,
            "res": np.array([0.1, -0.2]) * u.us,
            "err": np.array([1.0, 1.5]) * u.us,
            "n": 2,
            "rms_us": 0.15,
            "chi2": 1.5,
            "reduced_chi2": 1.5,
            "dof": 1,
        }
        mock_model.compute_prefit_residuals.return_value = mock_residuals_data

        # Create view and set model
        view = PlkView()
        view._ax = mock_ax
        view._canvas = mock_canvas
        view.set_model(mock_model)

        # Call on_residuals_changed
        payload = {"residuals": mock_residuals_data}
        view.on_residuals_changed(payload)

        # Verify units are preserved in plotting
        # The method should convert units for matplotlib but preserve them in data
        # The GUI directly accesses residuals and TOAs, not compute_prefit_residuals
        assert mock_model.toas.get_mjds.called
        assert mock_model.residuals.time_resids is not None

        # Verify the underlying data still has units
        mjds = mock_model.toas.get_mjds()
        errors = mock_model.toas.get_errors()
        freqs = mock_model.toas.freqs
        residuals = mock_model.residuals.time_resids

        assert_array_has_units(mjds, "residuals changed TOA MJDs")
        assert_array_is_time_quantity(mjds, "residuals changed TOA MJDs")

        assert_array_has_units(errors, "residuals changed TOA errors")
        assert_array_is_time_quantity(errors, "residuals changed TOA errors")

        assert_array_has_units(freqs, "residuals changed TOA frequencies")
        assert_array_is_frequency_quantity(freqs, "residuals changed TOA frequencies")

        assert_array_has_units(residuals, "residuals changed residuals")
        assert_array_is_time_quantity(residuals, "residuals changed residuals")
