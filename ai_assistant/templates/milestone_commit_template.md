# Milestone Commit Template

**Purpose**: Template for milestone commits in the git commit enforcement workflow

## Template Format

```
feat(pylk): [milestone-description]

[Detailed description of milestone changes]

Milestone: [milestone-number]
Files: [list-of-modified-files]
Validation: [validation-steps-completed]
```

## Template Fields

### Required Fields
- **Type**: Always "feat" for milestone commits
- **Scope**: Always "pylk"
- **Description**: Clear, concise milestone description
- **Body**: Detailed explanation of changes made
- **Milestone**: Milestone number (e.g., "1.1", "2.3")
- **Files**: Comma-separated list of modified files
- **Validation**: List of validation steps completed

### Optional Fields
- **Testing**: Notes about testing performed (if relevant)
- **Breaking Changes**: Any breaking changes (if applicable)
- **Dependencies**: Any new dependencies (if applicable)

## Example Usage

```
feat(pylk): implement workflow manager git commit enforcement

Add git commit enforcement rules to workflow manager role:
- Update automatic transition rules to include commit_writer calls
- Add git commit enforcement validation checkpoints
- Implement protocol violation detection for milestone commits
- Update human handoff conditions for commit approval

Milestone: 1.1
Files: workflow_manager.md, current_workflow.md
Validation: Workflow manager protocol updates implemented successfully
```

## Guidelines

### Description Writing
- Use imperative mood ("implement", "add", "update")
- Keep under 50 characters for the subject line
- Be specific about what was implemented

### Body Writing
- Use bullet points for multiple changes
- Explain the "what" and "why" of changes
- Include any important implementation details

### Validation Notes
- List specific validation steps completed
- Include any testing performed
- Note any manual verification required

### File Lists
- Use relative paths from project root
- Separate multiple files with commas
- Include both modified and created files

## Quality Checklist

- [ ] Subject line under 50 characters
- [ ] Imperative mood used
- [ ] All required fields included
- [ ] Files list is complete and accurate
- [ ] Validation steps are specific
- [ ] Body explains changes clearly
- [ ] No typos or grammatical errors
