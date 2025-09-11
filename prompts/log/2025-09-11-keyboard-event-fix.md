# Feature: Fix Keyboard Event Handling and Focus Management

## Using prompts/roles/feature_implementer.md

## Goal
Fix keyboard event handling and focus management in Pylk's Qt GUI to ensure keyboard shortcuts ('h', 'k', 'r', 'u') work reliably in the real UI. Implement a dual-layer event handling system based on Qtip's proven approach, with comprehensive testing to verify both Qt-level and matplotlib-level keyboard events work correctly.

## RAG Context
Current implementation in `pylk/gui/qt/widgets/plk_view.py` only has matplotlib event handlers, which fail when the canvas doesn't have proper focus. Qtip's approach in `src-qtip/plk.py` shows proven pattern for dual event handling with both Qt-level `keyPressEvent()` and matplotlib event delegation. Existing signal chain works correctly (verified by comprehensive tests), but keyboard events are not reaching the GUI due to focus management issues.

## Git Workflow Requirements
**CRITICAL**: AI must follow this exact sequence:

1. **Check git status**: `git status --porcelain`
2. **Verify branch**: Ensure working on `feat/comprehensive-qt-signal-testing` branch
3. **Clean working directory**: No uncommitted changes allowed
4. **Implement on feature branch**: Never work on main branch

## Milestone Pause Protocol
**CRITICAL**: AI must follow this exact sequence:

1. **Complete milestone**: Implement all planned changes
2. **Run verification**: `make fast` to check for errors
3. **Add PAUSE line**: Exact text: "PAUSE: Milestone complete. Run `make fast` to verify, then continue."
4. **Provide summary**: Use milestone summary format
5. **STOP AND WAIT**: Do not continue until human approval
6. **Wait for human**: Human must test and approve before continuing

## Constraints
- Follow MVC pattern (no PINT in widgets)
- Include tests for all new functionality
- Use Qt signals/slots for communication
- Maximum 300 LOC per milestone
- End each milestone with PAUSE line (see shared/rules.md for details)
- Maintain backward compatibility with existing matplotlib events
- Base implementation on Qtip's proven approach in `src-qtip/plk.py`

## Milestone Structure
- **Target**: 4 milestones for this feature
- **LOC limit**: Maximum 300 LOC per milestone (hard constraint)
- **Focus**: Each milestone should be a logical, testable unit of work

### Milestone 1: Add Qt-Level Keyboard Event Handling
**Goal**: Implement Qt-level key event handling in PlkView class

**Deliverables**:
- Add `keyPressEvent()` method to `PlkView` class
- Implement keyboard shortcut handlers: `_show_help()`, `_rescale_plot()`, `_reset_selection()`, `_unselect_all()`
- Add key mapping function `_map_matplotlib_key_to_qt()`
- Ensure proper event propagation to parent widgets
- Add basic unit tests for Qt key event handling

**Files to modify**:
- `pylk/gui/qt/widgets/plk_view.py`
- `tests/test_keyboard_events.py` (new file)

**Success criteria**:
- Qt key events are properly handled by PlkView
- Key mapping works correctly for 'h', 'k', 'r', 'u' keys
- Event propagation to parent works
- Basic unit tests pass

**PAUSE: Milestone complete. Run `make fast` to verify, then continue.**

### Milestone 2: Implement Focus Management
**Goal**: Add proper focus management to ensure canvas receives keyboard events

**Deliverables**:
- Add `setFocusToCanvas()` method to PlkView
- Update click handlers to set focus after mouse interactions
- Set proper focus policies on both widget and canvas
- Add focus management unit tests
- Ensure focus is maintained during user interactions

**Files to modify**:
- `pylk/gui/qt/widgets/plk_view.py`
- `tests/test_keyboard_events.py`

**Success criteria**:
- Canvas receives focus after mouse clicks
- Focus policies are set correctly
- Focus management unit tests pass
- Canvas maintains focus during interactions

**PAUSE: Milestone complete. Run `make fast` to verify, then continue.**

### Milestone 3: Integrate Matplotlib and Qt Event Systems
**Goal**: Connect matplotlib and Qt event systems for seamless keyboard handling

**Deliverables**:
- Update matplotlib key event handler to delegate to Qt handler
- Ensure both event systems work together seamlessly
- Add event delegation unit tests
- Maintain backward compatibility with existing matplotlib events
- Test integration between both event systems

**Files to modify**:
- `pylk/gui/qt/widgets/plk_view.py`
- `tests/test_keyboard_events.py`

**Success criteria**:
- Matplotlib events delegate to Qt handlers
- Both event systems work together
- Backward compatibility maintained
- Event delegation tests pass

**PAUSE: Milestone complete. Run `make fast` to verify, then continue.**

### Milestone 4: Comprehensive Testing and Integration
**Goal**: Add comprehensive testing and verify integration with signal chain

**Deliverables**:
- Add integration tests with complete signal chain
- Test keyboard shortcuts trigger expected model operations
- Add performance tests for keyboard event handling
- Verify keyboard shortcuts work in real UI
- Add regression tests to prevent future issues

**Files to modify**:
- `tests/test_keyboard_events.py`
- `tests/test_signal_chain.py` (update existing tests)

**Success criteria**:
- All keyboard shortcuts work in real UI
- Integration with signal chain works correctly
- Comprehensive test coverage (unit, integration, performance)
- No regressions in existing functionality
- All tests pass (`make full`)

**PAUSE: Milestone complete. Run `make fast` to verify, then continue.**

## Success Criteria
- All keyboard shortcuts ('h', 'k', 'r', 'u') work in real UI
- Focus is properly managed during user interactions
- Both matplotlib and Qt event systems work together
- Comprehensive test coverage ensures reliability
- No regression in existing functionality
- All tests pass (`make full`)
- Code follows project standards

## Implementation Notes
- Base implementation on Qtip's approach in `src-qtip/plk.py`
- Use Qt's `QKeyEvent` for keyboard handling
- Implement proper focus management with `setFocusToCanvas()`
- Maintain existing matplotlib event handling for backward compatibility
- Add comprehensive unit tests for all new functionality
- Ensure integration with existing signal chain works correctly

## Risk Assessment
- **Low Risk**: Changes are additive and don't modify existing signal chain
- **Testing**: Comprehensive test coverage ensures reliability
- **Backward Compatibility**: Maintains existing matplotlib event handling
- **Focus**: Well-defined scope with clear success criteria
