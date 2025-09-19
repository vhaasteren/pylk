# Workflow Cleanup and Simplification Proposal

**Date**: 2025-09-19 14:30:45
**Author**: AI Assistant (Proposal Writer)
**Status**: Proposed
**Priority**: High

## Goal
Streamline and simplify the AI assistant workflow documents in `./ai_assistant/` by adopting the improvements demonstrated in `./clean_workflow/ai/`, removing duplications, and creating a more maintainable structure.

## Problem Statement
The current `./ai_assistant/` directory contains significant duplication, project-specific content mixed with generic workflow rules, and overly complex role definitions that burden AI context. The `./clean_workflow/ai/` directory demonstrates a cleaner, more maintainable approach that should be adopted.

## Context
After analyzing both directories, the clean_workflow version shows several key improvements:
- Consolidated common sections into shared documents
- Removed project-specific content (Pylk, PINT, RAG references)
- Simplified role definitions with better structure
- Added useful utilities (Makefile integration, common sections)
- Reduced duplication across role files

## File Specification

### Existing Files to Modify:
- `./ai_assistant/README.md` - Update to match clean_workflow structure
- `./ai_assistant/roles/assistant.md` - Simplify and remove duplications
- `./ai_assistant/roles/proposal_writer.md` - Streamline and remove Pylk-specific content
- `./ai_assistant/roles/implementer.md` - Simplify and remove duplications
- `./ai_assistant/roles/reviewer.md` - Update to match clean_workflow structure
- `./ai_assistant/roles/commit_writer.md` - Update to match clean_workflow structure
- `./ai_assistant/roles/postmortem_writer.md` - Update to match clean_workflow structure
- `./ai_assistant/roles/proposal_reviewer.md` - Update to match clean_workflow structure
- `./ai_assistant/roles/refactor_architect.md` - Update to match clean_workflow structure
- `./ai_assistant/shared/workflow_rules.md` - Update version and remove duplications
- `./ai_assistant/shared/project_context.md` - Keep Pylk-specific content but use template structure
- `./ai_assistant/templates/feature_proposal.md` - Remove Pylk-specific content, use generic template
- `./ai_assistant/templates/bug_fix.md` - Update to match clean_workflow structure
- `./ai_assistant/templates/milestone_commit_template.md` - Update to match clean_workflow structure
- `./ai_assistant/templates/milestone_summary.md` - Update to match clean_workflow structure
- `./ai_assistant/templates/postmortem_template.md` - Update to match clean_workflow structure
- `./ai_assistant/templates/refactoring.md` - Update to match clean_workflow structure

### New Files to Create:
- `./ai_assistant/shared/common_sections.md` - Extract common role sections
- `./ai_assistant/shared/makefile_usage.md` - Add Makefile integration guide

### Files to Keep Unchanged:
- `./ai_assistant/blackboard/` - Keep existing blackboard system
- `./ai_assistant/prompts/` - Keep existing prompts structure
- `./ai_assistant/bug_reports/` - Keep existing bug reports
- `./ai_assistant/current_task.md` - Keep existing current task system

## Git Workflow Requirements
**CRITICAL**: AI must follow this exact sequence:

1. **Check git status**: `git status --porcelain`
2. **Verify branch**: Ensure working on feature branch, not main
3. **Create feature branch**: `git checkout -b feat/workflow-cleanup/simplification` if needed
4. **Clean working directory**: No uncommitted changes allowed
5. **Implement on feature branch**: Never work on main branch

## Milestone Structure
- **Milestone 1**: Create new shared documents (common_sections.md, makefile_usage.md)
- **Milestone 2**: Update role files to use common sections and remove duplications
- **Milestone 3**: Update shared documents (workflow_rules.md, project_context.md)
- **Milestone 4**: Update template files to remove project-specific content
- **Milestone 5**: Update README.md and finalize structure

## Constraints
- Preserve all Pylk-specific content in project_context.md
- Maintain existing blackboard and prompts structure
- Keep all existing functionality while reducing duplication
- Use generic placeholders where appropriate
- Follow clean_workflow patterns for consistency

## Success Criteria
- All role files use common_sections.md for shared content
- No duplication of role commencement protocols, definition of done, etc.
- Project-specific content properly isolated in project_context.md
- Makefile integration properly documented
- All tests pass (`make full`)
- Workflow remains fully functional
- Reduced context burden for AI assistants

## Key Improvements to Implement

### 1. Common Sections Consolidation
- Extract repeated content (role commencement, definition of done, blackboard updates) into `shared/common_sections.md`
- Reference common sections in all role files instead of duplicating content
- Reduce role file size by ~40% through consolidation

### 2. Project Context Separation
- Keep Pylk-specific content in `project_context.md` but use template structure
- Remove Pylk references from role files and templates
- Make roles more generic and reusable

### 3. Makefile Integration
- Add `shared/makefile_usage.md` for date generation utilities
- Update all date references to use Makefile commands
- Standardize timestamp generation across all documents

### 4. Template Simplification
- Remove Pylk-specific content from templates
- Use generic placeholders for framework/technology stack
- Maintain functionality while improving reusability

### 5. Role Definition Streamlining
- Remove verbose explanations and focus on essential information
- Use consistent structure across all role files
- Reduce cognitive load for AI assistants

## Datetime Usage Standards
- **Filenames**: Always use `make datetime-date` (YYYY-MM-DD format only)
- **Content timestamps**: Use `make datetime-full` (YYYY-MM-DD HH:MM:SS format)
- **Templates**: Update to use Makefile commands instead of hardcoded dates
- **Role files**: Reference `shared/makefile_usage.md` for datetime guidance

## Implementation Notes

### Preserved Pylk-Specific Content
- MVC architecture patterns
- PyQt6 framework references
- PINT integration requirements
- Qt signals/slots communication
- Project-specific file paths and structure

### Generic Improvements
- Common role sections
- Makefile integration
- Template structure
- Workflow rules organization
- Reduced duplication

### Quality Assurance
- All existing functionality preserved
- No breaking changes to workflow
- Improved maintainability
- Reduced context burden
- Better separation of concerns

## Risk Assessment
- **Low Risk**: Changes are primarily organizational and don't affect core functionality
- **Mitigation**: Preserve all Pylk-specific content in appropriate locations
- **Testing**: Verify all role files work correctly after updates
- **Rollback**: Keep original files as backup during implementation

## Next Steps
1. Create feature branch for workflow cleanup
2. Implement common sections consolidation
3. Update role files to use shared content
4. Update shared documents and templates
5. Test all role functionality
6. Merge changes after human approval
