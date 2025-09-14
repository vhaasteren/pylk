"""Qt-specific widgets."""

from .fit_stats_widget import PlkFitStatsWidget, PlkResidualSwitchWidget
from .fitting_controls_widget import PlkActionsWidget, PlkFittingOptionsWidget
from .fitting_panel import PlkFittingPanel
from .main_window import MainWindow
from .parameter_selection_widget import PlkFitBoxesWidget, PlkParameterGroupWidget
from .plk_view import PlkView

__all__ = [
    "MainWindow",
    "PlkView",
    "PlkFitBoxesWidget",
    "PlkParameterGroupWidget",
    "PlkActionsWidget",
    "PlkFittingOptionsWidget",
    "PlkFitStatsWidget",
    "PlkResidualSwitchWidget",
    "PlkFittingPanel",
]
