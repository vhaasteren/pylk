# Feature Proposal Template

**Date**: $(make datetime-full)
**Author**: AI Assistant
**Status**: Proposed
**Priority**: High/Medium/Low

## Goal
[Clear, specific feature description]

## Problem Statement
[What problem does this solve?]

## Context
[External context if integration needed]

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

## Milestone Pause Protocol
**CRITICAL**: AI must follow this exact sequence:

1. **Complete milestone**: Implement all planned changes
2. **Run verification**: `make fast` to check for errors
3. **Add PAUSE line**: Exact text: "PAUSE: Milestone complete. Run `make fast` to verify, then continue."
4. **Provide summary**: Use milestone summary format
5. **Add completion status**:
   - ✅ Job completed in full, ready for human review
   - OR
   - ⏸️ PAUSE: Job completed partially, ready for human review
   - ▶️ NEXT: say 'continue' to let the [role name] continue the job to do [specific next task]
6. **STOP AND WAIT**: Do not continue until human approval
7. **Wait for human**: Human must test and approve before continuing

## Constraints
- Follow [architectural pattern] (separation of concerns)
- Include tests for all new functionality
- Use appropriate communication patterns for the framework
- Maximum 300 LOC per milestone
- End each milestone with PAUSE line

## Milestone Structure
- **Proposal Writer decides milestone count** based on feature complexity
- **Target**: 2-6 milestones per feature (flexible based on complexity)
- **LOC limit**: Maximum 300 LOC per milestone (hard constraint)
- **Focus**: Each milestone should be a logical, testable unit of work

## Success Criteria
- All tests pass (`make full`)
- Code follows project standards
- Feature works as expected
- No regressions introduced
