# Refactoring Template

**Date**: $(make datetime-date)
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

## Success Criteria
- Code is cleaner and more maintainable
- All existing tests continue to pass
- No new bugs introduced
- Performance maintained or improved
