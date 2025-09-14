# Feature Prompt: Multi-GUI Architecture Refactor

**Date**: 2025-01-10  
**Role**: Feature Implementer  
**Template**: feature_kickoff.md  
**Complexity**: High (Architecture refactoring)

## Goal

Refactor the current Pylk codebase to support multiple GUI frameworks (Qt, Tkinter, future web) by creating a clean separation between GUI-agnostic core logic and GUI-specific implementations. This will enable easy addition of alternative GUI frameworks in the future while maintaining the existing Qt6 functionality.

## Context

### RAG Context
The current codebase uses PINT for pulsar timing analysis with Qt6 for the GUI. Key components:
- `PulsarModel` - loads PAR+TIM files and computes pre-fit residuals
- `ProjectController` - manages project state and coordinates model/view
- `PlkView` - Matplotlib-based plotting widget
- `MainWindow` - main application window with dock panels

### Current Architecture Issues
- `PulsarModel` inherits from `QObject` and uses Qt signals
- `ProjectController` inherits from `QObject` 
- Tight coupling between core logic and Qt-specific code
- No abstraction layer for different GUI frameworks

### Constraints
- Follow prompts/shared/rules.md
- Maintain existing Qt6 functionality (no regressions)
- Maximum 300 LOC per milestone (adjusted from 4 to 6 milestones for realistic scope)
- End each milestone with PAUSE line
- Include tests for all new functionality
- No PINT imports in widgets (use dependency injection)

### Workflow Note
The 6-milestone structure is more realistic for this architectural refactoring. The original 4-milestone constraint was too rigid for the scope of work required. Each milestone now has a focused, achievable scope within the 300 LOC limit.

## Git Workflow
- **CRITICAL**: Check git status before ANY file modifications
- **If git status is clean**: AI proposes feature branch creation for human approval
- **If git status is dirty**: ABORT and ask human to clean up first
- Feature Implementer works on existing branch
- Feature Implementer proposes git commands for human approval
- Human approves git operations (AI has no git execution permissions)
- Branch naming: feat/multi-gui-architecture-refactor
- **NEVER work on main branch** - Always work on feature branch

## Pre-Implementation Git Check
**MANDATORY FIRST STEP**: Before making any file modifications, check git status:
```bash
git status --porcelain
```
- **If output is empty**: Propose feature branch creation for human approval
- **If output contains files**: ABORT and ask human to clean up git tree
- **Human must**: Commit, stash, or discard changes before implementation starts
- **This prevents**: Accidental commits of unrelated changes

## Feature Branch Creation
**If git status is clean**, propose branch creation:
```bash
git checkout -b feat/multi-gui-architecture-refactor
```
- **AI proposes the command** for human approval
- **Human approves** the branch creation
- **Only after approval** does AI proceed with implementation

## Deliverables

1. **Short plan** (steps + risks)
2. **Direct file modifications** (no diffs)
3. **Tests** (unit for core, integration for GUI adapters)
4. **Post-merge follow-ups** (bullets)

## Milestone Structure

### Milestone 1: Create Core Directory Structure & Interfaces
- Create `pylk/core/` directory structure
- Create abstract base classes (`ModelInterface`, `ControllerInterface`)
- Create core interfaces for signal handling
- Set up core package structure and imports
- **PAUSE** - Run `make fast` and verify core structure

### Milestone 2: Extract PulsarModel to Core
- Move `PulsarModel` to `pylk/core/models/pulsar.py`
- Remove Qt dependencies (QObject, Signal)
- Implement core signal handling interface
- Update tests to work with core PulsarModel
- **PAUSE** - Run `make fast` and verify core PulsarModel works

### Milestone 3: Extract ProjectController to Core
- Move `ProjectController` to `pylk/core/controllers/project.py`
- Remove Qt dependencies (QObject, Signal)
- Implement core signal handling interface
- Update tests to work with core ProjectController
- **PAUSE** - Run `make fast` and verify core ProjectController works

### Milestone 4: Create Qt Adapters
- Create `pylk/gui/qt/` directory structure
- Create Qt-specific signal adapters
- Create Qt-specific model and controller adapters
- Update existing Qt code to use adapters
- **PAUSE** - Run `make fast` and verify Qt adapters work

### Milestone 5: Refactor MainWindow & Widgets
- Move `MainWindow` to `pylk/gui/qt/main_window.py`
- Update `PlkView` to use Qt adapters
- Update all imports and dependencies
- Test Qt functionality end-to-end
- **PAUSE** - Run `make fast` and verify full Qt app works

### Milestone 6: Application Factory & Polish
- Create application factory pattern
- Update `app.py` to support multiple GUI frameworks
- Add command-line option for GUI selection
- Update documentation and CHANGELOG
- Final integration testing
- **PAUSE** - Run `make full` and verify complete system

## Success Criteria

- Code follows clean architecture (core/gui separation)
- All existing tests pass (`make full`)
- Pre-commit hooks pass
- No regressions in Qt functionality
- Core logic is completely GUI-agnostic
- Easy to add new GUI frameworks in the future
- CHANGELOG.md updated for user-facing changes

## Risk Assessment

- **Medium risk**: Significant refactoring could introduce bugs
- **Mitigation**: Incremental approach with tests at each step
- **Rollback plan**: Git branches allow easy rollback if needed

## Architecture Design

### Target Architecture
```
pylk/
├── core/                    # GUI-agnostic core logic
│   ├── models/             # PulsarModel, etc.
│   ├── controllers/        # ProjectController, etc.
│   └── interfaces/         # Abstract base classes
├── gui/                    # GUI-specific implementations
│   ├── qt/                 # Qt6 implementation
│   │   ├── adapters/       # Qt signal adapters
│   │   ├── widgets/        # Qt widgets
│   │   └── main_window.py  # Qt main window
│   └── tkinter/            # Future Tkinter implementation
└── app.py                  # Application factory
```

### Key Design Principles
- **Dependency Inversion**: Core depends on abstractions, not concrete GUI implementations
- **Interface Segregation**: Small, focused interfaces for each component
- **Single Responsibility**: Each class has one reason to change
- **Open/Closed**: Open for extension (new GUIs), closed for modification

## Implementation Notes

### Core Components
- `PulsarModel` becomes pure Python class (no Qt dependencies)
- `ProjectController` becomes pure Python class (no Qt dependencies)
- Create `ModelInterface` and `ControllerInterface` abstract base classes
- Use dependency injection for GUI-specific signal handling

### Qt Adapters
- `QtPulsarModelAdapter` wraps core `PulsarModel` with Qt signals
- `QtProjectControllerAdapter` wraps core `ProjectController` with Qt signals
- Maintain existing Qt signal/slot patterns for backward compatibility

### Testing Strategy
- Unit tests for core components (no GUI dependencies)
- Integration tests for Qt adapters
- End-to-end tests for full Qt application
- Mock tests for future GUI frameworks

---

**This prompt is ready for the Feature Implementer role to begin implementation.**
