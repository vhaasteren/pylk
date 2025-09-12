# Workflow State Examples

This file provides examples of how the workflow manager should maintain state in `current_workflow.md` for different scenarios.

## Example 1: Feature Proposal Creation

```yaml
workflow_id: "feature-proposal-creation-2025-09-12"
status: "active"
current_phase: "proposal_creation"
current_role: "feature_proposal_writer"
current_milestone: "0.0"
current_step: "analyzing_requirements"

# Automatic transition rules
automatic_transitions:
  feature_proposal_writer: "feature_proposal_reviewer"
  feature_proposal_reviewer: "human"

# Human handoff conditions
human_handoff_points:
  - condition: "proposal_approval_required"
    reason: "Feature proposal needs human approval"

# Workflow checkpoints
checkpoints:
  - milestone: "0.1"
    checkpoint: "after_context_gathering"
    workflow_manager_call: "validate_context_completeness"
    frequency: "once"

# Next actions
next_actions:
  - action: "analyze_requirements"
  - action: "gather_context"
  - action: "call_workflow_manager_for_validation"
  - action: "create_feature_proposal"

# Enforcement status
enforcement_status:
  entry_validation: "active"
  exit_validation: "active"
  checkpoint_validation: "active"
  state_consistency: "active"
  protocol_compliance: "active"
```

## Example 2: Feature Implementation

```yaml
workflow_id: "feature-implementation-2025-09-12"
status: "active"
current_phase: "implementation"
current_role: "feature_implementer"
current_milestone: "1.2"
current_step: "updating_role_files"

# Automatic transition rules
automatic_transitions:
  feature_implementer: "code_reviewer"
  code_reviewer: "human" # or feature_implementer based on outcome

# Human handoff conditions
human_handoff_points:
  - condition: "milestone_complete"
    reason: "Milestone completed, human review required"
  - condition: "code_review_complete"
    reason: "Code review completed, human decision needed"

# Workflow checkpoints
checkpoints:
  - milestone: "1.1"
    checkpoint: "after_workflow_manager_updates"
    workflow_manager_call: "validate_role_updates"
    frequency: "once"
  - milestone: "1.2"
    checkpoint: "after_state_management"
    workflow_manager_call: "validate_state_management"
    frequency: "once"
  - milestone: "1.3"
    checkpoint: "after_enforcement_mechanisms"
    workflow_manager_call: "validate_enforcement"
    frequency: "once"

# Next actions
next_actions:
  - action: "update_workflow_manager_role"
  - action: "enhance_state_management"
  - action: "call_workflow_manager_for_validation"
  - action: "implement_enforcement_mechanisms"

# Enforcement status
enforcement_status:
  entry_validation: "active"
  exit_validation: "active"
  checkpoint_validation: "active"
  state_consistency: "active"
  protocol_compliance: "active"
```

## Example 3: Code Review

```yaml
workflow_id: "code-review-2025-09-12"
status: "active"
current_phase: "code_review"
current_role: "code_reviewer"
current_milestone: "0.0"
current_step: "reviewing_implementation"

# Automatic transition rules
automatic_transitions:
  code_reviewer: "human" # or feature_implementer based on outcome

# Human handoff conditions
human_handoff_points:
  - condition: "review_complete"
    reason: "Code review completed, human decision needed"
  - condition: "blocking_issues_found"
    reason: "BLOCKING issues found, back to feature_implementer"

# Workflow checkpoints
checkpoints: []

# Next actions
next_actions:
  - action: "review_implementation"
  - action: "check_definition_of_done"
  - action: "call_workflow_manager_for_decision"
  - action: "handoff_based_on_findings"

# Enforcement status
enforcement_status:
  entry_validation: "active"
  exit_validation: "active"
  checkpoint_validation: "not_applicable"
  state_consistency: "active"
  protocol_compliance: "active"
```

## Example 4: Protocol Violation Detected

```yaml
workflow_id: "protocol-violation-2025-09-12"
status: "violation_detected"
current_phase: "error_handling"
current_role: "workflow_manager"
current_milestone: "0.0"
current_step: "handling_violation"

# Automatic transition rules
automatic_transitions: {}

# Human handoff conditions
human_handoff_points:
  - condition: "protocol_violation_detected"
    reason: "Workflow violation detected, human intervention required"

# Workflow checkpoints
checkpoints: []

# Next actions
next_actions:
  - action: "detect_violation"
  - action: "generate_debug_message"
  - action: "handoff_to_human"
  - action: "log_violation"

# Enforcement status
enforcement_status:
  entry_validation: "violation_detected"
  exit_validation: "violation_detected"
  checkpoint_validation: "violation_detected"
  state_consistency: "violation_detected"
  protocol_compliance: "violation_detected"

# Protocol violation log
protocol_violations:
  - timestamp: "2025-09-12 16:15"
    violation: "Role did not call workflow manager at start"
    role: "commit_writer"
    action: "handoff_to_human"
    status: "resolved"
```

## Example 5: Human Handoff

```yaml
workflow_id: "human-handoff-2025-09-12"
status: "paused"
current_phase: "human_approval"
current_role: "human"
current_milestone: "1.2"
current_step: "awaiting_human_decision"

# Automatic transition rules
automatic_transitions: {}

# Human handoff conditions
human_handoff_points:
  - condition: "human_control"
    reason: "Human has control for decision/approval"

# Workflow checkpoints
checkpoints: []

# Next actions
next_actions:
  - action: "await_human_decision"
  - action: "process_human_input"
  - action: "resume_workflow"
  - action: "update_workflow_state"

# Enforcement status
enforcement_status:
  entry_validation: "paused"
  exit_validation: "paused"
  checkpoint_validation: "paused"
  state_consistency: "active"
  protocol_compliance: "paused"

# Human handoff log
human_handoffs:
  - timestamp: "2025-09-12 16:20"
    reason: "milestone_complete"
    milestone: "1.2"
    status: "awaiting_approval"
    expected_action: "human_approve_continue"
```

## State Management Patterns

### Real-time Updates
- Update `current_workflow.md` on every workflow manager call
- Maintain consistency between actual progress and documented state
- Track all role transitions and human handoffs

### Validation Patterns
- **Entry validation**: Verify role called workflow manager at start
- **Exit validation**: Verify role called workflow manager at end
- **Checkpoint validation**: Verify complex roles call at checkpoints
- **State consistency**: Ensure workflow state matches actual progress

### Error Handling
- Detect protocol violations immediately
- Generate debug messages for human intervention
- Log all violations for analysis
- Maintain workflow state during error conditions

### Human Handoff Management
- Clear handoff conditions and reasons
- Track human control periods
- Resume workflow after human input
- Maintain state consistency during handoffs
