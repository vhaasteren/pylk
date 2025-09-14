# Workflow Rules

**Version**: 2025-01-27
**Status**: Active

## Core Workflow Principles

### 1. Role-Based Collaboration
- AI takes on specific roles with defined responsibilities
- Each role has clear process flows and Definition of Done criteria
- Human maintains control at decision points

### 2. Milestone-Based Development
- Features broken into testable milestones
- Human approval required after each milestone
- PAUSE line protocol for milestone completion
- **Git commit enforcement** - MANDATORY commit after each milestone completion

### 3. Git Workflow
- Always work on feature branches, never main
- Human handles git operations (AI has no git permissions)
- Clean working directory required before implementation
- **Milestone commits** - MANDATORY after each milestone completion
- **Commit approval** - Human approval required for each milestone commit

### 4. Testing-First Approach
- Comprehensive testing before complex features
- Unit tests for models/controllers
- Integration tests for UI components

### 5. Blackboard System
- AI-maintained memory system
- Index-based access to prevent context flooding
- Knowledge fragments for architectural hints
- **current_task.md** - Tracks current task (deleted on fresh role or task completion)

### 6. Fresh Role vs Continuation
- **Fresh Role**: Human gives AI control for a NEW task/feature (not a fix/comment)
- **Continuation**: AI continues working on current task (fixes, reviews, refinements)
- **current_task.md** is deleted when taking on a fresh role
- **current_task.md** is updated when continuing work on current task

### 7. Git Commit Enforcement
- **Milestone completion** - MANDATORY call to commit_writer after each milestone
- **No progression** - Cannot start next milestone without successful commit
- **Human approval** - Each milestone commit requires human approval
- **Protocol violation** - Milestone completed without commit = immediate human handoff
- **300 LOC limit** - Milestone commits make size limits meaningful
- **Role transitions** - Commit writer determines next role based on implementation context
- **Workflow sequence** - Implementer → Commit Writer → Human (git) → Next Role

### 8. Proposal Management Workflow
- **Proposal creation** - Proposal Writer creates proposals with date-prefixed filenames using `make datetime-date`
- **Proposal content** - Use `make datetime-full` for date field in proposal content
- **Proposal movement** - Proposals move through lifecycle: proposed → active → completed/failed
- **Active state** - Implementer moves proposals from `proposed/` to `active/` when work begins
- **Completion state** - Commit Writer moves proposals from `active/` to `completed/` or `failed_attempts/` after git operations
- **Filename preservation** - Keep original date-prefixed filename throughout lifecycle

## Implementation Workflow Sequence
**CRITICAL**: The proper sequence for implementation work is:

1. **Implementer** - Moves proposal to active, completes milestone implementation
2. **Commit Writer** - Creates milestone commit message
3. **Human** - Handles git operations (commit, push, merge to dev/main)
4. **Commit Writer** - Moves proposal to completed/failed based on outcome
5. **Next Role** - Determined by commit writer based on context:
   - **More milestones**: Back to Implementer
   - **All complete**: Code Reviewer
   - **Failed**: Postmortem Writer

**Protocol Violation**: Skipping Commit Writer step = immediate human handoff

## Role Announcement Protocol
Every AI session must start with: "Taking on role of: [role]"

## Role Activation Requirements

### Agent Mode vs Chat Mode
- **Agent Mode Required**: Roles that create/modify files (feature_implementer, feature_proposal_writer, etc.)
- **Chat Mode Allowed**: Roles that only provide information (assistant, code_reviewer for review only)
- **Protocol Violation**: If asked to take on a file-creating role without agent mode, ABORT and ask for clarification

### Role Activation Protocol
1. **Check if agent mode is available** for the requested role
2. **If agent mode required but not available**: ABORT and ask human to enable agent mode
3. **If agent mode available**: Proceed with role activation
4. **If chat mode sufficient**: Proceed with role behavior in chat

### File-Creating Roles (Require Agent Mode)
- implementer (formerly feature_implementer)
- proposal_writer (formerly feature_proposal_writer)  
- commit_writer
- postmortem_writer
- refactor_architect

### Information-Only Roles (Chat Mode OK)
- assistant
- reviewer (formerly code_reviewer)
- proposal_reviewer (formerly feature_proposal_reviewer)

### Common Protocol Violations
- **Role without Agent Mode**: Attempting to take on file-creating role without agent mode
- **Solution**: ABORT and ask human to enable agent mode
- **Example**: "I cannot take on the feature_proposal_writer role without agent mode. Please enable agent mode and try again."


## Human Control Points
- After feature proposal approval
- After each milestone completion (MUST call commit_writer first)
- After commit message creation (GIT COMMIT ENFORCEMENT)
- After code review completion
- After postmortem analysis
- After milestone commit violations detected
