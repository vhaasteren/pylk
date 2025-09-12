# Mock Pulsar Workflow Fix - Feature Implementer Prompt

## Goal
Fix the Mock Pulsar Testing System implementation by applying proper git workflow and milestone pause protocol. The feature is functionally complete but was implemented with protocol violations.

## Context
The Mock Pulsar Testing System was successfully implemented but violated two critical protocols:
1. **Git Branch Management**: Worked directly on current branch instead of creating feature branch
2. **Milestone Pause Protocol**: Implemented entire feature without pausing between milestones

## Current Status
- ✅ Mock classes implemented and working
- ✅ Command line integration complete
- ✅ Core model integration complete
- ✅ GUI integration complete
- ✅ All tests passing
- ❌ **Protocol violations**: Git workflow and milestone pauses

## Required Actions

### Phase 1: Git Workflow Fix
1. **Check current git status**: `git status --porcelain`
2. **Create proper feature branch**: `git checkout -b feat/mock-pulsar-testing/mock-data`
3. **Move current changes** to feature branch
4. **Commit changes** with proper conventional commit message

### Phase 2: Milestone Restructuring
Break down the current implementation into proper milestones:

#### Milestone 1: Mock Classes and Data Generation
- **Files**: `pylk/core/mocks/` directory and all mock classes
- **LOC**: ~200 (within 300 limit)
- **Deliverable**: Working mock classes with unit tests
- **PAUSE**: After completion, wait for human approval

#### Milestone 2: Command Line Integration
- **Files**: `pylk/app.py`, `pylk/gui/factory.py`
- **LOC**: ~50 (within 300 limit)
- **Deliverable**: `--testpulsar` flag working
- **PAUSE**: After completion, wait for human approval

#### Milestone 3: Core Model Integration
- **Files**: `pylk/core/models/pulsar.py`, `pylk/core/controllers/project.py`
- **LOC**: ~100 (within 300 limit)
- **Deliverable**: Mock data loading through controller
- **PAUSE**: After completion, wait for human approval

#### Milestone 4: GUI Integration
- **Files**: `pylk/gui/qt/adapters/project_controller_adapter.py`, `pylk/gui/qt/widgets/main_window.py`
- **LOC**: ~100 (within 300 limit)
- **Deliverable**: Mock project loading and purging in GUI
- **PAUSE**: After completion, wait for human approval

#### Milestone 5: Testing and Validation
- **Files**: Test files and validation
- **LOC**: ~50 (within 300 limit)
- **Deliverable**: Complete testing and validation
- **PAUSE**: After completion, wait for human approval

## Git Workflow Requirements
**CRITICAL**: AI must follow this exact sequence:

1. **Check git status**: `git status --porcelain`
2. **Verify current branch**: `git branch --show-current`
3. **Create feature branch**: `git checkout -b feat/mock-pulsar-testing/mock-data`
4. **Ensure clean working directory**: No uncommitted changes allowed
5. **Implement on feature branch**: Never work on main branch

## Milestone Pause Protocol
**CRITICAL**: AI must follow this exact sequence:

1. **Complete milestone**: Implement all planned changes
2. **Run verification**: `make fast` to check for errors
3. **Add PAUSE line**: Exact text: "PAUSE: Milestone complete. Run `make fast` to verify, then continue."
4. **Provide milestone summary** using standard format
5. **STOP AND WAIT**: Do not continue until human approval

## Milestone Summary Format
**AI must provide this summary after each PAUSE:**
```markdown
## Milestone X Complete

### What Was Implemented
- [List of specific changes made]
- [Files created/modified]
- [Key functionality added]

### Verification Status
- [ ] `make fast` passes
- [ ] Code compiles without errors
- [ ] Basic functionality works
- [ ] No obvious bugs introduced

### Next Steps
- [Brief description of next milestone]
- [Expected deliverables]

### Human Action Required
- [ ] Test the application
- [ ] Review code changes
- [ ] Approve continuation or request amendments
```

## Constraints
- Follow MVC pattern (no PINT in widgets)
- Include tests for all new functionality
- Use Qt signals/slots for communication
- Maximum 300 LOC per milestone
- End each milestone with PAUSE line

## Success Criteria
- All tests pass (`make full`)
- Code follows project standards
- Feature works as expected
- No regressions introduced
- **Proper git workflow followed**
- **Proper milestone pauses implemented**

## Human Approval Required
- **Before starting**: Human must approve this approach
- **After each milestone**: Human must test and approve continuation
- **For amendments**: Human can request changes between milestones
- **For completion**: Human must approve final implementation

## Notes
- The feature is functionally complete, so this is primarily a workflow fix
- Focus on proper git branch management and milestone structure
- Maintain all existing functionality while improving process
- Use this as a learning exercise for proper workflow enforcement
