# Signal Chain Debugging and Verification

**Date**: 2025-09-11  
**Role**: Feature Implementer  
**Template**: Feature Implementation  
**Priority**: High  
**Dependencies**: Current keyboard event handling implementation  

## Goal

Debug and fix the signal chain connectivity issue where GUI components are not receiving selection change signals, despite signals being emitted from the core model. Implement comprehensive debugging tools and automated verification tests to ensure signal chain integrity.

## RAG Context

**CRITICAL**: Review the following design documents before implementation:
- `./blackboard/app-design.md` - High-level application architecture and signal flow
- `./blackboard/qt-signal-design.md` - Detailed Qt signal system analysis and comparison with qtip

**Key Context**:
- Current signal chain: `User Input → PlkView → QtPulsarModelAdapter → PulsarModel → SignalAdapter → PlkView`
- Issue: Signals ARE being received by GUI but visual updates are not working
- Evidence: Debug logs show "GUI received selection changed signal" messages but no plot updates
- Keyboard events working (h, k, r, u keys) but visual selection feedback not working
- Signal chain is functional but visual rendering pipeline is broken

## Git Workflow Requirements

**CRITICAL**: AI must follow this exact sequence:

1. **Check git status**: `git status --porcelain`
2. **Verify branch**: Ensure working on `feat/comprehensive-qt-signal-testing` branch (current branch with most commits)
3. **Clean working directory**: No uncommitted changes allowed
4. **Implement on feature branch**: Never work on main branch
5. **Merge back**: After completion, merge back into `feat/toa-selection-interaction/phase-1-1`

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
- End each milestone with PAUSE line
- **CRITICAL**: Follow `./prompts/roles/` specifications to the letter
- **CRITICAL**: Review `./blackboard/*.md` documents before implementation

## Milestone Structure

### Milestone 1: Visual Update Pipeline Debugging (Target: 250 LOC)
**Goal**: Debug why visual updates are not working despite signals being received

**Deliverables**:
1. **Enhanced PlkView visual update logging**:
   - Log plot update method calls and their results
   - Log matplotlib canvas draw operations
   - Log selection mask processing in visual updates
   - Log plot clearing and redrawing operations

2. **Visual update pipeline tracing**:
   - Trace the complete path from signal reception to plot update
   - Log matplotlib figure and axes state changes
   - Log plot data extraction and processing
   - Log canvas refresh operations

3. **Selection visualization debugging**:
   - Log selection mask application to plot data
   - Log color/marker changes for selected points
   - Log plot element updates (lines, markers, etc.)
   - Log visual feedback rendering

4. **Debug utility functions**:
   - `debug_plot_state()` - Show current plot state and data
   - `debug_visual_pipeline()` - Trace visual update pipeline
   - `debug_selection_rendering()` - Debug selection visualization
   - `debug_canvas_operations()` - Debug matplotlib canvas operations

**Success Criteria**:
- Visual update pipeline is fully traced and logged
- Selection rendering process is visible
- Canvas operations are tracked
- Root cause of visual update failure is identified

### Milestone 2: Visual Update Fix Implementation (Target: 280 LOC)
**Goal**: Fix the visual update pipeline based on debugging findings

**Deliverables**:
1. **Fix plot update methods**:
   - Fix `_update_plot_with_selection()` method
   - Fix matplotlib canvas draw operations
   - Fix plot data extraction and processing
   - Fix selection mask application to plot

2. **Fix selection visualization**:
   - Fix color/marker changes for selected points
   - Fix plot element updates (lines, markers, etc.)
   - Fix visual feedback rendering
   - Fix plot clearing and redrawing

3. **Fix canvas operations**:
   - Fix matplotlib figure and axes state management
   - Fix canvas refresh operations
   - Fix plot data synchronization
   - Fix visual update timing

4. **Visual update validation**:
   - Add runtime visual update validation
   - Add visual update health checks
   - Add visual update monitoring
   - Add visual update error recovery

**Success Criteria**:
- Visual updates work for all user interactions
- Selection feedback is visible and correct
- Plot updates are reliable and consistent
- Canvas operations work properly

### Milestone 3: Comprehensive Visual Testing (Target: 300 LOC)
**Goal**: Create comprehensive tests for visual update system

**Deliverables**:
1. **Visual update test suite**:
   - Test all visual update scenarios
   - Test selection visualization accuracy
   - Test plot update performance
   - Test visual update error handling

2. **Visual regression tests**:
   - Test visual consistency across interactions
   - Test visual update stability
   - Test visual update performance
   - Test visual update maintenance

3. **Visual debugging tools**:
   - Interactive visual state inspector
   - Visual update flow visualization
   - Visual performance monitoring
   - Visual error reporting

4. **Visual documentation**:
   - Document visual update architecture
   - Document visual debugging procedures
   - Document visual troubleshooting guide
   - Document visual best practices

**Success Criteria**:
- Complete visual update test coverage
- Visual debugging tools are functional
- Visual documentation is comprehensive
- Visual regression tests prevent future issues

### Milestone 4: Integration and Performance Testing (Target: 250 LOC)
**Goal**: Ensure complete integration and optimal performance

**Deliverables**:
1. **End-to-end integration tests**:
   - Test complete user interaction workflows
   - Test signal chain with visual updates
   - Test keyboard shortcuts with visual feedback
   - Test mouse interactions with visual updates

2. **Performance optimization**:
   - Optimize visual update performance
   - Optimize signal chain efficiency
   - Optimize memory usage
   - Optimize rendering speed

3. **User experience validation**:
   - Test user interaction responsiveness
   - Test visual feedback accuracy
   - Test error handling and recovery
   - Test edge cases and error scenarios

4. **Documentation and maintenance**:
   - Document complete system architecture
   - Document debugging procedures
   - Document troubleshooting guide
   - Document maintenance procedures

**Success Criteria**:
- Complete system integration works flawlessly
- Performance meets user expectations
- User experience is smooth and responsive
- System is well-documented and maintainable

## Success Criteria

- Visual updates work for all user interactions (selections, keyboard shortcuts)
- Selection feedback is visible and accurate
- Plot updates are reliable and consistent
- Signal chain is robust and reliable
- Comprehensive debugging tools are available
- All tests pass (`make full`)
- System performance meets user expectations
- System is well-documented and maintainable

## Verification Steps

1. **Milestone 1**: Run `make fast` to verify visual debugging works
2. **Milestone 2**: Test GUI with real data to verify visual updates work
3. **Milestone 3**: Run visual tests to verify comprehensive coverage
4. **Milestone 4**: Run full test suite to verify complete system integration

## Risk Assessment

- **Low Risk**: Visual debugging and test creation
- **Medium Risk**: Visual update fixes (may affect existing plot rendering)
- **High Risk**: Performance optimization (may require architecture changes)

## Dependencies

- Current keyboard event handling implementation
- Existing signal system architecture
- Qt signal/slot system
- Matplotlib plotting system

## Notes

- Focus on visual update pipeline debugging rather than signal chain debugging
- Signal chain is working - the issue is in visual rendering
- Maintain existing architecture where possible
- Prioritize working visual feedback over perfect design
- Use comprehensive logging to identify visual update root causes
- Create automated tests to prevent visual regression
