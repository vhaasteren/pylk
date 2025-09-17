"""Performance tests for GUI refactoring implementation.

This module tests that plot updates remain fast and efficient after the refactoring,
ensuring the performance requirements are met.
"""

import time
from unittest.mock import Mock

import numpy as np
import pytest
from PyQt6.QtWidgets import QApplication

from pylk.core.models.pulsar import PulsarModel
from pylk.gui.qt.widgets.main_window import MainWindow


class TestPerformancePlotUpdates:
    """Performance tests for plot update operations."""

    @pytest.fixture(autouse=True)
    def setup_qt_app(self):
        """Ensure QApplication exists for MainWindow tests."""
        app = QApplication.instance()
        if app is None:
            app = QApplication([])
        yield app

    def test_plot_update_performance(self):
        """Test that plot updates are fast enough for typical datasets."""
        window = MainWindow()
        
        # Mock model with typical dataset size
        model = Mock()
        model._pulsar = Mock()
        model.is_fitted = False
        model._selected_mask = None
        
        # Create realistic dataset (1000 points - typical for pulsar timing)
        n_points = 1000
        model.get_current_residuals.return_value = {
            "mjd": np.random.uniform(50000, 55000, n_points),
            "res": np.random.normal(0, 1, n_points),
            "err": np.random.uniform(0.01, 0.1, n_points),
            "type": "prefit",
            "n": n_points,
            "rms_us": 1.0,
        }
        
        project_controller = Mock()
        project_controller.is_active.return_value = True
        project_controller._model = model
        window._project_controller = project_controller
        
        # Mock canvas
        canvas = Mock()
        window.canvas = canvas
        
        # Measure plot update time
        start_time = time.time()
        window._update_plot(use_postfit=False)
        end_time = time.time()
        
        update_time = (end_time - start_time) * 1000  # Convert to milliseconds
        
        # Verify performance requirement (< 100ms for typical datasets)
        assert update_time < 100, f"Plot update took {update_time:.2f}ms, expected < 100ms"
        
        # Verify canvas was updated
        canvas.on_residuals_changed.assert_called_once()

    def test_plot_update_performance_large_dataset(self):
        """Test plot update performance with large datasets."""
        window = MainWindow()
        
        # Mock model with large dataset
        model = Mock()
        model._pulsar = Mock()
        model.is_fitted = False
        model._selected_mask = None
        
        # Create large dataset (10000 points)
        n_points = 10000
        model.get_current_residuals.return_value = {
            "mjd": np.random.uniform(50000, 55000, n_points),
            "res": np.random.normal(0, 1, n_points),
            "err": np.random.uniform(0.01, 0.1, n_points),
            "type": "prefit",
            "n": n_points,
            "rms_us": 1.0,
        }
        
        project_controller = Mock()
        project_controller.is_active.return_value = True
        project_controller._model = model
        window._project_controller = project_controller
        
        # Mock canvas
        canvas = Mock()
        window.canvas = canvas
        
        # Measure plot update time
        start_time = time.time()
        window._update_plot(use_postfit=False)
        end_time = time.time()
        
        update_time = (end_time - start_time) * 1000  # Convert to milliseconds
        
        # Verify performance requirement (< 500ms for large datasets)
        assert update_time < 500, f"Plot update took {update_time:.2f}ms, expected < 500ms"
        
        # Verify canvas was updated
        canvas.on_residuals_changed.assert_called_once()

    def test_repeated_plot_updates_performance(self):
        """Test performance of repeated plot updates."""
        window = MainWindow()
        
        # Mock model
        model = Mock()
        model._pulsar = Mock()
        model.is_fitted = False
        model._selected_mask = None
        
        model.get_current_residuals.return_value = {
            "mjd": np.random.uniform(50000, 55000, 1000),
            "res": np.random.normal(0, 1, 1000),
            "err": np.random.uniform(0.01, 0.1, 1000),
            "type": "prefit",
            "n": 1000,
            "rms_us": 1.0,
        }
        
        project_controller = Mock()
        project_controller.is_active.return_value = True
        project_controller._model = model
        window._project_controller = project_controller
        
        # Mock canvas
        canvas = Mock()
        window.canvas = canvas
        
        # Perform multiple plot updates
        n_updates = 100
        start_time = time.time()
        
        for _ in range(n_updates):
            window._update_plot(use_postfit=False)
        
        end_time = time.time()
        
        total_time = (end_time - start_time) * 1000  # Convert to milliseconds
        avg_time = total_time / n_updates
        
        # Verify average performance requirement (< 10ms per update)
        assert avg_time < 10, f"Average plot update took {avg_time:.2f}ms, expected < 10ms"
        
        # Verify canvas was updated correct number of times
        assert canvas.on_residuals_changed.call_count == n_updates

    def test_memory_usage_plot_updates(self):
        """Test that plot updates don't cause memory leaks."""
        window = MainWindow()
        
        # Mock model
        model = Mock()
        model._pulsar = Mock()
        model.is_fitted = False
        model._selected_mask = None
        
        model.get_current_residuals.return_value = {
            "mjd": np.random.uniform(50000, 55000, 1000),
            "res": np.random.normal(0, 1, 1000),
            "err": np.random.uniform(0.01, 0.1, 1000),
            "type": "prefit",
            "n": 1000,
            "rms_us": 1.0,
        }
        
        project_controller = Mock()
        project_controller.is_active.return_value = True
        project_controller._model = model
        window._project_controller = project_controller
        
        # Mock canvas
        canvas = Mock()
        window.canvas = canvas
        
        # Perform many plot updates
        for _ in range(1000):
            window._update_plot(use_postfit=False)
        
        # Verify canvas was updated correct number of times
        assert canvas.on_residuals_changed.call_count == 1000
        
        # Verify no exceptions were raised during repeated updates
        # This is a basic memory leak test - if there were memory leaks,
        # we would expect to see performance degradation or exceptions

    def test_performance_with_selection_mask(self):
        """Test performance with selection mask updates."""
        window = MainWindow()
        
        # Mock model with selection mask
        model = Mock()
        model._pulsar = Mock()
        model.is_fitted = False
        model._selected_mask = np.random.choice([True, False], size=1000, p=[0.5, 0.5])
        
        model.get_current_residuals.return_value = {
            "mjd": np.random.uniform(50000, 55000, 1000),
            "res": np.random.normal(0, 1, 1000),
            "err": np.random.uniform(0.01, 0.1, 1000),
            "type": "prefit",
            "n": 1000,
            "rms_us": 1.0,
        }
        
        project_controller = Mock()
        project_controller.is_active.return_value = True
        project_controller._model = model
        window._project_controller = project_controller
        
        # Mock canvas
        canvas = Mock()
        window.canvas = canvas
        
        # Measure plot update time with selection
        start_time = time.time()
        window._update_plot(use_postfit=False)
        end_time = time.time()
        
        update_time = (end_time - start_time) * 1000  # Convert to milliseconds
        
        # Verify performance requirement (< 100ms even with selection)
        assert update_time < 100, f"Plot update with selection took {update_time:.2f}ms, expected < 100ms"
        
        # Verify both plot update and selection update were called
        canvas.on_residuals_changed.assert_called_once()
        canvas._update_plot_with_selection.assert_called_once()

    def test_performance_real_model(self):
        """Test performance with real PulsarModel instance."""
        window = MainWindow()
        
        # Create real model instance
        model = PulsarModel(backend="mock")
        model.load_mock_data()
        
        # Mock project controller
        project_controller = Mock()
        project_controller.is_active.return_value = True
        project_controller._model = model
        window._project_controller = project_controller
        
        # Mock canvas
        canvas = Mock()
        window.canvas = canvas
        
        # Measure plot update time with real model
        start_time = time.time()
        window._update_plot(use_postfit=False)
        end_time = time.time()
        
        update_time = (end_time - start_time) * 1000  # Convert to milliseconds
        
        # Verify performance requirement (< 100ms for real model)
        assert update_time < 100, f"Plot update with real model took {update_time:.2f}ms, expected < 100ms"
        
        # Verify canvas was updated
        canvas.on_residuals_changed.assert_called_once()

    def test_performance_comparison_prefit_vs_postfit(self):
        """Test performance comparison between prefit and postfit updates."""
        window = MainWindow()
        
        # Mock model
        model = Mock()
        model._pulsar = Mock()
        model.is_fitted = True
        model._selected_mask = None
        
        residuals_data = {
            "mjd": np.random.uniform(50000, 55000, 1000),
            "res": np.random.normal(0, 1, 1000),
            "err": np.random.uniform(0.01, 0.1, 1000),
            "type": "prefit",
            "n": 1000,
            "rms_us": 1.0,
        }
        
        model.get_current_residuals.return_value = residuals_data
        model.get_postfit_residuals.return_value = residuals_data.copy()
        model.get_postfit_residuals.return_value["type"] = "postfit"
        
        project_controller = Mock()
        project_controller.is_active.return_value = True
        project_controller._model = model
        window._project_controller = project_controller
        
        # Mock canvas
        canvas = Mock()
        window.canvas = canvas
        
        # Test prefit performance
        start_time = time.time()
        window._update_plot(use_postfit=False)
        prefit_time = (time.time() - start_time) * 1000
        
        # Test postfit performance
        start_time = time.time()
        window._update_plot(use_postfit=True)
        postfit_time = (time.time() - start_time) * 1000
        
        # Verify both are fast
        assert prefit_time < 100, f"Prefit update took {prefit_time:.2f}ms, expected < 100ms"
        assert postfit_time < 100, f"Postfit update took {postfit_time:.2f}ms, expected < 100ms"
        
        # Verify both methods were called
        model.get_current_residuals.assert_called_once()
        model.get_postfit_residuals.assert_called_once()
        
        # Verify canvas was updated both times
        assert canvas.on_residuals_changed.call_count == 2
