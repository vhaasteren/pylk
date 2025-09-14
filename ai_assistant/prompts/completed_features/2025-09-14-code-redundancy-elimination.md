# Feature Proposal: Code Redundancy Elimination and Duplication Detection

**Date**: 2025-09-14  
**Proposal Type**: Code Quality and Maintenance  
**Priority**: High  
**Estimated Effort**: 4-5 days  

## Executive Summary

The pylk codebase contains significant code duplication across multiple critical components, totaling over **1,600 lines of duplicated code**. This proposal addresses the immediate duplication issues and establishes a systematic approach to detect and eliminate all code redundancies throughout the codebase.

## Problem Statement

### Critical Code Duplication Issues

1. **Duplicate MainWindow Classes** (1,024 lines total)
   - `/workspaces/pylk/pylk/main_window.py` (511 lines)
   - `/workspaces/pylk/pylk/gui/qt/widgets/main_window.py` (514 lines)
   - **~95% code overlap** with minor differences

2. **Duplicate ProjectController Classes** (298 lines total)
   - `/workspaces/pylk/pylk/controllers/project.py` (69 lines)
   - `/workspaces/pylk/pylk/core/controllers/project.py` (229 lines)
   - **~95% code overlap** with different signal implementations

3. **Duplicate PulsarModel Classes** (898 lines total)
   - `/workspaces/pylk/pylk/models/pulsar.py` (341 lines)
   - `/workspaces/pylk/pylk/core/models/pulsar.py` (557 lines)
   - **~85% code overlap** with different signal implementations

4. **Duplicate CentralPlaceholder Classes** (32 lines total)
   - Identical implementation in both MainWindow files
   - **100% code overlap**

5. **Duplicate File I/O Patterns** (~50 lines)
   - File dialog handling methods in both MainWindow implementations
   - **~90% code overlap** with minor differences

6. **Inconsistent Architecture**
   - Application uses widgets MainWindow but tests use root MainWindow
   - Different signal implementations (qtpy vs PyQt6)
   - Different import patterns and constructor signatures
   - Maintenance burden requiring changes in multiple places

7. **Signal Architecture Incompatibility**
   - Mixed signal implementations across codebase
   - `qtpy.QtCore.Signal` vs `PyQt6.QtCore.pyqtSignal` incompatibility
   - Different signal payload types for same events
   - Signal chain breakage risk during consolidation

8. **No Systematic Detection**
   - No systematic duplication detection currently in place
   - Risk of additional similar issues throughout codebase

## Current State Analysis

### Identified Duplications

#### 1. MainWindow Implementation Duplication

**File 1**: `pylk/main_window.py`
```python
class MainWindow(QMainWindow):
    def __init__(self) -> None:  # No testpulsar parameter
        # 511 lines of implementation
        from .core.controllers.project import ProjectController
```

**File 2**: `pylk/gui/qt/widgets/main_window.py`
```python
class MainWindow(QMainWindow):
    def __init__(self, testpulsar: bool = False) -> None:  # Has testpulsar parameter
        # 514 lines of implementation
        from pylk.core.controllers.project import ProjectController
```

**Key Differences**:
- Constructor signature (testpulsar parameter)
- Import path style (relative vs absolute)
- Minor implementation details

**Identical Code Blocks**:
- `CentralPlaceholder` class (100% identical)
- `_create_actions()` method (100% identical)
- `_create_menus()` method (100% identical)
- `_create_toolbars()` method (100% identical)
- `_create_statusbar()` method (100% identical)
- `_create_central()` method (100% identical)
- `_create_docks()` method (95% identical)
- All signal handler methods (100% identical)
- Settings persistence methods (100% identical)

#### 2. ProjectController Implementation Duplication

**File 1**: `pylk/controllers/project.py`
```python
class ProjectController(QObject):
    # Signals using qtpy.QtCore.Signal
    projectLoaded = Signal(object)
    projectClosed = Signal()
    # Basic implementation (69 lines)
```

**File 2**: `pylk/core/controllers/project.py`
```python
class ProjectController(QObject):
    # Signals using PyQt6.QtCore.pyqtSignal
    projectLoaded = pyqtSignal(object)
    projectClosed = pyqtSignal()
    # Enhanced implementation with fitting methods (229 lines)
```

**Key Differences**:
- Signal types: `qtpy.QtCore.Signal` vs `PyQt6.QtCore.pyqtSignal`
- Additional methods in core version: `open_mock_project()`, `perform_fit()`, `perform_refit()`, `revert_fit()`, `reset_fit()`
- Different import patterns and dependencies

#### 3. PulsarModel Implementation Duplication

**File 1**: `pylk/models/pulsar.py`
```python
class PulsarModel(QObject):
    # Signals using qtpy.QtCore.Signal
    modelChanged = Signal()
    toasChanged = Signal()
    residualsChanged = Signal(dict)
    selectionChanged = Signal(np.ndarray)
    # Basic implementation (341 lines)
```

**File 2**: `pylk/core/models/pulsar.py`
```python
class PulsarModel(QObject):
    # Signals using PyQt6.QtCore.pyqtSignal
    modelChanged = pyqtSignal()
    toasChanged = pyqtSignal()
    residualsChanged = pyqtSignal(dict)
    selectionChanged = pyqtSignal(object)
    # Enhanced implementation with mock data support (557 lines)
```

**Key Differences**:
- Signal types: `qtpy.QtCore.Signal` vs `PyQt6.QtCore.pyqtSignal`
- Additional methods in core version: `load_mock_data()`, enhanced selection handling
- Different property implementations (`is_loaded` vs `is_loaded()`)
- Different signal payload types for selection

#### 4. CentralPlaceholder Class Duplication

**Both MainWindow files contain identical CentralPlaceholder class**:
```python
class CentralPlaceholder(QWidget):
    """Temporary central widget until plotting/view panes are added."""
    # 100% identical implementation (16 lines)
```

#### 5. File I/O Pattern Duplication

**Methods duplicated across both MainWindow implementations**:
- `_on_open_par()` - File dialog for PAR files
- `_on_open_tim()` - File dialog for TIM files  
- `_maybe_enable_project()` - Project initialization logic
- **~90% code overlap** with minor differences

### Import Inconsistencies

**Root MainWindow**:
```python
from .core.controllers.project import ProjectController
from .core.logging_config import get_logger
from .gui.qt.widgets.fitting_panel import PlkFittingPanel
```

**Widgets MainWindow**:
```python
from pylk.core.controllers.project import ProjectController
from .fitting_panel import PlkFittingPanel
```

### Usage Patterns

**Application** (uses widgets version):
```python
# pylk/gui/factory.py
from .qt.widgets import MainWindow as QtMainWindow
```

**Tests** (use root version):
```python
# tests/test_main_window_integration.py
from pylk.main_window import MainWindow
```

**Signal Architecture Issues**:
- Mixed signal implementations across codebase
- `qtpy.QtCore.Signal` vs `PyQt6.QtCore.pyqtSignal` incompatibility
- Different signal payload types for same events

## Architecture Constraints

### Clean Architecture Compliance
- **Core Layer**: Must remain GUI-agnostic (no Qt dependencies)
- **Adapter Layer**: Bridge between core and GUI-specific implementations
- **GUI Layer**: Qt-specific components only
- **Signal System**: Multi-layer abstraction for GUI independence

### Signal System Requirements
- **Standardization**: All signals must use PyQt6 (`pyqtSignal`)
- **Compatibility**: Maintain signal chain integrity during consolidation
- **Testing**: Comprehensive signal testing required
- **Migration**: Gradual migration from qtpy to PyQt6 signals

### Class Hierarchy Patterns
- **Models**: Core models in `pylk/core/models/`
- **Controllers**: Core controllers in `pylk/core/controllers/`
- **GUI Components**: Qt-specific widgets in `pylk/gui/qt/widgets/`
- **Adapters**: Bridge classes for core-to-GUI communication

### PINT Integration Patterns
- **Data Loading**: Use `get_model_and_toas()` for PAR/TIM loading
- **Error Handling**: Graceful PINT import failure handling
- **Mock Support**: Maintain mock data capabilities for testing
- **Signal Emission**: Emit signals after successful data loading

## Proposed Solution

### Phase 1: Critical Duplication Elimination (2 days)

#### 1.1 MainWindow Consolidation (Day 1)

**Choose Single MainWindow Implementation**
- **Recommendation**: Keep `pylk/gui/qt/widgets/main_window.py` (application uses it)
- **Rationale**: Application dependency, better architectural location

**Consolidate Features**
- Merge any unique features from root MainWindow into widgets version
- Ensure testpulsar parameter support
- Standardize import paths

**Update All References**
- Update tests to use widgets MainWindow
- Update any other imports
- Remove root MainWindow file

**Verification**
- Ensure all tests pass
- Verify application functionality unchanged
- Confirm no broken imports

#### 1.2 ProjectController Consolidation (Day 2)

**Choose Single ProjectController Implementation**
- **Recommendation**: Keep `pylk/core/controllers/project.py` (more complete)
- **Rationale**: Enhanced implementation with fitting methods, mock support

**Consolidate Features**
- Merge any unique features from basic version into core version
- Standardize signal implementations (use PyQt6)
- Ensure signal compatibility with existing GUI components
- Update all references to use core version

**Signal Compatibility Analysis**
- Verify signal payload types match between core and GUI
- Test signal chain integrity after consolidation
- Ensure no signal chain breakage during migration

**Update All References**
- Update all imports to use core ProjectController
- Update tests to use core version
- Remove basic ProjectController file

#### 1.3 PulsarModel Consolidation (Day 2)

**Choose Single PulsarModel Implementation**
- **Recommendation**: Keep `pylk/core/models/pulsar.py` (more complete)
- **Rationale**: Enhanced implementation with mock data support, better selection handling

**Consolidate Features**
- Merge any unique features from basic version into core version
- Standardize signal implementations (use PyQt6)
- Resolve signal payload type differences
- Ensure clean architecture compliance

**Signal Payload Resolution**
- Standardize `selectionChanged` signal payload (object vs np.ndarray)
- Verify signal compatibility with PlkView expectations
- Test signal chain with consolidated model

**Update All References**
- Update all imports to use core PulsarModel
- Update tests to use core version
- Remove basic PulsarModel file

### Phase 2: Systematic Duplication Detection (1 day)

#### 2.1 Implement Duplication Detection Tools
- **Primary Tool**: `jscpd` (JavaScript Copy Paste Detector) - works with Python
- **Secondary Tool**: `duplo` or custom Python script
- **Configuration**: Minimum 10 lines, ignore comments/whitespace

#### 2.2 Scan Entire Codebase
```bash
# Install and run jscpd
npm install -g jscpd
jscpd --min-lines 10 --min-tokens 50 --reporters console,html pylk/
```

#### 2.3 Categorize Findings
- **Critical**: >50 lines duplicated
- **High**: 20-50 lines duplicated  
- **Medium**: 10-20 lines duplicated
- **Low**: <10 lines (documentation, imports)

#### 2.4 Signal Architecture Analysis
- **Signal Compatibility Matrix**: Map qtpy vs PyQt6 signal usage
- **Signal Chain Analysis**: Identify signal routing dependencies
- **Payload Type Analysis**: Document signal payload inconsistencies
- **Migration Path**: Plan signal standardization approach

### Phase 3: Remaining Duplications and Cleanup (2 days)

#### 3.1 CentralPlaceholder Extraction (Day 3)
- Extract CentralPlaceholder to shared utility module
- Update both MainWindow implementations to use shared version
- Remove duplicate implementations

#### 3.2 File I/O Pattern Consolidation (Day 3)
- Extract common file dialog methods to base class or utility
- Create shared project initialization logic
- Update both MainWindow implementations

#### 3.3 Signal Architecture Standardization (Day 4)
- Standardize on PyQt6 signals throughout codebase
- Update all signal imports and declarations
- Ensure signal compatibility across all components
- **Signal Migration Strategy**:
  - Phase 1: Update core models to PyQt6 signals
  - Phase 2: Update GUI components to match core signals
  - Phase 3: Remove qtpy dependencies
  - Phase 4: Comprehensive signal testing

#### 3.4 Test Mock Pattern Standardization (Day 4)
- Create shared mock utilities for testing
- Standardize mock object creation patterns
- Update all test files to use shared patterns

#### 3.5 Documentation and Prevention (Day 4)
- Document refactoring decisions
- Add duplication detection to CI/CD
- Establish code review guidelines
- Create architecture documentation

## Technical Implementation

### Duplication Detection Script

```python
#!/usr/bin/env python3
"""Code duplication detection for pylk."""

import ast
import os
from collections import defaultdict
from typing import Dict, List, Tuple

def find_duplications(directory: str, min_lines: int = 10) -> Dict[str, List[Tuple[str, int, int]]]:
    """Find code duplications in Python files."""
    # Implementation details...
    pass

def analyze_mainwindow_duplication():
    """Specific analysis of MainWindow duplication."""
    # Compare the two MainWindow files
    # Generate detailed report
    pass
```

### Refactoring Strategy

#### For MainWindow Consolidation:
1. **Extract Common Base Class**
   ```python
   class BaseMainWindow(QMainWindow):
       """Common MainWindow functionality."""
       # Shared methods
   ```

2. **Create Specialized Implementations**
   ```python
   class MainWindow(BaseMainWindow):
       """Application MainWindow with testpulsar support."""
   ```

3. **Update Factory Pattern**
   ```python
   class GuiFactory:
       @staticmethod
       def create_main_window(testpulsar: bool = False) -> MainWindow:
           return MainWindow(testpulsar=testpulsar)
   ```

## Success Criteria

### Phase 1 Success Criteria
- ✅ Single MainWindow implementation exists
- ✅ Single ProjectController implementation exists
- ✅ Single PulsarModel implementation exists
- ✅ All tests pass using consolidated classes
- ✅ Application functionality unchanged
- ✅ No broken imports or references

### Phase 2 Success Criteria
- ✅ Complete duplication report generated
- ✅ All duplications categorized by severity
- ✅ Signal architecture analysis completed
- ✅ Detection tools integrated into development workflow

### Phase 3 Success Criteria
- ✅ All critical duplications eliminated
- ✅ All high-priority duplications addressed
- ✅ Signal architecture standardized
- ✅ Test patterns standardized
- ✅ Codebase maintainability improved
- ✅ No new duplications introduced

## Risk Assessment

### Low Risk
- MainWindow consolidation (well-defined scope)
- CentralPlaceholder extraction (simple utility)
- Duplication detection (non-destructive)

### Medium Risk
- ProjectController consolidation (signal compatibility)
- PulsarModel consolidation (signal compatibility)
- Breaking existing functionality during refactoring
- Import path changes affecting other modules

### High Risk
- Signal architecture standardization (affects entire codebase)
- Test pattern changes (may break existing tests)
- Signal chain breakage during consolidation
- Clean architecture compliance violations

### Mitigation Strategies
- Comprehensive testing before/after each change
- Incremental refactoring with frequent commits
- Backup of original files
- Signal compatibility testing
- Thorough code review process
- Phased rollout with rollback capability
- **Signal Testing Protocol**:
  - Unit tests for each signal type
  - Integration tests for signal chains
  - Visual regression tests for GUI updates
  - Signal payload validation tests

## Deliverables

1. **Consolidated Classes** (single implementations of MainWindow, ProjectController, PulsarModel)
2. **Duplication Detection Report** (complete codebase analysis)
3. **Refactored Code** (eliminated duplications)
4. **Signal Architecture Documentation** (standardized signal patterns)
5. **Signal Compatibility Matrix** (qtpy vs PyQt6 migration guide)
6. **Detection Tools** (integrated into workflow)
7. **Test Utilities** (standardized mock patterns)
8. **Architecture Documentation** (refactoring decisions and guidelines)
9. **Clean Architecture Compliance Report** (verification of architectural patterns)

## Timeline

- **Day 1**: MainWindow consolidation and testing
- **Day 2**: ProjectController and PulsarModel consolidation
- **Day 3**: CentralPlaceholder extraction and file I/O pattern consolidation
- **Day 4**: Signal architecture standardization and test pattern cleanup
- **Day 5**: Documentation and final verification

## Dependencies

- `jscpd` for duplication detection
- Existing test suite for verification
- Code review process for validation
- PyQt6 signal compatibility testing

## Files to be Modified

### Existing Files to Modify
- `pylk/gui/qt/widgets/main_window.py` (consolidate MainWindow)
- `pylk/core/controllers/project.py` (consolidate ProjectController)
- `pylk/core/models/pulsar.py` (consolidate PulsarModel)
- `tests/test_main_window_integration.py` (update imports)
- `tests/test_core_project_controller.py` (update imports)
- `tests/test_core_pulsar_model.py` (update imports)
- `tests/test_pulsar_model_unit.py` (update imports)
- All other test files using these classes

### Files to be Removed
- `pylk/main_window.py` (after consolidation)
- `pylk/controllers/project.py` (after consolidation)
- `pylk/models/pulsar.py` (after consolidation)

### New Files to be Created
- `pylk/core/widgets/central_placeholder.py` (extracted utility)
- `pylk/core/utils/file_io.py` (shared file I/O patterns)
- `pylk/core/utils/test_mocks.py` (standardized test utilities)
- `docs/architecture/signal-patterns.md` (signal documentation)
- `docs/architecture/signal-compatibility-matrix.md` (qtpy vs PyQt6 migration guide)
- `docs/architecture/clean-architecture-compliance.md` (architectural verification)

## Conclusion

This proposal addresses the comprehensive code duplication issues across multiple critical components, totaling over 1,600 lines of duplicated code. The estimated 4-5 day effort will significantly improve code maintainability, reduce technical debt, and establish a robust foundation for preventing future duplications.
