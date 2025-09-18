# Pylk Signal Architecture Standardization

**Date**: 2025-01-28  
**Author**: Feature Proposal Writer  
**Status**: Proposal  
**Priority**: Medium  
**Estimated Effort**: 2-3 days  

## Executive Summary

This proposal addresses critical signal architecture issues in Pylk that have led to signal duplication, dead signals, unclear responsibilities, and inconsistent patterns. The current hybrid MVC signal architecture needs standardization to improve maintainability, reduce bugs, and enhance developer experience.

## Problem Statement

### Current Issues

1. **Signal Duplication**: `fitCompleted` signal emitted by both `PulsarModel` and `ProjectController`, causing duplicate plot updates and visual flicker
2. **Dead Signals**: `modelChanged` and `toasChanged` signals defined but never connected, creating dead code
3. **Unclear Responsibilities**: Both model and controller layers emit parameter-related signals without clear ownership
4. **Inconsistent Patterns**: No standardized naming conventions or signal lifecycle management
5. **Documentation Gap**: Signal purposes and responsibilities not clearly documented

### Impact

- **User Experience**: Visual flicker during fitting operations
- **Developer Experience**: Confusion about which signals to use
- **Maintainability**: Dead code and inconsistent patterns
- **Performance**: Unnecessary signal emissions and memory usage

## Proposed Solution

### 1. Signal Responsibility Matrix

#### Model Layer (`PulsarModel`)
**Purpose**: Data state changes and model-specific events
**Signal Prefix**: `data*`

| Signal | Purpose | Connected To | Lifecycle |
|--------|---------|--------------|-----------|
| `dataSelectionChanged(np.ndarray)` | TOA selection changes | `PlkView._on_selection_changed` | Active |
| `dataResidualsChanged(dict)` | Residuals data changes | `PlkView.on_residuals_changed` | Active |
| `dataModelStateChanged(str)` | Model state changes | `MainWindow._on_model_state_changed` | Active |
| `dataParameterValuesChanged(dict)` | Parameter value changes | `MainWindow._on_parameter_values_changed` | Active |

#### Controller Layer (`ProjectController`)
**Purpose**: Business logic coordination and workflow management
**Signal Prefix**: `operation*`

| Signal | Purpose | Connected To | Lifecycle |
|--------|---------|--------------|-----------|
| `operationProjectLoaded(object)` | Project loaded | `MainWindow._on_project_loaded` | Active |
| `operationProjectClosed()` | Project closed | `MainWindow._on_project_closed` | Active |
| `operationFitStarted()` | Fitting started | `MainWindow._on_fit_started` | Active |
| `operationFitCompleted(dict)` | Fitting completed | `MainWindow._on_fit_completed` | Active |
| `operationFitFailed(str)` | Fitting failed | `MainWindow._on_fit_failed` | Active |
| `operationFitProgress(str)` | Fitting progress | `MainWindow._on_fit_progress` | Active |
| `operationParametersChanged(dict)` | Parameter changes | `MainWindow._on_parameters_changed` | Active |
| `operationStatisticsUpdated(dict)` | Statistics updated | `MainWindow._on_statistics_updated` | Active |

#### GUI Layer
**Purpose**: User interaction and UI state management
**Signal Prefix**: `user*`

| Widget | Signal | Purpose | Connected To |
|--------|--------|---------|--------------|
| `FittingPanel` | `userFitRequested()` | User clicked fit | `ProjectController.perform_fit` |
| `FittingPanel` | `userParameterChanged(str, bool)` | User changed parameter | `MainWindow._on_parameter_changed` |
| `FittingPanel` | `userComponentChanged(str, bool)` | User changed component | `MainWindow._on_component_changed` |
| `ParameterSelectionWidget` | `userParameterToggled(str, bool)` | User toggled parameter | `FittingPanel._on_parameter_toggled` |
| `ParameterSelectionWidget` | `userComponentToggled(str, bool)` | User toggled component | `FittingPanel._on_component_toggled` |

### 2. Signal Naming Conventions

#### Standardized Naming Pattern
```
[Layer][Category][Action][Changed/Requested/Completed/Failed]
```

**Examples**:
- `dataSelectionChanged` - Model layer, data category, selection action, changed state
- `operationFitCompleted` - Controller layer, operation category, fit action, completed state
- `userParameterToggled` - GUI layer, user category, parameter action, toggled state

#### Signal Categories
- **Data**: Model state changes
- **Operation**: Business logic operations
- **User**: User interactions
- **System**: System events

### 3. Signal Lifecycle Management

#### Signal Creation
- Define signals in class `__init__` method
- Use descriptive names following naming conventions
- Include type hints for signal parameters

#### Signal Connection
- Connect signals in dedicated setup methods
- Use consistent connection patterns
- Document signal connections in class docstrings

#### Signal Cleanup
- Disconnect signals in cleanup methods
- Handle signal disconnection errors gracefully
- Clear signal references when objects are destroyed

### 4. Dead Signal Removal

#### Signals to Remove
- `PulsarModel.modelChanged` - Never connected, no clear purpose
- `PulsarModel.toasChanged` - Never connected, no clear purpose

#### Signals to Rename
- `PulsarModel.selectionChanged` → `dataSelectionChanged`
- `PulsarModel.residualsChanged` → `dataResidualsChanged`
- `PulsarModel.parameterValuesChanged` → `dataParameterValuesChanged`
- `PulsarModel.modelStateChanged` → `dataModelStateChanged`

### 5. Signal Duplication Resolution

#### Remove Duplicate Emissions
- Remove `fitCompleted` emission from `PulsarModel.fit_model()`
- Keep `operationFitCompleted` emission in `ProjectController.perform_fit()`
- Ensure single source of truth for each signal

#### Consolidate Parameter Signals
- Keep `operationParametersChanged` in `ProjectController` for business logic
- Keep `dataParameterValuesChanged` in `PulsarModel` for data state
- Document clear distinction between the two

## Implementation Plan

### Phase 1: Signal Standardization (Day 1)
1. **Rename existing signals** to follow naming conventions
2. **Remove dead signals** (`modelChanged`, `toasChanged`)
3. **Update signal connections** to use new names
4. **Update signal emissions** to use new names

### Phase 2: Duplication Resolution (Day 2)
1. **Remove duplicate signal emissions**
2. **Consolidate parameter-related signals**
3. **Update signal handlers** to use correct signals
4. **Test signal flow** to ensure no regressions

### Phase 3: Documentation and Testing (Day 3)
1. **Update comprehensive design documentation**
2. **Create signal responsibility matrix**
3. **Add signal flow diagrams**
4. **Create signal cleanup guidelines**
5. **Add comprehensive signal tests**

## Success Criteria

### Functional Requirements
- [ ] All signals follow standardized naming conventions
- [ ] No duplicate signal emissions
- [ ] No dead signals in codebase
- [ ] All signals properly connected and documented
- [ ] Signal cleanup implemented

### Performance Requirements
- [ ] No unnecessary signal emissions
- [ ] No memory leaks from unconnected signals
- [ ] Fitting operations work without visual flicker
- [ ] All existing functionality preserved

### Documentation Requirements
- [ ] Signal responsibility matrix documented
- [ ] Signal flow diagrams created
- [ ] Signal naming conventions documented
- [ ] Signal cleanup guidelines created

## Risk Assessment

### Low Risk
- Signal renaming (mechanical change)
- Dead signal removal (no impact on functionality)
- Documentation updates (no code changes)

### Medium Risk
- Signal connection updates (potential for missed connections)
- Signal handler updates (potential for broken functionality)

### Mitigation Strategies
- Comprehensive testing after each phase
- Incremental implementation with rollback capability
- Thorough code review of signal connections
- Automated tests for signal flow

## Testing Strategy

### Unit Tests
- Test signal emission in each layer
- Test signal connection and disconnection
- Test signal cleanup
- Test signal naming conventions

### Integration Tests
- Test complete signal flow from user input to UI update
- Test signal flow during fitting operations
- Test signal flow during project lifecycle
- Test signal cleanup during object destruction

### Regression Tests
- Test all existing functionality
- Test fitting operations without visual flicker
- Test project loading and closing
- Test parameter changes and updates

## Future Considerations

### Signal Monitoring
- Add signal emission logging for debugging
- Add signal performance monitoring
- Add signal usage analytics

### Signal Validation
- Add signal parameter validation
- Add signal emission rate limiting
- Add signal error handling

### Signal Documentation
- Auto-generate signal documentation
- Create signal usage examples
- Add signal troubleshooting guide

## Conclusion

This proposal addresses critical signal architecture issues in Pylk that impact user experience, developer experience, and maintainability. The standardized approach will eliminate signal duplication, remove dead code, clarify responsibilities, and improve overall code quality.

The implementation is low-risk with clear phases and comprehensive testing. The benefits include improved maintainability, reduced bugs, better developer experience, and enhanced user experience.

**Recommendation**: Approve and implement this proposal to standardize Pylk's signal architecture and improve overall code quality.
