# Feature Proposal: UI Redesign with Widget Replacement and Plugin Architecture

**Date**: 2025-09-18  
**Proposal Type**: Feature Implementation  
**Priority**: High  
**Estimated Effort**: 2-3 weeks  
**Status**: DRAFT - Not ready for implementation

## Executive Summary

This proposal outlines a comprehensive UI redesign for Pylk that replaces the current fixed parameter selection widget with a flexible widget replacement system and plugin architecture. The redesign enables external developers to create sophisticated parameter control widgets, visualization tools, and analysis interfaces without modifying Pylk's core code, while maintaining the existing signal architecture and MVC patterns.

## Problem Statement

### Current Limitations

1. **Fixed Parameter Widget**: The current `PlkFitBoxesWidget` is hardcoded and not suitable for large models like PTA models
2. **No Extensibility**: Users cannot add custom widgets or replace the parameter selection interface
3. **Limited Flexibility**: Single widget type cannot accommodate diverse use cases (basic parameters, advanced priors, model control, etc.)
4. **Development Barrier**: Creating new widgets requires modifying core Pylk code

### Future Requirements

- **Bayesian Priors Integration**: Parameters should always be fit when priors are incorporated
- **PTA Model Support**: Large models need specialized parameter management interfaces
- **Research Extensions**: Domain-specific analysis tools and visualization widgets
- **External Development**: Third-party widgets without core code modifications

## Proposed Solution

### Core Architecture

The solution implements a **widget replacement system** with **plugin architecture** that maintains the existing signal infrastructure while enabling external widget development.

#### 1. Widget Replacement System

**Current Layout**:
```
┌─────────────────────────────────────────────────────────┐
│                    Main Window                          │
├─────────────┬───────────────────────────────────────────┤
│   Fixed     │              Right Panel                  │
│ Parameter   │  ┌─────────────────────────────────────┐  │
│   Widget    │  │           Canvas                    │  │
│             │  └─────────────────────────────────────┘  │
└─────────────┴───────────────────────────────────────────┘
```

**New Layout**:
```
┌─────────────────────────────────────────────────────────┐
│                    Main Window                          │
├─────────────┬───────────────────────────────────────────┤
│ Replaceable │              Right Panel                  │
│   Widget    │  ┌─────────────────────────────────────┐  │
│   (Plugin)  │  │           Canvas                    │  │
│             │  └─────────────────────────────────────┘  │
└─────────────┴───────────────────────────────────────────┘
```

#### 2. Plugin Architecture

**Widget Interface**:
```python
class PylkWidgetInterface(ABC):
    @abstractmethod
    def get_widget_info(self) -> Dict[str, Any]: ...
    
    @abstractmethod
    def create_widget(self) -> QWidget: ...
    
    @abstractmethod
    def get_size_spec(self) -> Dict[str, Any]: ...
    
    @abstractmethod
    def get_required_signals(self) -> List[str]: ...
    
    @abstractmethod
    def get_required_methods(self) -> List[str]: ...

class PylkWidget(QWidget):
    # Standard signals
    parameterChanged = pyqtSignal(str, bool)
    componentChanged = pyqtSignal(str, bool)
    modelChanged = pyqtSignal(object)
    dataChanged = pyqtSignal(dict)
    
    # Required methods
    def set_model(self, model: Any) -> None: ...
    def get_selected_parameters(self) -> List[str]: ...
```

#### 3. Plugin Discovery System

**Discovery Mechanisms**:
1. **Entry Points**: `pylk.widgets` entry point for pip-installed plugins
2. **Local Plugins**: `pylk/plugins/` directory for built-in widgets
3. **User Plugins**: `~/.pylk/plugins/` directory for user-developed widgets

**Plugin Manager**:
```python
class WidgetPluginManager:
    def discover_plugins(self) -> None: ...
    def load_widget(self, widget_name: str) -> bool: ...
    def get_available_widgets(self) -> List[str]: ...
```

## Implementation Plan

### Phase 1: Core Widget Replacement (Week 1)

#### Milestone 1.1: Widget Interface Definition
- [ ] Create `PylkWidgetInterface` abstract base class
- [ ] Create `PylkWidget` base widget class
- [ ] Define standard signal interface
- [ ] Create size specification system
- [ ] Add comprehensive documentation

**Files to Create**:
- `pylk/widget_interface.py` - Core interface definitions
- `pylk/plugin_manager.py` - Plugin discovery and management
- `docs/widget-development-guide.md` - Developer documentation

#### Milestone 1.2: Main Window Integration
- [ ] Refactor `MainWindow` to support widget replacement
- [ ] Implement `switch_left_widget()` method
- [ ] Add widget menu for switching
- [ ] Implement proper size management
- [ ] Maintain existing signal connections

**Files to Modify**:
- `pylk/gui/qt/widgets/main_window.py` - Widget replacement logic
- `pylk/gui/qt/widgets/__init__.py` - Export new classes

#### Milestone 1.3: Built-in Widget Conversion
- [ ] Convert `PlkFitBoxesWidget` to plugin format
- [ ] Create additional built-in widgets (Model Control, Data Explorer)
- [ ] Test widget switching functionality
- [ ] Ensure backward compatibility

**Files to Modify**:
- `pylk/gui/qt/widgets/parameter_selection_widget.py` - Convert to plugin
- `pylk/gui/qt/widgets/main_window.py` - Register built-in widgets

**PAUSE: Milestone 1 complete. Test widget switching and size management.**

### Phase 2: Plugin Discovery System (Week 2)

#### Milestone 2.1: Plugin Discovery Implementation
- [ ] Implement entry point discovery for pip-installed plugins
- [ ] Add local plugin directory scanning
- [ ] Add user plugin directory support
- [ ] Create plugin validation system
- [ ] Add error handling and logging

**Files to Create**:
- `pylk/plugin_discovery.py` - Discovery mechanisms
- `pylk/plugins/` - Directory for built-in plugins
- `~/.pylk/plugins/` - User plugin directory

#### Milestone 2.2: Plugin Loading and Management
- [ ] Implement plugin loading with proper error handling
- [ ] Add plugin lifecycle management (initialize, cleanup)
- [ ] Create plugin configuration system
- [ ] Add plugin state persistence
- [ ] Implement plugin validation

**Files to Modify**:
- `pylk/plugin_manager.py` - Complete implementation
- `pylk/gui/qt/widgets/main_window.py` - Integrate plugin manager

#### Milestone 2.3: External Plugin Support
- [ ] Create example external plugin
- [ ] Add plugin packaging documentation
- [ ] Implement plugin distribution via PyPI
- [ ] Add plugin development tools
- [ ] Create plugin testing framework

**Files to Create**:
- `examples/plugin_template/` - Example plugin project
- `docs/plugin-development-guide.md` - Comprehensive guide
- `tools/plugin-validator.py` - Plugin validation tool

**PAUSE: Milestone 2 complete. Test external plugin loading and distribution.**

### Phase 3: Advanced Features and Integration (Week 3)

#### Milestone 3.1: Size Management and Layout
- [ ] Implement sophisticated size management
- [ ] Add widget resizing constraints
- [ ] Create layout persistence system
- [ ] Add splitter proportion management
- [ ] Implement window state restoration

**Files to Modify**:
- `pylk/gui/qt/widgets/main_window.py` - Advanced size management
- `pylk/core/settings.py` - Layout persistence

#### Milestone 3.2: Signal Architecture Integration
- [ ] Ensure all widgets use standard signal interface
- [ ] Add signal validation for external widgets
- [ ] Implement signal debugging tools
- [ ] Create signal documentation
- [ ] Add signal testing framework

**Files to Create**:
- `pylk/signal_validator.py` - Signal validation tools
- `tests/test_widget_signals.py` - Signal testing

#### Milestone 3.3: Documentation and Examples
- [ ] Complete developer documentation
- [ ] Create comprehensive examples
- [ ] Add video tutorials
- [ ] Create plugin gallery
- [ ] Add troubleshooting guide

**Files to Create**:
- `docs/plugin-gallery.md` - Showcase of available plugins
- `docs/troubleshooting.md` - Common issues and solutions
- `examples/` - Comprehensive example plugins

**PAUSE: Milestone 3 complete. Final testing and documentation review.**

## Technical Specifications

### Widget Interface Requirements

#### Required Signals
```python
parameterChanged = pyqtSignal(str, bool)  # parameter_name, is_checked
componentChanged = pyqtSignal(str, bool)  # component_name, is_checked
modelChanged = pyqtSignal(object)         # new model
dataChanged = pyqtSignal(dict)            # data update
```

#### Required Methods
```python
def set_model(self, model: Any) -> None
def get_selected_parameters(self) -> List[str]
def get_widget_info(self) -> Dict[str, Any]
def get_size_spec(self) -> Dict[str, Any]
```

#### Size Specification Format
```python
{
    'preferred_width': 350,
    'min_width': 250,
    'max_width': 500,
    'preferred_height': 400,
    'min_height': 200,
    'max_height': 800,
    'resizable': True,
}
```

### Plugin Discovery

#### Entry Point Format
```python
# setup.py
entry_points={
    "pylk.widgets": [
        "my-widget = my_package.widget:MyWidgetPlugin",
    ],
}
```

#### Directory Structure
```
pylk/
├── plugins/                    # Built-in plugins
│   ├── parameter_selection/
│   ├── model_control/
│   └── data_explorer/
├── widget_interface.py         # Core interface
└── plugin_manager.py          # Plugin management

~/.pylk/plugins/               # User plugins
├── my_custom_widget.py
└── advanced_analysis.py
```

### External Plugin Development

#### Package Structure
```
my-pylk-widget/
├── setup.py
├── pyproject.toml
├── README.md
├── my_pylk_widget/
│   ├── __init__.py
│   ├── widget.py
│   └── resources/
└── tests/
    └── test_widget.py
```

#### Installation Methods
```bash
# PyPI installation
pip install my-pylk-widget

# GitHub installation
pip install git+https://github.com/user/my-pylk-widget.git

# Local development
pip install -e ./my-pylk-widget

# User plugin directory
cp my_widget.py ~/.pylk/plugins/
```

## Success Criteria

### Functional Requirements
- [ ] Users can switch between different left widgets
- [ ] External developers can create widgets without modifying core code
- [ ] Widgets integrate seamlessly with existing signal architecture
- [ ] Size management works correctly for all widget types
- [ ] Plugin discovery works for all distribution methods

### Performance Requirements
- [ ] Widget switching completes in < 100ms
- [ ] Plugin discovery completes in < 500ms
- [ ] Memory usage remains stable across widget switches
- [ ] No performance degradation in existing functionality

### Quality Requirements
- [ ] All existing tests pass
- [ ] New tests cover widget interface and plugin system
- [ ] Code coverage maintained at > 90%
- [ ] Documentation complete and accurate
- [ ] No regressions in existing functionality

## Risk Assessment

### Low Risk ✅
- Widget replacement (straightforward with existing architecture)
- Signal interface standardization (follows existing patterns)
- Basic plugin discovery (standard Python mechanisms)

### Medium Risk ⚠️
- External plugin security (validation and sandboxing needed)
- Size management complexity (multiple widget types)
- Plugin state persistence (configuration management)

### High Risk ❌
- Breaking existing signal connections (careful testing required)
- Plugin compatibility across Pylk versions (versioning strategy needed)
- Performance impact of plugin discovery (optimization required)

## Dependencies

### Internal Dependencies
- Existing signal architecture (no changes required)
- Current widget system (conversion to plugin format)
- Main window layout system (modification required)

### External Dependencies
- `pkg_resources` for entry point discovery
- `importlib` for dynamic plugin loading
- Standard Python packaging tools

## Future Enhancements

### Phase 4: Advanced Plugin Features
- Plugin configuration UI
- Plugin dependency management
- Plugin versioning and updates
- Plugin marketplace integration

### Phase 5: Multi-Widget Support
- Multiple simultaneous widgets
- Widget docking system
- Custom layouts
- Widget communication protocols

## Conclusion

This proposal provides a comprehensive solution for Pylk's UI extensibility needs while maintaining the existing architecture's strengths. The widget replacement system enables immediate flexibility, while the plugin architecture provides long-term extensibility for external developers.

The phased approach ensures minimal risk while delivering maximum value, starting with simple widget replacement and building toward a full plugin ecosystem.

**Status**: DRAFT - This proposal is not ready for implementation and requires further refinement based on stakeholder feedback.

## Next Steps

1. **Review and Refine**: Gather feedback on technical approach and implementation plan
2. **Prototype Development**: Create proof-of-concept for widget replacement
3. **Community Input**: Engage with potential plugin developers for requirements
4. **Final Proposal**: Incorporate feedback and create implementation-ready proposal
5. **Implementation Planning**: Detailed milestone planning and resource allocation
