"""Parameter selection widgets for fitting operations."""

from __future__ import annotations

import logging
from typing import Any

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (
    QCheckBox,
    QGroupBox,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

logger = logging.getLogger(__name__)


class PlkParameterGroupWidget(QGroupBox):
    """A group box for organizing parameters by component (e.g., Spindown, Astrometry)."""

    # Signals
    componentToggled = pyqtSignal(str, bool)  # component_name, is_checked
    parameterToggled = pyqtSignal(str, bool)  # parameter_name, is_checked

    def __init__(self, component_name: str, parent: QWidget | None = None) -> None:
        """Initialize the parameter group widget.

        Args:
            component_name: Name of the component (e.g., "Spindown", "Astrometry")
            parent: Optional parent widget
        """
        super().__init__(parent)
        self.component_name = component_name
        self.parameter_checkboxes: dict[str, QCheckBox] = {}

        self._setup_ui()

    def _setup_ui(self) -> None:
        """Set up the UI for the parameter group."""
        self.setTitle(self.component_name)
        self.setCheckable(True)
        self.setChecked(False)  # Start unchecked

        # Layout for parameter checkboxes
        self._layout = QVBoxLayout()
        self._layout.setContentsMargins(5, 5, 5, 5)
        self.setLayout(self._layout)

        # Connect component toggle signal
        self.toggled.connect(self._on_component_toggled)

    def add_parameter(self, parameter_name: str, is_checked: bool = False) -> None:
        """Add a parameter checkbox to this group.

        Args:
            parameter_name: Name of the parameter
            is_checked: Whether the parameter should be checked initially
        """
        checkbox = QCheckBox(parameter_name, self)
        checkbox.setChecked(is_checked)
        checkbox.stateChanged.connect(
            lambda checked, p=parameter_name: self._on_parameter_toggled(p, checked)
        )

        self.parameter_checkboxes[parameter_name] = checkbox
        self._layout.addWidget(checkbox)

        logger.debug(f"Added parameter {parameter_name} to component {self.component_name}")

    def remove_parameter(self, parameter_name: str) -> None:
        """Remove a parameter checkbox from this group.

        Args:
            parameter_name: Name of the parameter to remove
        """
        if parameter_name in self.parameter_checkboxes:
            checkbox = self.parameter_checkboxes[parameter_name]
            self._layout.removeWidget(checkbox)
            checkbox.deleteLater()
            del self.parameter_checkboxes[parameter_name]
            logger.debug(f"Removed parameter {parameter_name} from component {self.component_name}")

    def clear_parameters(self) -> None:
        """Remove all parameter checkboxes from this group."""
        for checkbox in self.parameter_checkboxes.values():
            self._layout.removeWidget(checkbox)
            checkbox.deleteLater()
        self.parameter_checkboxes.clear()
        logger.debug(f"Cleared all parameters from component {self.component_name}")

    def get_checked_parameters(self) -> list[str]:
        """Get list of checked parameter names.

        Returns:
            List of checked parameter names
        """
        return [
            name for name, checkbox in self.parameter_checkboxes.items() if checkbox.isChecked()
        ]

    def set_parameter_checked(self, parameter_name: str, checked: bool) -> None:
        """Set the checked state of a parameter.

        Args:
            parameter_name: Name of the parameter
            checked: Whether to check the parameter
        """
        if parameter_name in self.parameter_checkboxes:
            self.parameter_checkboxes[parameter_name].setChecked(checked)

    def _on_component_toggled(self, checked: bool) -> None:
        """Handle component toggle event.

        Args:
            checked: Whether the component is checked
        """
        # Update all parameter checkboxes to match component state
        for checkbox in self.parameter_checkboxes.values():
            checkbox.setChecked(checked)

        logger.debug(f"Component {self.component_name} {'checked' if checked else 'unchecked'}")
        self.componentToggled.emit(self.component_name, checked)

    def _on_parameter_toggled(self, parameter_name: str, checked: bool) -> None:
        """Handle parameter toggle event.

        Args:
            parameter_name: Name of the parameter that was toggled
            checked: Whether the parameter is checked
        """
        logger.debug(f"Parameter {parameter_name} {'checked' if checked else 'unchecked'}")
        self.parameterToggled.emit(parameter_name, checked)


class PlkFitBoxesWidget(QWidget):
    """Widget for selecting which parameters to fit (Qt6 equivalent of pintk's PlkFitBoxesWidget)."""

    # Signals
    parameterChanged = pyqtSignal(str, bool)  # parameter_name, is_checked
    componentChanged = pyqtSignal(str, bool)  # component_name, is_checked

    def __init__(self, parent: QWidget | None = None) -> None:
        """Initialize the parameter selection widget.

        Args:
            parent: Optional parent widget
        """
        super().__init__(parent)
        self._component_groups: dict[str, PlkParameterGroupWidget] = {}
        self._model: Any = None

        self._setup_ui()

    def _setup_ui(self) -> None:
        """Set up the UI with scrollable parameter selection."""
        # Main layout
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Scroll area for parameter groups
        self._scroll_area = QScrollArea()
        self._scroll_area.setWidgetResizable(True)
        from PyQt6.QtCore import Qt

        self._scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        # Container widget for parameter groups
        self._container_widget = QWidget()
        self._container_layout = QVBoxLayout()
        self._container_layout.setContentsMargins(5, 5, 5, 5)
        self._container_widget.setLayout(self._container_layout)

        self._scroll_area.setWidget(self._container_widget)
        main_layout.addWidget(self._scroll_area)

        self.setLayout(main_layout)

    def set_model(self, model: Any) -> None:
        """Set the PINT model and populate parameter checkboxes.

        Args:
            model: PINT timing model
        """
        self._model = model
        self._populate_parameters()

    def _populate_parameters(self) -> None:
        """Populate parameter checkboxes using PINT's dynamic filtering."""
        if not self._model:
            logger.warning("No model available for parameter population")
            return

        # Clear existing parameter groups
        self._clear_parameter_groups()

        try:
            # Use dynamic parameter filtering if available
            if hasattr(self._model, "get_parameter_groups"):
                # Use PulsarModel's dynamic filtering
                parameter_groups = self._model.get_parameter_groups()
                # Get free parameters from the underlying PINT model
                free_params = []
                if (
                    hasattr(self._model, "_pulsar")
                    and self._model._pulsar
                    and hasattr(self._model._pulsar, "model")
                ):
                    free_params = self._model._pulsar.model.free_params

                logger.debug(
                    f"Using dynamic filtering: {len(parameter_groups)} components, "
                    f"{sum(len(params) for params in parameter_groups.values())} parameters"
                )

                for comp_name, param_names in parameter_groups.items():
                    if not param_names:
                        continue

                    # Create component group
                    group_widget = PlkParameterGroupWidget(comp_name, self)

                    # Add parameters to group
                    for param_name in param_names:
                        # Check if parameter is currently free (not frozen)
                        is_checked = param_name in free_params
                        # Default DispersionDMX to off to avoid overwhelming the UI
                        if comp_name == "DispersionDMX":
                            is_checked = False
                        group_widget.add_parameter(param_name, is_checked)

                    # Connect signals
                    group_widget.componentToggled.connect(self._on_component_toggled)
                    group_widget.parameterToggled.connect(self._on_parameter_toggled)

                    # Add to layout
                    self._container_layout.addWidget(group_widget)
                    self._component_groups[comp_name] = group_widget

                    # Check component if any parameters are checked
                    if any(param_name in free_params for param_name in param_names):
                        group_widget.setChecked(True)

                    logger.debug(f"Added component {comp_name} with {len(param_names)} parameters")

            else:
                # Fallback to old method for backward compatibility
                logger.debug("Using fallback parameter filtering")
                components = self._model.components.keys()
                fitparams = [p for p in self._model.params if not getattr(self._model, p).frozen]

                logger.debug(
                    f"Found {len(components)} components and {len(fitparams)} fittable parameters"
                )

                for comp in components:
                    # Get parameters for this component using PINT's fittable_params
                    showpars = [
                        p
                        for p in self._model.components[comp].params
                        if (
                            p in self._model.fittable_params
                            and hasattr(self._model[p], "quantity")
                            and self._model[p].quantity is not None
                        )
                    ]

                    # Skip components without fittable parameters
                    if not showpars:
                        continue

                    # Create component group
                    group_widget = PlkParameterGroupWidget(comp, self)

                    # Add parameters to group
                    for par in showpars:
                        is_checked = par in fitparams
                        # Default DispersionDMX to off to avoid overwhelming the UI
                        if comp == "DispersionDMX":
                            is_checked = False
                        group_widget.add_parameter(par, is_checked)

                    # Connect signals
                    group_widget.componentToggled.connect(self._on_component_toggled)
                    group_widget.parameterToggled.connect(self._on_parameter_toggled)

                    # Add to layout
                    self._container_layout.addWidget(group_widget)
                    self._component_groups[comp] = group_widget

                    # Check component if any parameters are checked
                    if any(par in fitparams for par in showpars):
                        group_widget.setChecked(True)

                    logger.debug(f"Added component {comp} with {len(showpars)} parameters")

        except Exception as e:
            logger.error(f"Error populating parameters: {e}")
            # Create a placeholder for debugging
            placeholder = PlkParameterGroupWidget("Error", self)
            placeholder.add_parameter("Failed to load parameters", False)
            self._container_layout.addWidget(placeholder)
            self._component_groups["Error"] = placeholder

    def _clear_parameter_groups(self) -> None:
        """Clear all parameter groups."""
        for group in self._component_groups.values():
            self._container_layout.removeWidget(group)
            group.deleteLater()
        self._component_groups.clear()

    def get_selected_parameters(self) -> list[str]:
        """Get list of currently selected parameters.

        Returns:
            List of selected parameter names
        """
        selected = []
        for group in self._component_groups.values():
            selected.extend(group.get_checked_parameters())
        return selected

    def set_parameter_checked(self, parameter_name: str, checked: bool) -> None:
        """Set the checked state of a specific parameter.

        Args:
            parameter_name: Name of the parameter
            checked: Whether to check the parameter
        """
        for group in self._component_groups.values():
            if parameter_name in group.parameter_checkboxes:
                group.set_parameter_checked(parameter_name, checked)
                break

    def _on_component_toggled(self, component_name: str, checked: bool) -> None:
        """Handle component toggle event.

        Args:
            component_name: Name of the component
            checked: Whether the component is checked
        """
        logger.debug(f"Component {component_name} {'checked' if checked else 'unchecked'}")
        self.componentChanged.emit(component_name, checked)

    def _on_parameter_toggled(self, parameter_name: str, checked: bool) -> None:
        """Handle parameter toggle event.

        Args:
            parameter_name: Name of the parameter
            checked: Whether the parameter is checked
        """
        logger.debug(f"Parameter {parameter_name} {'checked' if checked else 'unchecked'}")
        self.parameterChanged.emit(parameter_name, checked)
