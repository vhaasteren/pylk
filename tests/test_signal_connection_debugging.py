"""Test signal connection debugging.

This test focuses on debugging the signal connection between QtPulsarModelAdapter
and PlkView to identify why _on_selection_changed is not being called.
"""


import numpy as np
import pytest
from qtpy.QtCore import QObject, Signal
from qtpy.QtWidgets import QApplication

from pylk.gui.qt.adapters.pulsar_model_adapter import QtPulsarModelAdapter
from pylk.gui.qt.widgets.plk_view import PlkView


class TestSignalConnectionDebugging:
    """Test signal connection debugging."""

    @pytest.fixture
    def qapp(self):
        """Create QApplication for testing."""
        app = QApplication.instance()
        if app is None:
            app = QApplication([])
        return app

    @pytest.fixture
    def qt_adapter(self):
        """Create QtPulsarModelAdapter for testing."""
        return QtPulsarModelAdapter()

    @pytest.fixture
    def view(self, qapp, qt_adapter):
        """Create PlkView for testing."""
        view = PlkView()
        view.set_model(qt_adapter)
        return view

    def test_signal_connection_verification(self, view, qt_adapter):
        """Test that signals are properly connected between adapter and view."""
        print("\n=== TESTING SIGNAL CONNECTION VERIFICATION ===")

        # Check if the view has the signal connection method
        assert hasattr(view, "_on_selection_changed"), "View missing _on_selection_changed method"
        print("✅ View has _on_selection_changed method")

        # Check if the adapter has the signal
        assert hasattr(qt_adapter, "selectionChanged"), "Adapter missing selectionChanged signal"
        print("✅ Adapter has selectionChanged signal")

        # Check if the signal is connected
        signal = qt_adapter.selectionChanged
        print(f"Signal type: {type(signal)}")

        if hasattr(signal, "receivers"):
            receiver_count = signal.receivers()
            print(f"Signal receiver count: {receiver_count}")
            assert receiver_count > 0, "No receivers connected to selectionChanged signal"
            print("✅ Signal has receivers")
        else:
            print("⚠️ Cannot check signal receivers (PyQt6 compatibility)")

        # Check if the view's _on_selection_changed is connected
        print("Checking if view._on_selection_changed is connected...")

        # Try to emit a test signal and see if it's received
        call_count = 0
        received_data = None

        def mock_selection_changed(data):
            nonlocal call_count, received_data
            call_count += 1
            received_data = data
            print(f"Mock _on_selection_changed called with: {data}")

        # Replace the method temporarily
        original_method = view._on_selection_changed
        view._on_selection_changed = mock_selection_changed

        try:
            # Emit the signal
            print("Emitting test signal...")
            qt_adapter.selectionChanged.emit(np.array([True, False, True]))

            # Check if it was received
            if call_count > 0:
                print(f"✅ Signal received! Call count: {call_count}")
                print(f"✅ Received data: {received_data}")
            else:
                print("❌ Signal NOT received!")
                print("This indicates a connection problem")

                # Let's check the connection more directly
                print("\n=== DEBUGGING CONNECTION ===")
                print(f"View model: {view._model}")
                print(f"Adapter: {qt_adapter}")
                print(f"Are they the same object? {view._model is qt_adapter}")

                # Check if the signal is the same
                if view._model:
                    print(f"View model selectionChanged: {view._model.selectionChanged}")
                    print(f"Adapter selectionChanged: {qt_adapter.selectionChanged}")
                    print(
                        f"Are they the same signal? {view._model.selectionChanged is qt_adapter.selectionChanged}"
                    )

        finally:
            # Restore the original method
            view._on_selection_changed = original_method

        print("Signal connection verification completed")

    def test_direct_signal_connection(self, view, qt_adapter):
        """Test direct signal connection without going through the model."""
        print("\n=== TESTING DIRECT SIGNAL CONNECTION ===")

        # Create a test signal using QObject

        class TestSignalEmitter(QObject):
            test_signal = Signal(object)

        emitter = TestSignalEmitter()

        # Connect it directly to the view
        call_count = 0
        received_data = None

        def test_handler(data):
            nonlocal call_count, received_data
            call_count += 1
            received_data = data
            print(f"Direct test handler called with: {data}")

        emitter.test_signal.connect(test_handler)

        # Emit the signal
        print("Emitting direct test signal...")
        emitter.test_signal.emit(np.array([True, False, True]))

        # Check if it was received
        assert call_count == 1, f"Expected 1 call to test handler, got {call_count}"
        assert received_data is not None, "No data received in test handler"
        print("✅ Direct signal connection works")

        print("Direct signal connection test completed")

    def test_signal_emission_timing(self, view, qt_adapter):
        """Test signal emission timing and order."""
        print("\n=== TESTING SIGNAL EMISSION TIMING ===")

        # Load mock data to trigger signals
        print("Loading mock data...")
        qt_adapter._core_model.load_mock_data()

        # Wait for residuals to be processed
        import time

        time.sleep(0.1)

        # Use the actual residuals from the model instead of mock data
        print("Using actual residuals from model...")
        # The residuals should be set by the on_residuals_changed signal
        residuals = getattr(view, "_current_residuals", None)
        print(f"Residuals available: {residuals is not None}")
        if residuals:
            print(f"Residuals data length: {len(residuals.get('mjd', []))}")

        # Track signal emissions
        signal_emissions = []

        def track_emission(signal_name, data):
            signal_emissions.append((signal_name, data))
            print(f"Signal emitted: {signal_name} with data type: {type(data)}")

        # Mock the signal adapter to track emissions
        original_emit = qt_adapter._signal_adapter.emit
        qt_adapter._signal_adapter.emit = lambda signal_name, *args: track_emission(
            signal_name, args[0] if args else None
        ) or original_emit(signal_name, *args)

        # Perform a selection operation
        print("Performing selection operation...")
        qt_adapter.toggle_selection(0)

        # Check what signals were emitted
        print(f"Signals emitted: {len(signal_emissions)}")
        for i, (signal_name, data) in enumerate(signal_emissions):
            print(f"  {i+1}. {signal_name}: {type(data)}")

        print("Signal emission timing test completed")

    def test_qt_signal_connection_debugging(self, view, qt_adapter):
        """Test Qt signal connection debugging."""
        print("\n=== TESTING QT SIGNAL CONNECTION DEBUGGING ===")

        # Check the Qt signal connection
        signal = qt_adapter.selectionChanged
        print(f"Signal object: {signal}")
        print(f"Signal type: {type(signal)}")

        # Check if it's a Qt signal

        print(f"Is Qt signal: {hasattr(signal, 'connect')}")
        print(f"Has emit method: {hasattr(signal, 'emit')}")

        # Try to connect a test handler
        test_call_count = 0
        test_received_data = None

        def test_qt_handler(data):
            nonlocal test_call_count, test_received_data
            test_call_count += 1
            test_received_data = data
            print(f"Test Qt handler called with: {data}")

        print("Connecting test Qt handler...")
        signal.connect(test_qt_handler)

        # Check receiver count
        if hasattr(signal, "receivers"):
            receiver_count = signal.receivers()
            print(f"Signal receiver count after test connection: {receiver_count}")

        # Emit test signal
        print("Emitting test Qt signal...")
        signal.emit(np.array([True, False, True]))

        # Check if test handler was called
        if test_call_count > 0:
            print(f"✅ Test Qt handler called! Count: {test_call_count}")
        else:
            print("❌ Test Qt handler NOT called!")

        # Now test with the actual view method
        print("\nTesting with actual view method...")
        view_call_count = 0
        view_received_data = None

        def mock_view_handler(data):
            nonlocal view_call_count, view_received_data
            view_call_count += 1
            view_received_data = data
            print(f"Mock view handler called with: {data}")

        # Replace the view method
        original_view_method = view._on_selection_changed
        view._on_selection_changed = mock_view_handler

        try:
            # Emit signal
            print("Emitting signal to view method...")
            signal.emit(np.array([False, True, False]))

            if view_call_count > 0:
                print(f"✅ View method called! Count: {view_call_count}")
            else:
                print("❌ View method NOT called!")
                print("This suggests the view method is not properly connected")
        finally:
            # Restore original method
            view._on_selection_changed = original_view_method

        print("Qt signal connection debugging test completed")
