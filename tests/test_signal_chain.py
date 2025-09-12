"""Test the complete signal chain from core model to GUI."""

import numpy as np
from qtpy.QtTest import QSignalSpy

from pylk.core.models.pulsar import PulsarModel
from pylk.gui.qt.adapters.pulsar_model_adapter import QtPulsarModelAdapter
from pylk.gui.qt.adapters.signal_adapter import QtSignalAdapter
from pylk.gui.qt.widgets.plk_view import PlkView


class TestSignalChain:
    """Test the complete signal chain from core model to GUI."""

    def test_core_model_to_signal_adapter(self, qapp):
        """Test signal emission from core model to signal adapter."""
        # Create signal adapter
        signal_adapter = QtSignalAdapter()

        # Create core model with signal adapter
        model = PulsarModel(signal_adapter)

        # Load mock data for consistent testing
        model.load_mock_data()

        # Set up spy to capture signals
        spy = QSignalSpy(signal_adapter.selectionChanged)

        # Initialize selection mask
        model._selected_mask = np.array([True, False, True, False])

        # Emit signal
        model._signal_handler.emit("selectionChanged", model._selected_mask)

        # Check that signal was emitted
        assert len(spy) == 1
        emitted_data = spy[0][0]
        assert np.array_equal(emitted_data, model._selected_mask)

    def test_signal_adapter_to_qt_adapter(self, qapp):
        """Test signal routing from signal adapter to Qt adapter."""
        # Create signal adapter
        signal_adapter = QtSignalAdapter()

        # Create Qt adapter
        qt_adapter = QtPulsarModelAdapter()

        # Connect signal adapter to Qt adapter
        signal_adapter.connect("selectionChanged", qt_adapter._on_selection_changed_adapter)

        # Set up spy to capture Qt adapter signals
        spy = QSignalSpy(qt_adapter.selectionChanged)

        # Emit signal
        test_mask = np.array([True, False, True])
        signal_adapter.emit("selectionChanged", test_mask)

        # Check that Qt adapter received and re-emitted signal
        assert len(spy) == 1
        emitted_data = spy[0][0]
        assert np.array_equal(emitted_data, test_mask)

    def test_qt_adapter_to_gui(self, qapp):
        """Test signal reception in GUI component."""
        # Create Qt adapter
        qt_adapter = QtPulsarModelAdapter()

        # Create GUI view
        view = PlkView()

        # Connect Qt adapter to GUI
        qt_adapter.selectionChanged.connect(view._on_selection_changed)

        # Set up spy to capture Qt adapter signals
        spy = QSignalSpy(qt_adapter.selectionChanged)

        # Emit signal
        test_mask = np.array([True, False, True])
        qt_adapter.selectionChanged.emit(test_mask)

        # Check that signal was emitted (GUI will receive it)
        assert len(spy) == 1
        emitted_data = spy[0][0]
        assert np.array_equal(emitted_data, test_mask)

    def test_complete_signal_chain(self, qapp):
        """Test the complete signal chain from core model to GUI."""
        # Create complete chain
        signal_adapter = QtSignalAdapter()
        model = PulsarModel(signal_adapter)
        qt_adapter = QtPulsarModelAdapter()
        view = PlkView()

        # Load mock data for consistent testing
        model.load_mock_data()

        # Connect the chain
        signal_adapter.connect("selectionChanged", qt_adapter._on_selection_changed_adapter)
        qt_adapter.selectionChanged.connect(view._on_selection_changed)

        # Set up spy for final signal
        spy = QSignalSpy(qt_adapter.selectionChanged)

        # Initialize and emit
        model._selected_mask = np.array([True, False, True, False])
        model._signal_handler.emit("selectionChanged", model._selected_mask)

        # Check complete chain
        assert len(spy) == 1
        emitted_data = spy[0][0]
        assert np.array_equal(emitted_data, model._selected_mask)

    def test_signal_chain_with_realistic_data(self, qapp):
        """Test signal chain with realistic mock pulsar data."""
        # Create complete chain
        signal_adapter = QtSignalAdapter()
        model = PulsarModel(signal_adapter)
        qt_adapter = QtPulsarModelAdapter()
        view = PlkView()

        # Load mock data for realistic testing
        model.load_mock_data()

        # Connect the chain
        signal_adapter.connect("selectionChanged", qt_adapter._on_selection_changed_adapter)
        qt_adapter.selectionChanged.connect(view._on_selection_changed)

        # Set up spy
        spy = QSignalSpy(qt_adapter.selectionChanged)

        # Test with realistic selection mask (based on mock data size)
        realistic_mask = np.zeros(len(model._toas), dtype=bool)
        realistic_mask[22:29] = True  # Select some TOAs
        realistic_mask[35:37] = True

        # Emit signal
        model._selected_mask = realistic_mask
        model._signal_handler.emit("selectionChanged", model._selected_mask)

        # Check complete chain
        assert len(spy) == 1
        emitted_data = spy[0][0]
        assert np.array_equal(emitted_data, realistic_mask)
        assert np.sum(emitted_data) == 9  # Should have 9 selected TOAs

    def test_signal_chain_with_toggle_operation(self, qapp):
        """Test signal chain with actual toggle operation."""
        # Create complete chain
        signal_adapter = QtSignalAdapter()
        model = PulsarModel(signal_adapter)
        qt_adapter = QtPulsarModelAdapter()
        view = PlkView()

        # Load mock data
        model.load_mock_data()

        # Connect the chain
        signal_adapter.connect("selectionChanged", qt_adapter._on_selection_changed_adapter)
        qt_adapter.selectionChanged.connect(view._on_selection_changed)

        # Set up spy
        spy = QSignalSpy(qt_adapter.selectionChanged)

        # Perform toggle operation (this should emit signal)
        model.toggle_selection(0)

        # Check that signal was emitted
        assert len(spy) == 1
        emitted_data = spy[0][0]
        assert emitted_data[0]  # First TOA should be selected
        assert not np.any(emitted_data[1:])  # Others should be unselected

    def test_signal_chain_with_area_selection(self, qapp):
        """Test signal chain with area selection operation."""
        # Create complete chain
        signal_adapter = QtSignalAdapter()
        model = PulsarModel(signal_adapter)
        qt_adapter = QtPulsarModelAdapter()
        view = PlkView()

        # Load mock data
        model.load_mock_data()

        # Connect the chain
        signal_adapter.connect("selectionChanged", qt_adapter._on_selection_changed_adapter)
        qt_adapter.selectionChanged.connect(view._on_selection_changed)

        # Set up spy
        spy = QSignalSpy(qt_adapter.selectionChanged)

        # Perform area selection (this should emit signal)
        # Use coordinates that should select some TOAs
        mjds = model._toas.get_mjds().value
        residuals = model._residuals.time_resids.to("us").value  # Access residuals correctly
        min_mjd, max_mjd = np.min(mjds), np.max(mjds)
        min_res, max_res = np.min(residuals), np.max(residuals)

        # Use a much larger area to ensure we select some TOAs
        # Parameters: x_min, x_max, y_min, y_max
        model.select_area(min_mjd, max_mjd, min_res, max_res)

        # Check that signal was emitted
        assert len(spy) == 1
        emitted_data = spy[0][0]
        assert np.sum(emitted_data) > 0  # Should have selected some TOAs

    def test_signal_chain_with_clear_selection(self, qapp):
        """Test signal chain with clear selection operation."""
        # Create complete chain
        signal_adapter = QtSignalAdapter()
        model = PulsarModel(signal_adapter)
        qt_adapter = QtPulsarModelAdapter()
        view = PlkView()

        # Load mock data
        model.load_mock_data()

        # Connect the chain
        signal_adapter.connect("selectionChanged", qt_adapter._on_selection_changed_adapter)
        qt_adapter.selectionChanged.connect(view._on_selection_changed)

        # Set up spy
        spy = QSignalSpy(qt_adapter.selectionChanged)

        # First select some TOAs
        model.toggle_selection(0)
        model.toggle_selection(1)

        # Create new spy to reset count
        spy = QSignalSpy(qt_adapter.selectionChanged)

        # Perform clear selection (this should emit signal)
        model.clear_selection()

        # Check that signal was emitted
        assert len(spy) == 1
        emitted_data = spy[0][0]
        assert not np.any(emitted_data)  # No TOAs should be selected

    def test_signal_chain_error_handling(self, qapp):
        """Test signal chain with error conditions."""
        # Create signal adapter
        signal_adapter = QtSignalAdapter()

        # Create Qt adapter
        qt_adapter = QtPulsarModelAdapter()

        # Connect signal adapter to Qt adapter
        signal_adapter.connect("selectionChanged", qt_adapter._on_selection_changed_adapter)

        # Set up spy
        spy = QSignalSpy(qt_adapter.selectionChanged)

        # Test with invalid data (should not crash)
        invalid_data = "not_an_array"
        signal_adapter.emit("selectionChanged", invalid_data)

        # Check that signal was still emitted (adapter should handle gracefully)
        assert len(spy) == 1
        emitted_data = spy[0][0]
        assert emitted_data == invalid_data

    def test_signal_chain_with_empty_selection(self, qapp):
        """Test signal chain with empty selection mask."""
        # Create complete chain
        signal_adapter = QtSignalAdapter()
        model = PulsarModel(signal_adapter)
        qt_adapter = QtPulsarModelAdapter()
        view = PlkView()

        # Load mock data
        model.load_mock_data()

        # Connect the chain
        signal_adapter.connect("selectionChanged", qt_adapter._on_selection_changed_adapter)
        qt_adapter.selectionChanged.connect(view._on_selection_changed)

        # Set up spy
        spy = QSignalSpy(qt_adapter.selectionChanged)

        # Test with empty selection
        empty_mask = np.zeros(len(model._toas), dtype=bool)
        model._selected_mask = empty_mask
        model._signal_handler.emit("selectionChanged", model._selected_mask)

        # Check complete chain
        assert len(spy) == 1
        emitted_data = spy[0][0]
        assert np.array_equal(emitted_data, empty_mask)
        assert np.sum(emitted_data) == 0  # No TOAs selected
