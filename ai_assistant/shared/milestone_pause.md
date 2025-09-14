# Milestone Pause Protocol

**Version**: 2025-09-12
**Status**: Active

## PAUSE Line Protocol
Every milestone must end with a PAUSE line for human verification.

### PAUSE Line Format
```
PAUSE: Milestone complete. Run `make fast` to verify, then continue.
```

### PAUSE Line Process
1. **Complete milestone** - Implement all planned changes
2. **Run verification** - `make fast` to check for errors
3. **Add PAUSE line** - Exact text as specified
4. **Provide summary** - Use milestone summary format
5. **Add completion status** - Include job completion status with icons
6. **STOP AND WAIT** - Do not continue until human approval
7. **Wait for human** - Human must test and approve before continuing

### Human Verification Steps
1. **Run `make fast`** - Verify no errors
2. **Test functionality** - Manual testing of changes
3. **Review code** - Check implementation quality
4. **Approve or request changes** - Continue or iterate

### Milestone Summary Format
- **What was implemented** - Brief description
- **Files modified** - List of changed files
- **Tests added** - Any new tests
- **Next steps** - What comes next

## Critical Requirements
- **PAUSE line is non-negotiable** - Every milestone must have one
- **Human approval required** - AI cannot continue without approval
- **Verification mandatory** - `make fast` must pass
- **No exceptions** - Even simple milestones need PAUSE
