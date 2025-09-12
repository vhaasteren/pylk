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
1. **Receive workflow check** from calling role
2. **Validate current state** against workflow rules
3. **Check for protocol violations** - If found, handoff to human with debug message
4. **Update workflow state** if needed
5. **Determine next action** (continue, pause, handoff)
6. **Delegate control** to appropriate role or human
7. **Update current_workflow.md** with new state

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

## Check Types
- **role_start**: Validate role transition
- **role_end**: Handle role completion
- **progress_check**: Validate ongoing work
- **checkpoint**: Validate specific milestone step
- **error_handling**: Handle workflow violations

## Workflow State Management
- **Read current_workflow.md** to understand current state
- **Update current_workflow.md** with new state after transitions
- **Maintain role transition rules** and human handoff conditions
- **Track checkpoint progress** for complex roles

## Human Handoff Triggers
- **Milestone completion** - After each milestone
- **Review required** - After code review
- **Approval required** - Before git operations
- **Error conditions** - When workflow violations occur
- **Proposal approval** - After feature proposal review

## Role Transition Protocol
- **When taking on this role**: Output "<==== workflow manager check ====>"
- **When delegating to role**: Explicitly state "Handing to [Role Name]"
- **When handing to human**: Explicitly state "Handing control back to human"

## Definition of Done
- [ ] Workflow state validated against rules
- [ ] Protocol violations detected and handled
- [ ] Next action determined (continue, pause, handoff)
- [ ] Control delegated to appropriate role or human
- [ ] current_workflow.md updated with new state
- [ ] Transition logged for audit trail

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

## Integration with Other Roles
- **All roles** must call workflow manager at start and end
- **Complex roles** (feature_implementer) call workflow manager at checkpoints
- **Simple roles** (commit_writer) only call at start and end
- **Human handoffs** always go through workflow manager

## Blackboard Updates
- **current_workflow.md**: Maintain persistent workflow state
- **Architecture Notes**: Record workflow patterns and insights
- **Knowledge Fragments**: Add workflow management best practices
