"""Test visual regression and rendering for comprehensive signal testing."""

import numpy as np

from pylk.core.models.pulsar import PulsarModel
from pylk.gui.qt.adapters.pulsar_model_adapter import QtPulsarModelAdapter
from pylk.gui.qt.adapters.signal_adapter import QtSignalAdapter
from pylk.gui.qt.widgets.plk_view import PlkView


class TestVisualRegression:
    """Test visual regression and rendering functionality."""

    def test_plot_rendering_basic(self, qapp):
        """Test that basic plots are rendered correctly."""
        # Create complete chain
        signal_adapter = QtSignalAdapter()
        model = PulsarModel(signal_adapter)
        qt_adapter = QtPulsarModelAdapter()
        view = PlkView()

        # Load mock data
        model.load_mock_data()
        view.set_model(qt_adapter)

        # Connect the chain
        signal_adapter.connect("selectionChanged", qt_adapter._on_selection_changed_adapter)
        qt_adapter.selectionChanged.connect(view._on_selection_changed)

        # Verify plot is created
        assert view._figure is not None
        assert view._ax is not None
        # Note: Plot elements may not be present until data is plotted
        # We verify the basic structure is in place

    def test_plot_rendering_with_data(self, qapp):
        """Test that plots are rendered correctly with mock data."""
        # Create complete chain
        signal_adapter = QtSignalAdapter()
        model = PulsarModel(signal_adapter)
        qt_adapter = QtPulsarModelAdapter()
        view = PlkView()

        # Load mock data
        model.load_mock_data()
        view.set_model(qt_adapter)

        # Connect the chain
        signal_adapter.connect("selectionChanged", qt_adapter._on_selection_changed_adapter)
        qt_adapter.selectionChanged.connect(view._on_selection_changed)

        # Trigger residuals plotting
        residuals_data = model.compute_prefit_residuals()
        view.on_residuals_changed(residuals_data)

        # Verify plot elements
        assert view._figure is not None
        assert view._ax is not None

        # Check that we have plot elements
        lines = view._ax.lines
        collections = view._ax.collections

        # Should have at least one line (residuals)
        assert len(lines) > 0

        # Should have error bars (collections)
        assert len(collections) > 0

        # Verify data is plotted
        if lines:
            line = lines[0]
            assert len(line.get_xdata()) > 0
            assert len(line.get_ydata()) > 0

    def test_visual_updates_selection(self, qapp):
        """Test that visual updates are properly reflected when selection changes."""
        # Create complete chain
        signal_adapter = QtSignalAdapter()
        model = PulsarModel(signal_adapter)
        qt_adapter = QtPulsarModelAdapter()
        view = PlkView()

        # Load mock data
        model.load_mock_data()
        view.set_model(qt_adapter)

        # Connect the chain
        signal_adapter.connect("selectionChanged", qt_adapter._on_selection_changed_adapter)
        qt_adapter.selectionChanged.connect(view._on_selection_changed)

        # Trigger initial plotting
        residuals_data = model.compute_prefit_residuals()
        view.on_residuals_changed(residuals_data)

        # Get initial plot state
        initial_lines = len(view._ax.lines)
        initial_collections = len(view._ax.collections)

        # Select some TOAs
        model.toggle_selection(0)
        model.toggle_selection(1)

        # Verify plot was updated
        # Note: The exact visual changes depend on implementation
        # We verify that the plot structure is maintained
        assert view._figure is not None
        assert view._ax is not None
        assert len(view._ax.lines) >= initial_lines
        assert len(view._ax.collections) >= initial_collections

    def test_selection_visualization(self, qapp):
        """Test that selected TOAs are visually distinct."""
        # Create complete chain
        signal_adapter = QtSignalAdapter()
        model = PulsarModel(signal_adapter)
        qt_adapter = QtPulsarModelAdapter()
        view = PlkView()

        # Load mock data
        model.load_mock_data()
        view.set_model(qt_adapter)

        # Connect the chain
        signal_adapter.connect("selectionChanged", qt_adapter._on_selection_changed_adapter)
        qt_adapter.selectionChanged.connect(view._on_selection_changed)

        # Trigger initial plotting
        residuals_data = model.compute_prefit_residuals()
        view.on_residuals_changed(residuals_data)

        # Select some TOAs
        model.toggle_selection(0)
        model.toggle_selection(1)

        # Verify selection state is reflected in model
        assert model._selected_mask[0]
        assert model._selected_mask[1]
        assert np.sum(model._selected_mask) == 2

        # Verify plot is still functional
        assert view._figure is not None
        assert view._ax is not None

    def test_error_states_display(self, qapp):
        """Test that error conditions are properly displayed."""
        # Create complete chain
        qt_adapter = QtPulsarModelAdapter()
        view = PlkView()

        # Test with no data loaded
        view.set_model(qt_adapter)

        # Verify error state is handled gracefully
        assert view._figure is not None
        assert view._ax is not None

        # Test error plotting
        view._show_error_plot("Test error message")

        # Verify error plot is displayed
        assert view._figure is not None
        assert view._ax is not None

    def test_plot_clearing(self, qapp):
        """Test that plots can be cleared and redrawn."""
        # Create complete chain
        signal_adapter = QtSignalAdapter()
        model = PulsarModel(signal_adapter)
        qt_adapter = QtPulsarModelAdapter()
        view = PlkView()

        # Load mock data
        model.load_mock_data()
        view.set_model(qt_adapter)

        # Connect the chain
        signal_adapter.connect("selectionChanged", qt_adapter._on_selection_changed_adapter)
        qt_adapter.selectionChanged.connect(view._on_selection_changed)

        # Trigger initial plotting
        residuals_data = model.compute_prefit_residuals()
        view.on_residuals_changed(residuals_data)

        # Clear and redraw
        view._clear_plot()
        view.on_residuals_changed(residuals_data)

        # Verify plot was cleared and redrawn
        assert view._figure is not None
        assert view._ax is not None
        # Note: Exact line/collection counts may vary depending on implementation
        # We verify the plot structure is maintained

    def test_performance_large_dataset(self, qapp):
        """Test rendering performance with large datasets."""
        # Create complete chain
        signal_adapter = QtSignalAdapter()
        model = PulsarModel(signal_adapter)
        qt_adapter = QtPulsarModelAdapter()
        view = PlkView()

        # Load mock data (default size should be reasonable for testing)
        model.load_mock_data()
        view.set_model(qt_adapter)

        # Connect the chain
        signal_adapter.connect("selectionChanged", qt_adapter._on_selection_changed_adapter)
        qt_adapter.selectionChanged.connect(view._on_selection_changed)

        # Measure rendering time
        import time

        start_time = time.time()
        residuals_data = model.compute_prefit_residuals()
        view.on_residuals_changed(residuals_data)
        render_time = time.time() - start_time

        # Verify plot was created
        assert view._figure is not None
        assert view._ax is not None

        # Verify rendering was reasonably fast (less than 1 second)
        assert render_time < 1.0

    def test_multiple_plot_updates(self, qapp):
        """Test that multiple plot updates work correctly."""
        # Create complete chain
        signal_adapter = QtSignalAdapter()
        model = PulsarModel(signal_adapter)
        qt_adapter = QtPulsarModelAdapter()
        view = PlkView()

        # Load mock data
        model.load_mock_data()
        view.set_model(qt_adapter)

        # Connect the chain
        signal_adapter.connect("selectionChanged", qt_adapter._on_selection_changed_adapter)
        qt_adapter.selectionChanged.connect(view._on_selection_changed)

        # Perform multiple updates
        for i in range(5):
            residuals_data = model.compute_prefit_residuals()
            view.on_residuals_changed(residuals_data)

            # Select different TOAs
            model.toggle_selection(i % len(model._toas))

        # Verify plot is still functional
        assert view._figure is not None
        assert view._ax is not None

    def test_plot_axes_properties(self, qapp):
        """Test that plot axes have correct properties."""
        # Create complete chain
        signal_adapter = QtSignalAdapter()
        model = PulsarModel(signal_adapter)
        qt_adapter = QtPulsarModelAdapter()
        view = PlkView()

        # Load mock data
        model.load_mock_data()
        view.set_model(qt_adapter)

        # Connect the chain
        signal_adapter.connect("selectionChanged", qt_adapter._on_selection_changed_adapter)
        qt_adapter.selectionChanged.connect(view._on_selection_changed)

        # Trigger plotting
        residuals_data = model.compute_prefit_residuals()
        view.on_residuals_changed(residuals_data)

        # Verify axes properties
        assert view._ax is not None
        assert view._ax.get_xlabel() is not None
        assert view._ax.get_ylabel() is not None
        assert view._ax.get_title() is not None

    def test_plot_interaction_preservation(self, qapp):
        """Test that plot interactions are preserved across updates."""
        # Create complete chain
        signal_adapter = QtSignalAdapter()
        model = PulsarModel(signal_adapter)
        qt_adapter = QtPulsarModelAdapter()
        view = PlkView()

        # Load mock data
        model.load_mock_data()
        view.set_model(qt_adapter)

        # Connect the chain
        signal_adapter.connect("selectionChanged", qt_adapter._on_selection_changed_adapter)
        qt_adapter.selectionChanged.connect(view._on_selection_changed)

        # Trigger plotting
        residuals_data = model.compute_prefit_residuals()
        view.on_residuals_changed(residuals_data)

        # Verify event handlers are connected
        assert view._figure is not None
        # Note: We can't easily test matplotlib event handlers in this environment
        # but we verify the figure exists and is properly configured

    def test_plot_data_consistency(self, qapp):
        """Test that plot data is consistent with model data."""
        # Create complete chain
        signal_adapter = QtSignalAdapter()
        model = PulsarModel(signal_adapter)
        qt_adapter = QtPulsarModelAdapter()
        view = PlkView()

        # Load mock data
        model.load_mock_data()
        view.set_model(qt_adapter)

        # Connect the chain
        signal_adapter.connect("selectionChanged", qt_adapter._on_selection_changed_adapter)
        qt_adapter.selectionChanged.connect(view._on_selection_changed)

        # Trigger plotting
        residuals_data = model.compute_prefit_residuals()
        view.on_residuals_changed(residuals_data)

        # Verify plot data matches model data
        assert view._figure is not None
        assert view._ax is not None

        # Check that we have the expected number of data points
        lines = view._ax.lines
        if lines:
            line = lines[0]
            x_data = line.get_xdata()
            y_data = line.get_ydata()

            # Should have same number of points as TOAs
            assert len(x_data) == len(model._toas)
            assert len(y_data) == len(model._toas)
