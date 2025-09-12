# Feature Proposal Template

**Date**: YYYY-MM-DD
**Author**: AI Assistant
**Status**: Proposed
**Priority**: High/Medium/Low

## Goal
[Clear, specific feature description]

## Problem Statement
[What problem does this solve?]

## RAG Context
[Output from make rag-dump if PINT integration needed]

## File Specification
**CRITICAL**: List ALL files that will be modified or created.

### Existing Files to Modify:
- [List exact paths of existing files to modify]

### New Files to Create:
- [List exact paths of new files to create with directory structure]

### Scope Control:
- **NO modifications** to files not listed above
- **Human approval required** for any changes to this list
- **Amendment protocol**: If additional files needed, human must approve amendment

## Git Workflow Requirements
**CRITICAL**: AI must follow this exact sequence:

1. **Check git status**: `git status --porcelain`
2. **Verify branch**: Ensure working on feature branch, not main
3. **Create feature branch**: `git checkout -b feat/<name>/<slug>` if needed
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
- **Milestone 1.1**: After file modification - `validate_scope_compliance`
- **Milestone 1.2**: Before test creation - `check_test_requirements`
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

## Milestone Structure
- **Prompt Engineer decides milestone count** based on feature complexity
- **Target**: 2-6 milestones per feature (flexible based on complexity)
- **LOC limit**: Maximum 300 LOC per milestone (hard constraint)
- **Focus**: Each milestone should be a logical, testable unit of work

## Success Criteria
- All tests pass (`make full`)
- Code follows project standards
- Feature works as expected
- No regressions introduced
