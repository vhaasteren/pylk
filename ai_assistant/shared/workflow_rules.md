# Workflow Rules

**Version**: 2025-09-12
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

### 3. Git Workflow
- Always work on feature branches, never main
- Human handles git operations (AI has no git permissions)
- Clean working directory required before implementation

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

## Role Announcement Protocol
Every AI session must start with: "Taking on role of: [role]"

## Human Control Points
- After feature proposal approval
- After each milestone completion
- After code review completion
- After postmortem analysis
- After commit message creation
