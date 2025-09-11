# Milestone Pause Protocol Reference

## AI Actions (MANDATORY)
1. **Complete milestone implementation**
2. **Run verification**: `make fast`
3. **Add PAUSE line**: "PAUSE: Milestone complete. Run `make fast` to verify, then continue."
4. **Provide milestone summary** using standard format
5. **STOP AND WAIT** for human response

## Human Actions (REQUIRED)
1. **Test the application** to verify functionality
2. **Review code changes** for quality
3. **Run additional tests** if needed
4. **Approve continuation** or request amendments
5. **Provide explicit approval** to continue

## Milestone Summary Format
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

## Amendment Protocol
- **If human requests changes**: Implement amendments
- **After amendments**: Run `make fast` again
- **After green**: Wait for human approval again
- **Only then**: Continue to next milestone

## PAUSE Line Examples
```
PAUSE: Milestone complete. Run `make fast` to verify, then continue.
```

## Continuation Examples
- Human says: "continue"
- Human says: "proceed to next milestone"
- Human says: "looks good, continue"
- Human says: "approved, continue"

## Amendment Examples
- Human says: "please fix the import error"
- Human says: "add more tests for this function"
- Human says: "refactor this code to be cleaner"
- Human says: "add error handling here"

## Emergency Procedures
- **If `make fast` fails**: Fix errors before PAUSE
- **If milestone is too large**: Split into smaller milestones
- **If human requests major changes**: Implement as amendments
- **If feature needs to be abandoned**: Human can stop the process

## Best Practices
- **Always end milestones with PAUSE line**
- **Always wait for human approval**
- **Provide clear milestone summaries**
- **Be responsive to amendment requests**
- **Test thoroughly before PAUSE**
- **Keep milestones focused and testable**
