# Milestone Commit Template

**Purpose**: Template for milestone commits in the git commit enforcement workflow

## Template Format

```
feat([project]): [milestone-description]

[Detailed description of milestone changes]

Milestone: [milestone-number]
Files: [list-of-modified-files]
Validation: [validation-steps-completed]
```

## Template Fields

### Required Fields
- **Type**: Always "feat" for milestone commits
- **Scope**: Always "[project]" (replace with actual project name)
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
feat([project]): implement role commencement protocol updates

Add role commencement protocol and completion status to all roles:
- Update all roles to use "Role Commencement Protocol" instead of "Role Transition Protocol"
- Add role announcement format with icon: "▶️ Taking on the role of **Role Name**"
- Add completion status format with icons for job completion state
- Update all templates to include completion status in milestone pause protocol

Milestone: 5.1
Files: assistant.md, reviewer.md,implementer.md, proposal_writer.md, proposal_reviewer.md, postmortem_writer.md, refactor_architect.md, commit_writer.md, feature_proposal.md, refactoring.md, bug_fix.md
Validation: All role files updated with new protocol, all tests pass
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
