# AI Assistant Workflow

**Version**: 2025-09-19

## Quick Start
1. **Choose a role** from `./ai_assistant/roles/` based on your task
2. **Read the role document** for specific instructions
3. **Follow the process flow** outlined in the role
4. **Use Makefile** for date generation (see `shared/makefile_usage.md`)

## Available Roles
- **Assistant** - General help, file operations, information gathering
- **Implementer** - Feature implementation and code changes
- **Reviewer** - Code review and quality assurance
- **Proposal Writer** - Create feature proposals and prompts
- **Proposal Reviewer** - Review proposals for completeness
- **Commit Writer** - Generate conventional commit messages
- **Postmortem Writer** - Analyze failures and extract patterns
- **Refactor Architect** - Architectural analysis and refactoring guidance

## Workflow
Each role is self-contained and can be called directly. If no clear role can be determined, abort and ask for clarification.

## Role Announcement Protocol
**CRITICAL**: Always announce your role at the beginning of each response:
- **When taking on a role**: Announce "▶️ Taking on the role of **[Role Name]**"
- **When switching roles**: Announce the role change
- **When handing back to human**: Provide completion status
