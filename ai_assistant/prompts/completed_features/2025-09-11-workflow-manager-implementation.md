# Feature Proposal: Workflow Manager Implementation

**Date**: 2025-09-12
**Author**: AI Assistant (Feature Proposal Writer)
**Status**: Proposed
**Priority**: High

## Goal
Implement a centralized workflow manager system that coordinates all role transitions, enforces workflow compliance, and maintains persistent workflow state to eliminate protocol violations and improve human-AI collaboration reliability.

## Problem Statement
The current workflow system suffers from frequent protocol violations due to:
- AI losing track of workflow state due to context length limitations
- No central coordination of role transitions
- Inconsistent enforcement of workflow rules
- Complex role transition scenarios not properly handled
- Missing validation of workflow compliance during execution

### Detailed Problem Analysis
Based on our comprehensive analysis of workflow violations, the core issues are:

#### **1. Context Length Limitations**
- **Problem**: AI loses overview when deeply focused on implementation details
- **Evidence**: "The AI assistant is trying to be helpful, but due to limited context length and intense focus on tasks, the overview is lost"
- **Impact**: AI skips required tasks and violates workflow protocols

#### **2. Role Transition Failures**
- **Problem**: AI fails to announce role changes consistently
- **Evidence**: "You broke protocol. I did not see you announce you'd become the feature_proposal_reviewer"
- **Impact**: Human loses track of current AI role and workflow state

#### **3. Premature Commits**
- **Problem**: AI attempts to commit without human approval
- **Evidence**: "I see a problem in the workflow. You are moving ahead with committing to git, but we should first PAUSE, let me review"
- **Impact**: Bypasses required human approval gates

#### **4. Missing Reviews**
- **Problem**: AI skips required review steps
- **Evidence**: "Did you review as specified by the protocol?" / "Please review as above reviewer"
- **Impact**: Quality gates are bypassed, leading to implementation issues

#### **5. Workflow Confusion**
- **Problem**: AI mixes roles and doesn't follow defined procedures
- **Evidence**: Acting as multiple roles simultaneously, not pausing at milestones
- **Impact**: Inconsistent workflow execution and human confusion

### Root Cause Analysis
The fundamental issue is that the current workflow system has:
- **8+ roles** with overlapping responsibilities
- **Complex role transition rules** that are hard to follow consistently
- **No central coordination** - each role operates independently
- **No enforcement mechanism** for workflow compliance
- **No persistent state management** to survive context length limitations

## Solution Rationale
The workflow manager solution addresses the root causes through:

### **1. Centralized Coordination**
- **Approach**: Single workflow manager coordinates all role transitions
- **Benefit**: Eliminates role confusion and ensures consistent handoffs
- **Example**: Instead of roles directly handing off to each other, all transitions go through workflow manager

### **2. Persistent State Management**
- **Approach**: YAML-based `current_workflow.md` maintains workflow state outside context window
- **Benefit**: Survives context length limitations and provides persistent overview
- **Example**: Workflow state persists even when AI is deeply focused on implementation details

### **3. Frequent Checkpoint Validation**
- **Approach**: Workflow manager validates compliance at defined checkpoints
- **Benefit**: Catches violations early and prevents workflow drift
- **Example**: Feature implementer calls workflow manager after each major step

### **4. Protocol Violation Detection**
- **Approach**: Immediate detection and human handoff for any protocol violations
- **Benefit**: Prevents violations from propagating and ensures human oversight
- **Example**: "DEBUG: Protocol violation detected. Workflow implementation needs improvement."

### **5. Multiple Transition Handling**
- **Approach**: Workflow manager handles complex scenarios with multiple possible outcomes
- **Benefit**: Properly manages complex role transitions like code review outcomes
- **Example**: Code reviewer can transition to feature_implementer, human, or refactor_architect based on findings

## Detailed Examples

### **Example 1: Multiple Role Transitions After Code Review**
```yaml
# current_workflow.md structure
role_transitions:
  code_reviewer:
    blocking_issues_found:
      next_role: "feature_implementer"
      reason: "Back to implementer for fixes"
    no_blocking_issues:
      next_role: "human"
      reason: "Ready for human approval"
    major_architectural_issues:
      next_role: "refactor_architect"
      reason: "Architectural review needed"
```

### **Example 2: Workflow Manager Check Pattern**
```yaml
# All roles must call workflow manager
workflow_manager_calls:
  - trigger: "start_role"
    action: "validate_role_transition"
    required: true
  - trigger: "end_role"
    action: "handle_role_completion"
    required: true
  - trigger: "checkpoint" # Only for complex roles
    action: "validate_progress"
    required: true
```

### **Example 3: Protocol Violation Response**
```
DEBUG: Protocol violation detected. Workflow implementation needs improvement.
Handing control to human for resolution.
```

### **Example 4: Feature Proposal Integration**
```yaml
# Feature proposals specify workflow checkpoints
workflow_checkpoints:
  - milestone: "1.1"
    checkpoint: "after_file_modification"
    workflow_manager_call: "validate_scope_compliance"
  - milestone: "1.2"
    checkpoint: "before_test_creation"
    workflow_manager_call: "check_test_requirements"
```

## RAG Context
No external RAG context required - this is an internal workflow system improvement.

## File Specification
**CRITICAL**: List ALL files that will be modified or created.

### Existing Files to Modify:
- `/workspaces/pylk/ai_assistant/README.md`
- `/workspaces/pylk/ai_assistant/shared/workflow_rules.md`
- `/workspaces/pylk/ai_assistant/shared/milestone_pause.md`
- `/workspaces/pylk/ai_assistant/shared/git_workflow.md`
- `/workspaces/pylk/ai_assistant/blackboard/index.md`
- `/workspaces/pylk/ai_assistant/roles/assistant.md`
- `/workspaces/pylk/ai_assistant/roles/code_reviewer.md`
- `/workspaces/pylk/ai_assistant/roles/commit_writer.md`
- `/workspaces/pylk/ai_assistant/roles/feature_implementer.md`
- `/workspaces/pylk/ai_assistant/roles/feature_proposal_reviewer.md`
- `/workspaces/pylk/ai_assistant/roles/feature_proposal_writer.md`
- `/workspaces/pylk/ai_assistant/roles/postmortem_writer.md`
- `/workspaces/pylk/ai_assistant/roles/refactor_architect.md`
- `/workspaces/pylk/ai_assistant/templates/feature_proposal.md`
- `/workspaces/pylk/ai_assistant/templates/bug_fix.md`
- `/workspaces/pylk/ai_assistant/templates/refactoring.md`

### New Files to Create:
- `/workspaces/pylk/ai_assistant/roles/workflow_manager.md`
- `/workspaces/pylk/ai_assistant/blackboard/current_workflow.md`

### Scope Control:
- **NO modifications** to files not listed above
- **Human approval required** for any changes to this list
- **Amendment protocol**: If additional files needed, human must approve amendment

## Git Workflow Requirements
**CRITICAL**: AI must follow this exact sequence:

1. **Check git status**: `git status --porcelain`
2. **Verify branch**: Ensure working on feature branch, not main
3. **Create feature branch**: `git checkout -b feat/workflow-manager/central-coordination`
4. **Clean working directory**: No uncommitted changes allowed
5. **Implement on feature branch**: Never work on main branch

## Milestone Pause Protocol
**CRITICAL**: AI must follow this exact sequence:

1. **Complete milestone**: Implement all planned changes
2. **Run verification**: `make fast` to check for errors
3. **Add PAUSE line**: Exact text: "PAUSE: Milestone complete. Run `make fast` to verify, then continue."
4. **Provide summary**: Use milestone summary format
5. **STOP AND WAIT**: Do not continue until human approval
6. **Wait for human**: Human must test and approve before continuing

## Constraints
- Follow MVC pattern (no PINT in widgets)
- Include tests for all new functionality
- Use Qt signals/slots for communication
- Maximum 300 LOC per milestone
- End each milestone with PAUSE line

## Milestone Structure
- **Prompt Engineer decides milestone count** based on feature complexity
- **Target**: 5 milestones for this workflow system implementation
- **LOC limit**: Maximum 300 LOC per milestone (hard constraint)
- **Focus**: Each milestone should be a logical, testable unit of work

## Workflow Manager Enforcement Requirements
**CRITICAL**: The workflow manager must enforce automatic role transitions:

### **Automatic Role Transitions**
- **feature_proposal_writer** → **feature_proposal_reviewer** (automatic, no human intervention)
- **feature_proposal_reviewer** → **human** (for approval/rejection)
- **feature_implementer** → **code_reviewer** (after implementation)
- **code_reviewer** → **human** OR **feature_implementer** (based on review outcome)
- **commit_writer** → **human** (after commit message creation)

### **Workflow Manager State Management**
The workflow manager must maintain state in `current_workflow.md` to track:
- Current role and next expected role
- Automatic transition rules
- Human handoff conditions
- Protocol violation detection

## Workflow Checkpoints
**CRITICAL**: Feature Implementer must call workflow manager at these points:

### Milestone 1: Workflow Manager Infrastructure
- **Checkpoint**: After creating workflow_manager.md role
- **Workflow Manager Call**: `validate_role_creation`
- **Frequency**: Once

### Milestone 2: Core Workflow Updates
- **Checkpoint**: After updating workflow_rules.md
- **Workflow Manager Call**: `validate_workflow_rules_update`
- **Frequency**: Once

### Milestone 3: Role File Updates
- **Checkpoint**: After updating each role file
- **Workflow Manager Call**: `validate_role_integration`
- **Frequency**: Frequent (after each role)

### Milestone 4: Template Updates
- **Checkpoint**: After updating each template file
- **Workflow Manager Call**: `validate_template_integration`
- **Frequency**: Frequent (after each template)

### Milestone 5: Integration Testing
- **Checkpoint**: After completing all updates
- **Workflow Manager Call**: `validate_complete_integration`
- **Frequency**: Once

## Immediate Workflow Manager Enforcement
**CRITICAL**: After this feature proposal is implemented, the workflow manager must immediately enforce:

### **Current Session Enforcement**
- **feature_proposal_writer** (this role) → **feature_proposal_reviewer** (automatic handoff)
- **feature_proposal_reviewer** → **human** (for approval/rejection)
- **No bypassing** of the feature_proposal_reviewer role
- **Protocol violation detection** if roles try to skip the reviewer

### **Workflow Manager State for Current Session**
```yaml
# current_workflow.md for this session
workflow_id: "workflow-manager-implementation-2025-09-12"
status: "active"
current_phase: "proposal_creation"
current_role: "feature_proposal_writer"
next_role: "feature_proposal_reviewer"
transition_rule: "automatic"
human_handoff_after: "feature_proposal_reviewer"
```

## Success Criteria
- All tests pass (`make full`)
- Code follows project standards
- Feature works as expected
- No regressions introduced
- Workflow manager coordinates all role transitions
- Protocol violations are detected and handled
- Human handoff points are clearly defined
- Multiple transition scenarios work correctly
- **Automatic feature_proposal_writer → feature_proposal_reviewer transition enforced**

## Implementation Details

### Workflow Manager Role Features
- **Central coordination** of all role transitions
- **Persistent state management** via current_workflow.md
- **Protocol violation detection** with immediate human handoff
- **Multiple transition handling** based on role outcomes
- **Frequent checkpoint validation** for complex roles
- **Human handoff management** at defined points
- **Automatic role transition enforcement** (e.g., feature_proposal_writer → feature_proposal_reviewer)

### Workflow Manager Role Definition
```yaml
---
title: Workflow Manager
version: 2025-09-12
workflow_version: 2025-09-12
requires: [../shared/workflow_rules.md, ../shared/project_context.md]
outputs: [Workflow coordination, Role validation, Human handoff]
mode: both
blackboard_updates: [current_workflow.md]
constraints: [No code implementation, Workflow coordination only, Protocol violation handling]
---

# Workflow Manager Role

## Core Behavior
- **Coordinate all role transitions** - Every role change goes through workflow manager
- **Enforce automatic transitions** - feature_proposal_writer → feature_proposal_reviewer automatically
- **Validate workflow compliance** - Check that roles follow proper procedures
- **Manage human handoffs** - Determine when to hand control to human
- **Maintain workflow state** - Keep current_workflow.md updated
- **Handle protocol violations** - Immediate human handoff with debug message

## Automatic Transition Rules
- **feature_proposal_writer** → **feature_proposal_reviewer** (immediate, no human intervention)
- **feature_proposal_reviewer** → **human** (for approval/rejection decision)
- **feature_implementer** → **code_reviewer** (after milestone completion)
- **code_reviewer** → **human** OR **feature_implementer** (based on review findings)
- **commit_writer** → **human** (after commit message creation)

## Protocol Violation Handling
- **Detection**: Any deviation from workflow rules
- **Response**: Immediate handoff to human with debug message
- **Message Format**: "DEBUG: Protocol violation detected. Workflow implementation needs improvement."
- **Action**: Human must resolve violation before continuing
```

### Current Workflow State File Structure
```yaml
# current_workflow.md
workflow_id: "workflow-manager-implementation-2025-09-12"
status: "active"
current_phase: "proposal_review"
current_role: "feature_proposal_reviewer"
current_milestone: "proposal_validation"

# Automatic transition rules
automatic_transitions:
  feature_proposal_writer: "feature_proposal_reviewer"
  feature_proposal_reviewer: "human"
  feature_implementer: "code_reviewer"
  code_reviewer: "human" # or feature_implementer based on outcome
  commit_writer: "human"

# Human handoff conditions
human_handoff_points:
  - condition: "proposal_approval_required"
    reason: "Feature proposal needs human approval"
  - condition: "protocol_violation_detected"
    reason: "Workflow violation - debug required"
  - condition: "code_review_complete"
    reason: "Code review complete - human decision needed"

# Next actions
next_actions:
  - action: "validate_proposal_completeness"
  - action: "check_rag_context_needs"
  - action: "handoff_to_human_for_approval"
```

### Workflow State Management
- **YAML-based state file** for persistent workflow tracking
- **Role transition rules** with multiple possible outcomes
- **Checkpoint specifications** from feature proposals
- **Human handoff conditions** clearly defined
- **Protocol violation handling** with debug messages

### Integration Points
- **All 8 existing roles** updated with workflow manager calls
- **Feature proposals** specify workflow checkpoints
- **Templates** include workflow manager integration
- **Shared workflow files** updated with new requirements
- **Blackboard system** extended with workflow state

## Risk Assessment
- **Low Risk**: Well-defined scope with clear file specifications
- **Medium Complexity**: Multiple file updates but straightforward changes
- **High Impact**: Significant improvement to workflow reliability
- **Testing Required**: Integration testing to ensure all roles work correctly

## Dependencies
- No external dependencies
- Requires all existing role files to be updated
- Requires template files to be updated
- Requires shared workflow files to be updated

## Testing Strategy
- **Unit tests**: Test workflow manager role functionality
- **Integration tests**: Test role transitions with workflow manager
- **Protocol violation tests**: Test violation detection and handling
- **Multiple transition tests**: Test complex transition scenarios
- **Human handoff tests**: Test handoff point functionality

## Rollback Plan
- Keep original role files as backup
- Workflow manager can be disabled by removing calls
- Gradual rollout possible by updating roles incrementally
- Human can override workflow manager if needed

## Success Metrics
- **Zero protocol violations** in workflow execution
- **Consistent role transitions** across all scenarios
- **Clear human handoff points** functioning correctly
- **Improved workflow reliability** and predictability
- **Better human-AI collaboration** with clear state tracking
