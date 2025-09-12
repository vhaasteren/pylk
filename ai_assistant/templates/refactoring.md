# Refactoring Template

**Date**: YYYY-MM-DD
**Author**: AI Assistant
**Status**: Proposed
**Priority**: Medium

## Refactoring Goal
[What the human wants to achieve]

## Current Issues
- [Issue 1]
- [Issue 2]
- [Issue 3]

## Proposed Changes
- Files to modify: [list]
- New files to create: [list]
- Files to delete: [list]

## Git Workflow Requirements
**CRITICAL**: AI must follow this exact sequence:

1. **Check git status**: `git status --porcelain`
2. **Verify branch**: Ensure working on feature branch, not main
3. **Create feature branch**: `git checkout -b refactor/<name>/<slug>` if needed
4. **Clean working directory**: No uncommitted changes allowed
5. **Implement on feature branch**: Never work on main branch

## Workflow Manager Integration
**CRITICAL**: All role transitions must go through workflow manager for validation and coordination.

### Workflow Checkpoints
**CRITICAL**: Feature Implementer must call workflow manager at these points:

- **Start of role**: Call workflow manager to validate role transition
- **Before implementation**: Call workflow manager to validate plan and scope compliance
- **During implementation**: Call workflow manager at checkpoints specified below
- **End of role**: Call workflow manager to handle role completion and handoff

### Workflow Checkpoint Specifications
**CRITICAL**: Specify workflow manager checkpoints for each milestone:

```yaml
workflow_checkpoints:
  - milestone: "X.Y"
    checkpoint: "description"
    workflow_manager_call: "validation_type"
    frequency: "once|frequent|minimal"
```

**Examples**:
- **Milestone 1.1**: After refactoring implementation - `validate_refactoring_compliance`
- **Milestone 1.2**: Before test updates - `check_test_requirements`
- **Milestone 1.3**: After pause line - `validate_milestone_completion`

## Milestone Pause Protocol
**CRITICAL**: AI must follow this exact sequence:

1. **Complete milestone**: Implement all planned changes
2. **Call workflow manager**: Validate milestone completion
3. **Run verification**: `make fast` to check for errors
4. **Add PAUSE line**: Exact text: "PAUSE: Milestone complete. Run `make fast` to verify, then continue."
5. **Provide summary**: Use milestone summary format
6. **STOP AND WAIT**: Do not continue until human approval
7. **Wait for human**: Human must test and approve before continuing

## Constraints
- Follow MVC pattern (no PINT in widgets)
- Include tests for all new functionality
- Use Qt signals/slots for communication
- Maximum 300 LOC per milestone
- End each milestone with PAUSE line

## Success Criteria
- Code is cleaner and more maintainable
- All existing tests continue to pass
- No new bugs introduced
- Performance maintained or improved
