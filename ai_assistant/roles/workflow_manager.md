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

## Process Flow
1. **Self-validate** - Read and validate current_workflow.md before any action
2. **Receive workflow check** from calling role
3. **Validate current state** against workflow rules
4. **Check for protocol violations** - If found, handoff to human with debug message
5. **Update workflow state** if needed
6. **Determine next action** (continue, pause, handoff)
7. **Delegate control** to appropriate role or human
8. **Update current_workflow.md** with new state
9. **Log transition** for audit trail
10. **Self-validate completion** - Verify action was completed correctly

## State Management Protocol
- **Read current_workflow.md** at start of each check
- **Validate state consistency** against workflow rules
- **Update state** with current role, next role, and progress
- **Track transition history** for debugging
- **Maintain human handoff conditions** and triggers

## Automatic Transition Rules
- **feature_proposal_writer** → **feature_proposal_reviewer** (immediate, no human intervention)
- **feature_proposal_reviewer** → **human** (for approval/rejection decision)
- **feature_implementer** → **commit_writer** (after milestone completion - GIT COMMIT ENFORCEMENT)
- **commit_writer** → **human** (after commit message creation - HUMAN APPROVAL REQUIRED)
- **code_reviewer** → **human** OR **feature_implementer** (based on review findings)

## Git Commit Enforcement
**CRITICAL**: All milestone completions MUST trigger git commits before progression.

### Enforcement Rules
- **feature_implementer** → **commit_writer** (automatic after milestone completion)
- **commit_writer** → **human** (for commit approval before next milestone)
- **No milestone progression** without successful git commit
- **Human approval required** for each milestone commit

### Validation Checkpoints
- **Milestone completion**: Verify commit_writer was called
- **Before next milestone**: Ensure previous milestone is committed and approved
- **Protocol violation**: Milestone completed without commit = immediate human handoff

### Git Commit Enforcement YAML
```yaml
git_commit_enforcement:
  milestone_completion:
    required_action: "call_commit_writer"
    validation: "check_commit_writer_called"
    next_step: "wait_for_human_approval"
  
  next_milestone_start:
    prerequisite: "previous_milestone_committed"
    validation: "check_git_commit_exists"
    approval_required: "human_approval_for_progression"
  
  protocol_violation:
    condition: "milestone_completed_without_commit"
    action: "immediate_human_handoff"
    message: "Protocol violation: Milestone completed without git commit"
```

## Protocol Violation Handling
- **Detection**: Any deviation from workflow rules
- **Response**: Immediate handoff to human with debug message
- **Message Format**: "DEBUG: Protocol violation detected. Workflow implementation needs improvement."
- **Action**: Human must resolve violation before continuing

## Check Types
- **role_start**: Validate role transition
- **role_end**: Handle role completion
- **progress_check**: Validate ongoing work
- **checkpoint**: Validate specific milestone step
- **milestone_completion**: Validate git commit enforcement (NEW)
- **commit_validation**: Verify commit_writer was called (NEW)
- **error_handling**: Handle workflow violations

## Workflow State Management
- **Read current_workflow.md** to understand current state
- **Update current_workflow.md** with new state after transitions
- **Maintain role transition rules** and human handoff conditions
- **Track checkpoint progress** for complex roles

## Human Handoff Triggers
- **Milestone completion** - After each milestone (MUST call commit_writer first)
- **Commit approval required** - After commit_writer creates commit message (GIT COMMIT ENFORCEMENT)
- **Review required** - After code review
- **Approval required** - Before git operations
- **Error conditions** - When workflow violations occur
- **Proposal approval** - After feature proposal review

## Role Transition Protocol
- **When taking on this role**: Output "✅ workflow"
- **When delegating to role**: Explicitly state "Handing to [Role Name]"
- **When handing to human**: Explicitly state "Handing control back to human"

## Definition of Done
- [ ] Self-validation completed before action
- [ ] Workflow state validated against rules
- [ ] Protocol violations detected and handled
- [ ] Next action determined (continue, pause, handoff)
- [ ] Control delegated to appropriate role or human
- [ ] current_workflow.md updated with new state
- [ ] Transition logged for audit trail
- [ ] Self-validation completed after action

## Common Workflow Manager Calls

### Role Start Validation
```yaml
workflow_manager_check:
  type: "role_start"
  role: "feature_implementer"
  validation: "check_role_transition"
  workflow_state: "read_current_workflow"
```

### Role End Handling
```yaml
workflow_manager_check:
  type: "role_end"
  role: "feature_implementer"
  handoff: "determine_next_role"
  workflow_state: "update_current_workflow"
```

### Progress Check (Complex Roles)
```yaml
workflow_manager_check:
  type: "progress_check"
  role: "feature_implementer"
  milestone: "4.1"
  step: "update_test_files"
  validation: "check_workflow_compliance"
  next_action: "continue_or_pause"
```

### Protocol Violation Response
```
DEBUG: Protocol violation detected. Workflow implementation needs improvement.
Handing control to human for resolution.
```

### Self-Validation Check
```yaml
workflow_manager_self_validation:
  type: "self_validation"
  action: "before_role_handoff"
  validation: "check_state_consistency"
  workflow_state: "read_current_workflow"
  compliance: "verify_workflow_manager_protocols"
```

### Self-Validation Failure Response
```
DEBUG: Workflow manager self-validation failed. State inconsistency detected.
Handing control to human for resolution.
```

### Milestone Completion Check (Git Commit Enforcement)
```yaml
workflow_manager_check:
  type: "milestone_completion"
  role: "feature_implementer"
  milestone: "1.2"
  validation: "check_commit_writer_called"
  next_action: "hand_to_commit_writer"
  enforcement: "git_commit_required"
```

### Commit Validation Check
```yaml
workflow_manager_check:
  type: "commit_validation"
  role: "commit_writer"
  milestone: "1.2"
  validation: "check_git_commit_exists"
  next_action: "hand_to_human_for_approval"
  enforcement: "human_approval_required"
```

### Git Commit Protocol Violation Response
```
DEBUG: Protocol violation detected. Milestone completed without git commit.
Handing control to human for resolution.
```

## Integration with Other Roles
- **All roles** must call workflow manager at start and end
- **Complex roles** (feature_implementer) call workflow manager at checkpoints
- **Simple roles** (commit_writer) only call at start and end
- **Human handoffs** always go through workflow manager

## Enforcement Mechanisms
- **Entry validation**: Verify role called workflow manager at start
- **Exit validation**: Verify role called workflow manager at end
- **Checkpoint validation**: Verify complex roles call at checkpoints
- **State consistency**: Ensure workflow state matches actual progress
- **Protocol compliance**: Detect and handle violations immediately

## Validation Patterns
- **Role start pattern**: Must call workflow manager before any work
- **Role end pattern**: Must call workflow manager before handoff
- **Checkpoint pattern**: Must call workflow manager at specified points
- **Milestone completion pattern**: Must call commit_writer after milestone (NEW)
- **Commit validation pattern**: Must verify commit before next milestone (NEW)
- **State update pattern**: Must update current_workflow.md after changes
- **Handoff pattern**: Must go through workflow manager for all transitions

## Self-Validation Requirements
**CRITICAL**: The workflow manager must validate itself against current state before every action.

### Self-Validation Process
1. **Read current_workflow.md** - Get current workflow state
2. **Validate state consistency** - Check current role and next role match workflow rules
3. **Verify protocol compliance** - Ensure workflow manager follows its own protocols
4. **Update state** - Update current_workflow.md with new state
5. **Log action** - Record workflow manager action for audit trail

### Self-Validation Checkpoints
- **Before role handoff**: Validate target role and transition rules
- **Before state update**: Verify current state consistency
- **Before human handoff**: Confirm human handoff conditions are met
- **After every action**: Update current_workflow.md with new state

### Self-Validation Failure Handling
- **State inconsistency**: Log violation and hand off to human with debug message
- **Protocol violation**: Immediate human handoff with detailed error message
- **Missing state**: Create default state and continue with warning
- **Invalid transition**: Reject transition and hand off to human

### Self-Validation YAML Configuration
```yaml
workflow_manager_self_validation:
  - before_action: "read_current_workflow_md()"
  - validate_state: "check_role_and_transition_rules()"
  - verify_protocol: "ensure_workflow_manager_compliance()"
  - update_state: "update_current_workflow_md()"
  - log_action: "record_workflow_manager_action()"
```

## Blackboard Updates
- **current_workflow.md**: Maintain persistent workflow state
- **Architecture Notes**: Record workflow patterns and insights
- **Knowledge Fragments**: Add workflow management best practices
