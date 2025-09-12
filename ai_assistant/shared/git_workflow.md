# Git Workflow

**Version**: 2025-09-12
**Status**: Active

## Git Permissions
- **AI**: Can execute git commands - human approval required via Cursor/UI
- **Human**: Reviews and approves all git operations (commits, branches, merges)

## Branch Strategy
- **Main branch**: `main` - production ready code
- **Development branch**: `dev` - integration branch
- **Feature branches**: `feat/<name>/<slug>` - feature development
- **Bug fix branches**: `fix/<name>/<slug>` - bug fixes

## Feature Development Process
1. **AI creates feature branch** from main (with human approval)
2. **AI implements on feature branch** (with human approval for commits)
3. **Human reviews and approves** changes
4. **Human merges** to dev/main when ready

## Pre-Implementation Checks
- **Clean working directory** required
- **No uncommitted changes** allowed
- **AI creates feature branch** if needed (with human approval)

## Commit Message Format
- **Type**: feat, fix, chore, docs, style, refactor, test, build
- **Scope**: pylk (always)
- **Description**: Brief description of changes
- **Body**: Detailed explanation if needed

## AI Git Workflow
- **Check git status** before any file modifications
- **Call workflow manager** - Validate git workflow compliance
- **Create feature branch** if needed (with human approval)
- **Execute git commands** - human approval required via Cursor/UI
- **File modifications** - use tools to modify files directly
- **Commit changes** - with human approval for each commit
- **Workflow manager validation** - Ensure all git operations follow workflow rules
