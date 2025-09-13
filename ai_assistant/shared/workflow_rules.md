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
- **current_workflow.md** - Tracks workflow state and role transitions (managed by workflow manager)

### 6. Workflow Manager System
- **Central coordination** of all role transitions
- **Persistent state management** via current_workflow.md
- **Protocol violation detection** with immediate human handoff
- **Automatic role transitions** (e.g., feature_proposal_writer → feature_proposal_reviewer)
- **Frequent checkpoint validation** for complex roles

### 7. Fresh Role vs Continuation
- **Fresh Role**: Human gives AI control for a NEW task/feature (not a fix/comment)
- **Continuation**: AI continues working on current task (fixes, reviews, refinements)
- **current_task.md** is deleted when taking on a fresh role
- **current_task.md** is updated when continuing work on current task

### 8. Git Commit Enforcement
- **Milestone completion** - MANDATORY call to commit_writer after each milestone
- **No progression** - Cannot start next milestone without successful commit
- **Human approval** - Each milestone commit requires human approval
- **Protocol violation** - Milestone completed without commit = immediate human handoff
- **300 LOC limit** - Milestone commits make size limits meaningful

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
5. **CRITICAL**: All role activations must go through workflow manager for validation

### File-Creating Roles (Require Agent Mode)
- feature_implementer
- feature_proposal_writer  
- commit_writer
- postmortem_writer
- refactor_architect
- workflow_manager

### Information-Only Roles (Chat Mode OK)
- assistant
- code_reviewer (review only)
- feature_proposal_reviewer (review only)

### Common Protocol Violations
- **Role without Agent Mode**: Attempting to take on file-creating role without agent mode
- **Solution**: ABORT and ask human to enable agent mode
- **Example**: "I cannot take on the feature_proposal_writer role without agent mode. Please enable agent mode and try again."

## Workflow Manager Requirements

### Mandatory Workflow Manager Calls
- **All roles** must call workflow manager at start and end
- **Complex roles** (feature_implementer) must call workflow manager at checkpoints
- **Simple roles** (commit_writer) only call at start and end
- **Protocol violations** trigger immediate human handoff with debug message

### Automatic Role Transitions
- **feature_proposal_writer** → **feature_proposal_reviewer** (automatic, no human intervention)
- **feature_proposal_reviewer** → **workflow_manager** (for approval/rejection decision)
- **feature_implementer** → **commit_writer** (after milestone completion - GIT COMMIT ENFORCEMENT)
- **commit_writer** → **workflow_manager** (after commit message creation - HUMAN APPROVAL REQUIRED)
- **code_reviewer** → **workflow_manager** OR **feature_implementer** (based on review findings)
- **workflow_manager** → **human** (ONLY role that can hand control to human)

### Protocol Violation Handling
- **Detection**: Any deviation from workflow rules
- **Response**: Immediate handoff to human with debug message
- **Message Format**: "DEBUG: Protocol violation detected. Workflow implementation needs improvement."
- **Action**: Human must resolve violation before continuing

### State Management Requirements
- **Real-time updates**: current_workflow.md must be updated on every workflow manager call
- **State consistency**: Workflow state must match actual progress
- **Transition tracking**: All role transitions must be logged
- **Human handoff tracking**: All human handoffs must be documented
- **Protocol compliance**: All roles must follow workflow manager integration patterns

### Enforcement Mechanisms
- **Entry validation**: Verify role called workflow manager at start
- **Exit validation**: Verify role called workflow manager at end
- **Checkpoint validation**: Verify complex roles call at checkpoints
- **State verification**: Ensure workflow state consistency
- **Protocol compliance**: Detect and handle violations immediately

### Centralized Human Handoff Enforcement
**CRITICAL**: Only the workflow manager can hand control to the human.

#### **Prohibited Actions**:
- **Direct human handoff**: No role except workflow_manager can hand control directly to human
- **Bypassing workflow manager**: All role transitions must go through workflow manager
- **Protocol violations**: Any attempt to bypass workflow manager triggers immediate human handoff

#### **Required Actions**:
- **All roles**: Must hand control to workflow manager at role completion
- **Workflow manager**: Only entity that can hand control to human
- **Protocol compliance**: All role transitions must follow workflow manager integration patterns

#### **Violation Detection**:
- **Detection**: Any role attempting direct human handoff
- **Response**: Immediate handoff to human with debug message
- **Message Format**: "DEBUG: Protocol violation detected. Role attempted direct human handoff. Workflow implementation needs improvement."
- **Action**: Human must resolve violation before continuing

## Human Control Points
- After feature proposal approval
- After each milestone completion (MUST call commit_writer first)
- After commit message creation (GIT COMMIT ENFORCEMENT)
- After code review completion
- After postmortem analysis
- After protocol violations detected
- After milestone commit violations detected
