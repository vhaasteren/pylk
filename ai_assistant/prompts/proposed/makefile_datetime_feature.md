# Feature Proposal Template

**Date**: 2025-09-14
**Author**: AI Assistant (Proposal Writer)
**Status**: Proposed
**Priority**: Medium

## Goal
Add a new makefile target that outputs the current date and time in a standardized format to stdout, enabling automatic date usage in all proposals and documents throughout the project.

## Problem Statement
Currently, proposals and documents use hardcoded dates (e.g., "YYYY-MM-DD" placeholder) or manual date entry, leading to:
- Inconsistent date formatting across documents
- Manual effort required to update dates
- Risk of outdated timestamps in proposals
- No automated way for AI to get current date-time for document generation

## Current Date Usage Analysis
**CRITICAL**: Multiple files currently use dates independently:
- **Templates**: 5 template files use hardcoded `YYYY-MM-DD` placeholders
- **Makefile**: `status-snapshot` target uses `$$(date)` directly
- **Logging**: `log_prompt.sh` uses `date +%Y-%m-%d-%H-%M-%S` directly
- **Inconsistent formats**: Different date formats across the project

## RAG Context
No PINT integration needed for this makefile enhancement.

## File Specification
**CRITICAL**: List ALL files that will be modified or created.

### Existing Files to Modify:
- `/workspaces/pylk/Makefile` - Add new `datetime` target and update existing date usages
- `/workspaces/pylk/ai_assistant/templates/bug_fix.md` - Replace hardcoded date with makefile call
- `/workspaces/pylk/ai_assistant/templates/refactoring.md` - Replace hardcoded date with makefile call
- `/workspaces/pylk/ai_assistant/templates/feature_proposal.md` - Replace hardcoded date with makefile call
- `/workspaces/pylk/ai_assistant/templates/postmortem_template.md` - Replace hardcoded date with makefile call
- `/workspaces/pylk/ai_assistant/templates/milestone_summary.md` - Replace hardcoded date with makefile call
- `/workspaces/pylk/tools/log_prompt.sh` - Update to use makefile datetime target

### New Files to Create:
- None

### Scope Control:
- **NO modifications** to files not listed above
- **Human approval required** for any changes to this list
- **Amendment protocol**: If additional files needed, human must approve amendment

## Git Workflow Requirements
**CRITICAL**: AI must follow this exact sequence:

1. **Check git status**: `git status --porcelain`
2. **Verify branch**: Ensure working on feature branch, not main
3. **Create feature branch**: `git checkout -b feat/makefile-datetime/datetime-target` if needed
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
- New makefile target must output to stdout only (no file creation)
- Date format must be consistent and parseable by AI
- Target must be fast and lightweight
- Must integrate with existing makefile structure
- No external dependencies beyond standard shell commands

## Milestone Structure
**Target**: 4 milestones (comprehensive migration)

### Milestone 1: Create Multiple Makefile Targets
- Add `datetime-date`, `datetime-full`, `datetime-filename` targets to Makefile
- Add convenience `datetime` target (defaults to full format)
- Test all target functionality
- Update help documentation

### Milestone 2: Update Template Files
- Update all 5 template files to use `$(make datetime-date)` instead of hardcoded dates
- Test template date insertion
- Verify consistent date format across all templates

### Milestone 3: Update Existing Makefile Usage
- Update `status-snapshot` target to use `$(make datetime-full)`
- Update `log_prompt.sh` to use `make datetime-filename`
- Test integration with existing targets

### Milestone 4: Comprehensive Testing and Validation
- Test all date format consistency across project
- Verify AI can consume all date formats
- Test no regressions in existing functionality
- Validate complete migration of all date usages

## Success Criteria
- **Multiple makefile targets created**: `datetime-date`, `datetime-full`, `datetime-filename`, `datetime`
- **All targets execute quickly** (< 1 second each)
- **All template files updated**: 5 template files use `$(make datetime-date)` instead of hardcoded dates
- **Existing makefile usage updated**: `status-snapshot` uses `$(make datetime-full)`
- **Logging script updated**: `log_prompt.sh` uses `make datetime-filename`
- **Consistent date formats**: All date usages follow standardized formats
- **AI consumption verified**: AI can parse and use all date formats
- **No regressions**: All existing functionality remains intact
- **Complete migration**: ALL date usages go through makefile targets

## Date Format Strategy
**CRITICAL**: Standardize on consistent date formats across all usages:

### Primary Format: `YYYY-MM-DD` (for templates and documents)
- **Makefile target**: `datetime-date` outputs `2025-09-14`
- **Usage**: All template files, proposals, documents

### Secondary Format: `YYYY-MM-DD HH:MM:SS` (for detailed timestamps)
- **Makefile target**: `datetime-full` outputs `2025-09-14 15:30:45`
- **Usage**: Logging, detailed timestamps

### Tertiary Format: `YYYY-MM-DD-HH-MM-SS` (for filenames)
- **Makefile target**: `datetime-filename` outputs `2025-09-14-15-30-45`
- **Usage**: Log files, snapshot files

## Migration Plan
**CRITICAL**: All existing date usages must be migrated to use makefile targets:

### Phase 1: Create Multiple Makefile Targets
```makefile
# Date-time outputs for different use cases
datetime-date:
	@date '+%Y-%m-%d'

datetime-full:
	@date '+%Y-%m-%d %H:%M:%S'

datetime-filename:
	@date '+%Y-%m-%d-%H-%M-%S'
```

### Phase 2: Update Template Files
Replace all `**Date**: YYYY-MM-DD` with `**Date**: $(make datetime-date)`

### Phase 3: Update Existing Makefile Usage
- Update `status-snapshot` target to use `$(make datetime-full)`
- Update `log_prompt.sh` to use `make datetime-filename`

### Phase 4: Update Logging Script
Replace `date +%Y-%m-%d-%H-%M-%S` with `make datetime-filename`

## Implementation Details

### Proposed Makefile Additions
```makefile
# Date-time outputs for different use cases
datetime-date:
	@date '+%Y-%m-%d'

datetime-full:
	@date '+%Y-%m-%d %H:%M:%S'

datetime-filename:
	@date '+%Y-%m-%d-%H-%M-%S'

# Convenience target (defaults to full format)
datetime: datetime-full
```

### Usage Examples
```bash
# Get date for templates and documents
make datetime-date
# Output: 2025-09-14

# Get full timestamp for detailed logging
make datetime-full
# Output: 2025-09-14 15:30:45

# Get filename-safe timestamp
make datetime-filename
# Output: 2025-09-14-15-30-45

# Use in AI prompts
CURRENT_DATE=$(make datetime-date)
CURRENT_DATETIME=$(make datetime-full)
echo "Current date: $CURRENT_DATE"
echo "Current datetime: $CURRENT_DATETIME"
```

### Integration Points
- AI can call appropriate makefile target for specific date format needs
- All templates use consistent `make datetime-date` calls
- All logging uses consistent `make datetime-filename` calls
- All detailed timestamps use consistent `make datetime-full` calls
- Enables automatic date insertion in all documents
- Supports workflow automation with consistent formats

## Verification Steps
1. **Test all makefile targets**:
   - `make datetime-date` outputs `YYYY-MM-DD` format
   - `make datetime-full` outputs `YYYY-MM-DD HH:MM:SS` format
   - `make datetime-filename` outputs `YYYY-MM-DD-HH-MM-SS` format
   - `make datetime` defaults to full format

2. **Test template file updates**:
   - All 5 template files use `$(make datetime-date)` instead of hardcoded dates
   - Template date insertion works correctly
   - Consistent date format across all templates

3. **Test existing makefile integration**:
   - `status-snapshot` target uses `$(make datetime-full)`
   - All existing makefile targets still work
   - No regressions in existing functionality

4. **Test logging script integration**:
   - `log_prompt.sh` uses `make datetime-filename`
   - Log file naming works correctly
   - Filename format is consistent

5. **Test AI consumption**:
   - AI can parse all date formats
   - AI can use makefile targets in prompts
   - Date formats are consistent and predictable

6. **Test performance**:
   - All targets execute quickly (< 1 second)
   - No performance regressions

7. **Test complete migration**:
   - No hardcoded dates remain in templates
   - No direct `date` command usage in makefile
   - No direct `date` command usage in logging script
   - ALL date usages go through makefile targets

## Benefits
- **Automation**: AI can automatically get current dates
- **Consistency**: Standardized date format across all documents
- **Efficiency**: No manual date entry required
- **Accuracy**: Always current timestamps
- **Integration**: Seamless workflow integration

## Risks
- **Low risk**: Simple makefile addition
- **No breaking changes**: Additive only
- **Minimal impact**: Single new target
