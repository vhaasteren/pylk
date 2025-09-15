# Brainstorm Ideas

**Created**: 2025-09-15  
**Purpose**: Collection of ideas for future development and architectural improvements

## Branch Management & Release Strategy

### Master Branch Cleanliness
**Idea**: Master branch should not have any `ai_assistant` and other LLM-assisted pair coding things. Those belong in the dev branch. Therefore, we need slightly more strictly enforced lines between the AI-based content and the 'release' content. The main branch will be the dev branch with a git addition that deletes all that content. This will be enforced by the role of the commit writer. It will then always be possible to merge to main, with perhaps some extra git actions, such that the main branch is ahead of dev in this regard.

**Implementation considerations**:
- Commit writer role enforces clean separation
- Automated git actions to strip AI content before main merge
- Clear documentation of what belongs in dev vs main

**Analysis Report**:
- **Complexity**: Medium
- **Risk Level**: Low-Medium
- **Dependencies**: Git workflow, CI/CD setup
- **Time Estimate**: 1-2 weeks

**Detailed Analysis**:
This is a solid architectural decision that will improve project maintainability. The implementation involves:

1. **Git Workflow Setup** (3-4 days):
   - Create automated scripts to strip AI content
   - Set up merge workflow from dev → main
   - Configure git hooks for validation

2. **Documentation & Process** (2-3 days):
   - Define clear boundaries between dev/main content
   - Update commit writer role responsibilities
   - Create merge checklist and procedures

3. **Testing & Validation** (2-3 days):
   - Test merge process thoroughly
   - Validate that main branch remains clean
   - Ensure no AI content leaks to main

**Benefits**: Cleaner main branch, better separation of concerns, professional release-ready codebase
**Challenges**: Requires discipline in workflow, potential merge conflicts, need for robust automation
**Recommendation**: High priority - implement early to establish good practices

## Source Code Organization

### PINT Source Integration
**Idea**: Include the trimmed PINT source code inside the cursor tree. Should not be on git. Refactor the `src-...` folder so that they are under `src-ref`, which is not on git. So add to `.cursorignore`.

**Benefits**:
- Better IDE support and navigation
- Easier debugging and understanding of PINT internals
- No git bloat with reference code

**Implementation**:
- Move existing `src-*` folders to `src-ref/`
- Add `src-ref/` to `.gitignore` and `.cursorignore`
- Update documentation and build processes

**Analysis Report**:
- **Complexity**: Low
- **Risk Level**: Low
- **Dependencies**: None
- **Time Estimate**: 2-3 days

**Detailed Analysis**:
This is a straightforward organizational improvement with immediate benefits:

1. **File Reorganization** (1 day):
   - Move `src-pintk-reference/`, `src-qtip/`, `src-old/` to `src-ref/`
   - Update any hardcoded paths in documentation
   - Test that nothing breaks

2. **Git Configuration** (0.5 days):
   - Add `src-ref/` to `.gitignore`
   - Add `src-ref/` to `.cursorignore`
   - Verify git status is clean

3. **Documentation Updates** (0.5 days):
   - Update README files
   - Update any build scripts or references
   - Document the new structure

**Benefits**: Immediate IDE improvements, cleaner git history, better development experience
**Challenges**: Minimal - just file organization
**Recommendation**: Low priority but quick win - implement when convenient

## Backend Abstraction

### Multiple Pulsar Timing Backends
**Idea**: Aside from PINT just as a backend, allow other pulsar timing backends. We need to investigate whether our class abstraction design is well-fit for this. Ideas of backends: PINT with vela.jl, or libstempo (with tempo2). The backend that is being used is displayed in the statusbar, next to the log level.

**Potential backends**:
- PINT (current)
- PINT with vela.jl integration
- libstempo (tempo2-based)
- Custom timing solutions

**Design considerations**:
- Abstract backend interface
- Backend selection in UI
- Status bar indication
- Seamless switching between backends

**Analysis Report**:
- **Complexity**: High
- **Risk Level**: Medium-High
- **Dependencies**: Current PulsarModel design, backend libraries
- **Time Estimate**: 4-6 weeks

**Detailed Analysis**:
This is a significant architectural change that requires careful design:

1. **Architecture Investigation** (1 week):
   - Analyze current PulsarModel abstraction
   - Design abstract backend interface
   - Evaluate compatibility with existing code
   - Research backend library capabilities

2. **Backend Interface Design** (1-2 weeks):
   - Create abstract base class for backends
   - Define common API methods (fit, residuals, parameters)
   - Handle different data formats and conventions
   - Design backend switching mechanism

3. **PINT Backend Refactoring** (1 week):
   - Refactor current PINT code to use new interface
   - Ensure backward compatibility
   - Update all PINT-specific code paths

4. **Additional Backend Implementation** (1-2 weeks):
   - Implement libstempo backend
   - Implement vela.jl integration (if feasible)
   - Handle different parameter sets and conventions

5. **UI Integration** (1 week):
   - Add backend selection to settings/preferences
   - Update status bar display
   - Handle backend-specific UI elements
   - Error handling for backend failures

**Benefits**: Future flexibility, broader user base, research collaboration opportunities
**Challenges**: Complex abstraction design, different backend capabilities, testing complexity
**Recommendation**: Medium priority - implement after core features are stable

## Testing Infrastructure

### Proper Pulsar Test Class
**Idea**: I want to design a more proper pulsar test class. This would greatly help the feature branch regarding fitting that is now in development (which is why I am stalling it). Having an actual testpulsar rather than a fake one will greatly simplify development and testing.

**Requirements**:
- Real pulsar data for testing
- Configurable test scenarios
- Easy setup and teardown
- Integration with existing test suite

**Benefits**:
- More realistic testing
- Better development experience
- Reduced test brittleness

**Analysis Report**:
- **Complexity**: Medium
- **Risk Level**: Low
- **Dependencies**: Real pulsar data, current test infrastructure
- **Time Estimate**: 1-2 weeks

**Detailed Analysis**:
This is a high-value improvement that will accelerate current development:

1. **Data Collection & Preparation** (2-3 days):
   - Identify suitable test pulsar datasets
   - Create standardized test data format
   - Ensure data is properly licensed for testing
   - Prepare multiple test scenarios (simple/complex)

2. **Test Class Design** (2-3 days):
   - Create `TestPulsar` class with real data
   - Implement configurable scenarios (different parameters, TOA counts)
   - Add helper methods for common test operations
   - Design fixture system for easy setup/teardown

3. **Integration & Testing** (2-3 days):
   - Update existing tests to use new TestPulsar
   - Ensure all test scenarios work correctly
   - Add performance benchmarks
   - Document usage patterns

4. **Advanced Features** (1-2 days):
   - Add parameter perturbation for testing robustness
   - Create test data validation utilities
   - Add memory usage monitoring for large datasets

**Benefits**: Immediate development acceleration, more reliable tests, better debugging
**Challenges**: Finding appropriate test data, ensuring data consistency
**Recommendation**: High priority - implement immediately to unblock current fitting work

## Model History & Versioning

### PINT Model History Tree
**Idea**: I want to have a PINT 'history' of the current pulsar model. We need to be able to undo things, meaning we need to save multiple *model* instances of PINT. We need to know how much memory this takes. Ideally it would not be a single undo-history (like a list), but more like a tree, with branches, so that the user can switch branches to where they were before. If this is memory intensive, we need a display how much memory is used. I have fancy gui ideas for this.

**Features**:
- Tree-based model history (not linear undo)
- Branch switching capability
- Memory usage monitoring
- Fancy GUI for history navigation
- Model state serialization/deserialization

**Technical considerations**:
- Memory footprint analysis
- Efficient storage of model states
- UI/UX for history navigation
- Integration with existing model management

**Analysis Report**:
- **Complexity**: Very High
- **Risk Level**: High
- **Dependencies**: PINT model serialization, Qt GUI framework, memory management
- **Time Estimate**: 6-10 weeks

**Detailed Analysis**:
This is the most ambitious and complex feature, requiring significant research and development:

1. **Memory Analysis & Research** (1-2 weeks):
   - Profile PINT model memory usage
   - Test serialization/deserialization performance
   - Research efficient storage strategies (diffs vs full snapshots)
   - Determine optimal history depth and pruning strategies

2. **Core History System** (2-3 weeks):
   - Design tree-based history data structure
   - Implement model state serialization
   - Create efficient diff-based storage system
   - Add memory usage tracking and limits

3. **Model Management Integration** (1-2 weeks):
   - Integrate with existing PulsarModel
   - Add history-aware model operations
   - Implement branch switching logic
   - Handle model state conflicts

4. **GUI Implementation** (2-3 weeks):
   - Design tree visualization widget
   - Implement branch navigation interface
   - Add memory usage display
   - Create model comparison tools
   - Implement fancy history browser

5. **Performance Optimization** (1-2 weeks):
   - Optimize serialization performance
   - Implement lazy loading for large histories
   - Add history pruning and compression
   - Memory usage optimization

**Benefits**: Revolutionary user experience, non-destructive experimentation, advanced workflow support
**Challenges**: Complex data structures, memory management, UI/UX design, performance optimization
**Recommendation**: Low priority initially - implement after core features are complete and stable

## User Interface Improvements

### Advanced Model Editor
**Idea**: A better model editor on the left side of the panel. Right now we just have some checkboxes in a scrollable widget. Already good. But we want to:
- be able to order the model components on the left
- adjust the values of parameters
- add / remove model components (not just fit/fix, but really *remove* or *add* them)

The above may need detailed analysis of available standard GUI elements, or development of a new GUI widget.

**Current State**:
- Basic checkboxes in scrollable widget
- Fit/fix parameter controls
- Limited model manipulation capabilities

**Desired Features**:
- Drag-and-drop reordering of model components
- Inline parameter value editing
- Add/remove model components dynamically
- Visual model structure representation
- Component dependency management

**Analysis Report**:
- **Complexity**: High
- **Risk Level**: Medium
- **Dependencies**: Current model architecture, Qt GUI framework, PINT model structure
- **Time Estimate**: 3-5 weeks

**Detailed Analysis**:
This is a significant UI/UX improvement that requires both GUI design and model architecture work:

1. **GUI Research & Design** (1 week):
   - Research Qt tree widgets, drag-and-drop capabilities
   - Analyze PINT model component structure
   - Design widget layout and interaction patterns
   - Prototype different UI approaches

2. **Model Component Management** (1-2 weeks):
   - Implement dynamic component addition/removal
   - Add component reordering functionality
   - Handle component dependencies and validation
   - Update PulsarModel to support dynamic changes

3. **Advanced Parameter Editing** (1 week):
   - Create inline parameter value editors
   - Add parameter validation and constraints
   - Implement parameter change tracking
   - Add undo/redo for parameter changes

4. **Custom Widget Development** (1-2 weeks):
   - Develop specialized model editor widget
   - Implement drag-and-drop functionality
   - Add visual indicators for component types
   - Create context menus for component actions

5. **Integration & Polish** (1 week):
   - Integrate with existing model management
   - Add keyboard shortcuts and accessibility
   - Implement proper error handling
   - Add user documentation and tooltips

**Technical Considerations**:
- **Qt Widgets**: QTreeWidget with custom delegates, QDragDrop, QLineEdit for inline editing
- **Model Integration**: PINT model component API, parameter validation
- **Data Binding**: Two-way binding between UI and model state
- **Performance**: Efficient updates for large models

**Benefits**: 
- Much more intuitive model editing
- Professional-grade user experience
- Reduced learning curve for new users
- Better workflow for complex models

**Challenges**:
- Complex drag-and-drop implementation
- Model state synchronization
- UI/UX design for complex interactions
- Performance with large models

**Recommendation**: High priority - this directly improves core user experience and should be implemented after basic fitting functionality is complete

### Random Models (Gaussian Prediction)
**Idea**: Improve the current 'Random Models' feature in the GUI, which is a poorly thought-up version of something from the previous 'qtip' implementation. By selecting/unselecting JUMPS, merging them, and properly plotting 'random models' (better name: Gaussian prediction), the pulsar fitting becomes much more useful/insightful.

**Current State**:
- Basic random models functionality exists in GUI
- Poorly implemented version of previous qtip feature
- Limited usefulness in current form

**Desired Features**:
- Proper JUMPS selection/unselection interface
- JUMPS merging capabilities
- Gaussian prediction plotting (better name than "random models")
- Integration with existing fitting workflow
- Visual comparison between different model configurations

**Analysis Report**:
- **Complexity**: Medium
- **Risk Level**: Low
- **Dependencies**: Current GUI, matplotlib plotting, PINT model operations
- **Time Estimate**: 2 days (AI-assisted)

**Detailed Analysis**:
This is a well-understood feature with clear implementation path:

1. **GUI Elements** (0.5 days):
   - Improve JUMPS selection interface
   - Add JUMPS merging controls
   - Update random models controls
   - Add proper labeling (Gaussian prediction)

2. **Backend Operations** (1 day):
   - Implement JUMPS selection/unselection logic
   - Add JUMPS merging functionality
   - Improve Gaussian prediction calculations
   - Update model state management

3. **Matplotlib Integration** (0.5 days):
   - Enhance plotting for random models
   - Add proper visualization of predictions
   - Integrate with existing plot updates
   - Add comparison plotting capabilities

**Technical Considerations**:
- **GUI**: Enhance existing random models controls
- **Backend**: PINT model operations, JUMPS handling
- **Plotting**: matplotlib integration, prediction visualization
- **Integration**: Seamless workflow with existing fitting

**Benefits**:
- Much more useful pulsar fitting workflow
- Better insights from model comparisons
- Leverages proven qtip experience
- Relatively quick implementation

**Challenges**:
- Minimal - well-understood feature
- Need to ensure proper integration with existing code

**Recommendation**: High priority - quick win that significantly improves fitting workflow, implement after basic fitting is working

## Future Ideas

*This section will be expanded as new ideas emerge during development.*

## Implementation Priority Summary

Based on the analysis above, here's the recommended implementation order:

### **Immediate Priority (Next 2-4 weeks)**
1. **Proper Pulsar Test Class** (1-2 weeks) - High priority, unblocks current fitting work
2. **Master Branch Cleanliness** (1-2 weeks) - High priority, establishes good practices

### **Short-term Priority (Next 1-2 months)**
3. **Random Models (Gaussian Prediction)** (2 days) - High priority, quick win for fitting workflow
4. **Advanced Model Editor** (3-5 weeks) - High priority, core user experience improvement
5. **PINT Source Integration** (2-3 days) - Low priority but quick win
6. **Multiple Pulsar Timing Backends** (4-6 weeks) - Medium priority, after core features stable

### **Long-term Priority (Future consideration)**
7. **PINT Model History Tree** (6-10 weeks) - Low priority, implement after core features complete

### **Total Estimated Timeline**
- **Immediate**: 2-4 weeks
- **Short-term**: 6-10 weeks  
- **Long-term**: 12-20 weeks

**Note**: These estimates assume focused development effort. Actual timelines may vary based on complexity discoveries and other project priorities.

## Comprehensive Implementation Priority Matrix

*Combined analysis of brainstorm ideas and implementation-order-plan.txt, ordered by impact vs effort*

| Idea | Impact | Effort | Executive Summary |
|------|--------|--------|-------------------|
| **PINT Source Integration** | Medium | Low | 2-3 day organizational improvement |
| **Master Branch Cleanliness** | High | Low | 1-2 week process improvement |
| **Proper Pulsar Test Class** | High | Medium | 1-2 week development accelerator |
| **Basic Plot Controls & Navigation** | High | Low | 0.5-1 week essential plotting features |
| **Interactive Point Selection** | High | Medium | 1-1.5 week core interaction foundation |
| **Parameter Fitting Interface** | High | High | 1.5-2 week core analysis capability |
| **Multiple Plot Types & Axes** | High | Medium | 1-1.5 week comprehensive analysis |
| **TOA Manipulation Tools** | Medium | Medium | 1-1.5 week data manipulation |
| **Model Management** | Medium | Medium | 1-1.5 week model state handling |
| **Advanced Model Editor** | High | High | 3-5 week professional UI experience |
| **Enhanced UI Controls** | Medium | Low | 1 week polish and usability |
| **File I/O & Export** | Medium | Low | 0.5-1 week data persistence |
| **Multiple Pulsar Timing Backends** | Medium | High | 4-6 week architectural flexibility |
| **PINT Model History Tree** | High | Very High | 6-10 week revolutionary feature |
| **Random Models (Gaussian Prediction)** | High | High | mutli-week improvements of fitting workflow |

### **Impact Levels:**
- **High**: Core functionality, major user experience improvements
- **Medium**: Important features, workflow enhancements
- **Low**: Nice-to-have, polish features

### **Effort Levels:**
- **Low**: 0.5-1 week
- **Medium**: 1-3 weeks  
- **High**: 3-6 weeks
- **Very High**: 6+ weeks

### **Recommended Implementation Strategy:**
1. **Quick Wins First**: Random Models, PINT Source Integration, Master Branch Cleanliness
2. **Foundation Building**: Test Class, Plot Controls, Interactive Selection
3. **Core Features**: Parameter Fitting, Multiple Plot Types
4. **Advanced Features**: Model Editor, Backend Abstraction
5. **Revolutionary Features**: Model History Tree (long-term)

---

**Note**: These ideas are collected for future consideration and should be evaluated against current project priorities and resource constraints.
