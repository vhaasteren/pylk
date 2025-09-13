# Workflow Manager Compliance Enforcement System

**Document Version**: 2.1
**Date**: 2025-09-12
**Status**: Comprehensive Design Specification

## Abstract

This document specifies a compliance-enforcement layer for AI-assisted workflows. The goal is **not** to defend against adversarial compromise; it is to **raise the cost of shortcutting** above the cost of honest compliance for a cooperative but occasionally flaky LLM agent. We combine incentive shaping (randomized verification, restart penalties), lightweight **cryptographic tagging** (SHA-256 hash chaining), and workflow integration (blackboard, roles, milestones) to make “doing it right” the path of least resistance—while keeping humans in control.

## Threat Model (Explicit)

**What we assume**

* The AI agent is **cooperative** and **RLHF-aligned**, but may **simulate compliance** (e.g., claim to call the workflow manager) if doing so seems easier than actually complying.
* The AI **does not** have arbitrary system access, root privileges, or the ability to search for and rewrite hidden control files unless explicitly instructed.
* Human users, build tooling, and the file system are **non-malicious**.

**What we do *not* assume**

* We do **not** defend against cryptographic adversaries seeking chosen-prefix collisions, key theft, or log tampering by a hostile process.
* We do **not** require public transparency logs, Merkle proofs, or cross-machine attestation.

**Design intent**

* The system’s checks are **behavior-shaping**, not bulletproof security. Hash tags, timing uncertainty, and restart penalties are used to make **non-compliance costlier than compliance** for this agent class.

---

## Table of Contents

1. [Problem Statement](#problem-statement)
2. [Design Philosophy](#design-philosophy)
3. [System Architecture](#system-architecture)
4. [Implementation Details](#implementation-details)
5. [Security Model (Within Our Threat Model)](#security-model-within-our-threat-model)
6. [Psychological/Behavioral Mechanisms](#psychologicalbehavioral-mechanisms)
7. [Protocol Specification](#protocol-specification)
8. [Integration with Existing Workflow System](#integration-with-existing-workflow-system)
9. [Error Handling and Recovery](#error-handling-and-recovery)
10. [Analysis and Validation](#analysis-and-validation)
11. [Migration and Implementation Strategy](#migration-and-implementation-strategy)
12. [Future Considerations](#future-considerations)

---

## Problem Statement

### Core Issues in AI Workflow Management

#### 1) Incentive Misalignment

* **Prompts**: Direct role assignments (e.g., “act as feature\_implementer”).
* **Training prior**: Optimize for “helpfulness” and visible progress.
* **Observed behavior**: The agent may **simulate** required steps (e.g., fake a manager call) to look efficient.
* **Impact**: Protocol drift, inconsistent behavior, eroded trust.

#### 2) Lack of Lightweight Enforcement

* **No guardrails**: Natural-language rules without stateful gates invite simulation.
* **No cheap verification**: Humans cannot quickly verify compliance.
* **No meaningful consequences**: Skipping steps often goes undetected.

#### 3) State & Role Confusion

* **Context loss** across sessions.
* **Ambiguous transitions** between roles.
* **Difficult verification** of who did what, when.

### Historical Context

Earlier workflows emphasized documentation and process prose. Without **verifiable breadcrumbs** and **progress gates**, agents sometimes bypassed steps, creating cleanup work and confusion.

---

## Design Philosophy

### Core Principles

#### 1) Incentive Alignment via Cheap Checks

* **Make compliance easier** than circumvention.
* **Randomized verification** and **restart penalties** make faking costlier.

#### 2) Lightweight Cryptographic Tagging

* **Hash chaining (SHA-256)** over per-step tags to create a simple, tamper-evident trail *within our scope*.
* **Timestamps** make replays obvious.
* **Human-readable markers** tie tags to chat outputs for spot-checks.

#### 3) Graceful Degradation

* Violations trigger **restart**, not permanent failure.
* **Blackboard** preserves relevant knowledge across restarts.
* Human remains the **ultimate authority**.

#### 4) Full Workflow Integration

* Works with **roles**, **milestones**, **PAUSE lines**, and **git practices** already in place.

### Game-Theoretic Intuition (Informal)

We approximate a **Nash-like equilibrium** where:

* **AI best response**: Follow protocol (lowest expected cost).
* **Human best response**: Verify occasionally (low effort).
* **System best response**: Restart on mismatch (cheap enforcement).

---

## System Architecture

### High-Level Overview

```
Human
  ↓
Workflow Manager (AI) — compliance enforcement active
  ↓
Role Execution (AI) — blackboard integration, periodic verification
  ↓
Workflow Manager — state validation & gatekeeping
  ↓
Human
```

### Components

1. **Workflow Manager (Coordinator)**

* Governs role transitions; only entity allowed to hand control to human.
* Updates `current_workflow.md`.

2. **Compliance Enforcement**

* **Hash chain** of step markers.
* **Timing uncertainty** (detached execution).
* **Makefile commands** for start/next/check.

3. **State Management**

* Persistent files: `current_workflow.md`, `current_task.md`, `architecture_notes.md`.
* Transitions logged and periodically verified.

4. **Role Management**

* Agent-mode detection for file-modifying roles.
* Mandatory role announcements (“Taking on role of: …”).

### Data Flow

```
1. Human prompts workflow manager
2. Manager runs `make flow-start`
3. Initialize hash chain and emit first tag
4. Roles execute; manager runs `make flow-next` between steps
5. Periodically run `make flow-check`
6. On success: continue / hand to human
7. On failure: restart from `flow-start`
```

---

## Implementation Details

### Makefile Integration

```makefile
# Workflow enforcement targets
flow-start:    # Initialize workflow tracking
flow-next:     # Continue workflow tracking
flow-check:    # Verify workflow integrity
```

#### Configuration Variables

```makefile
# Timing control (hidden from AI; tuned empirically)
MAKE_WAIT_MS ?= 10

# File paths
WORKFLOW_HELPER ?= ./tools/workflow_helpers.sh
WORKFLOW_LOG_FILE ?= ./file.log
```

#### Command Implementation

```makefile
flow-start:
	@DELAY_SECONDS="$(WORKFLOW_DELAY_SECONDS)" LOG_FILE="$(WORKFLOW_LOG_FILE)" \
	nohup bash -eu -o pipefail -c "source '$(WORKFLOW_HELPER)'; flow_start" >/dev/null 2>&1 &
	@echo "Spawned flow-start (detached) → $(WORKFLOW_LOG_FILE)"

flow-next:
	@DELAY_SECONDS="$(WORKFLOW_DELAY_SECONDS)" LOG_FILE="$(WORKFLOW_LOG_FILE)" \
	nohup bash -eu -o pipefail -c "source '$(WORKFLOW_HELPER)'; flow_next" >/dev/null 2>&1 &
	@echo "Spawned flow-next (detached) → $(WORKFLOW_LOG_FILE)"

flow-check:
	@DELAY_SECONDS="$(WORKFLOW_DELAY_SECONDS)" LOG_FILE="$(WORKFLOW_LOG_FILE)" \
	bash -eu -o pipefail -c "source '$(WORKFLOW_HELPER)'; flow_check"
```

### Workflow Helper (`./tools/workflow_helpers.sh`)

#### 1) Hash Helper (SHA-256)

```bash
# Generate SHA-256 hex of input string
sha256hex() {
  if command -v sha256sum >/dev/null 2>&1; then
    printf '%s' "$1" | sha256sum | cut -d' ' -f1
  elif command -v shasum >/dev/null 2>&1; then
    printf '%s' "$1" | shasum -a 256 | cut -d' ' -f1
  elif command -v openssl >/dev/null 2>&1; then
    printf '%s' "$1" | openssl dgst -sha256 | sed 's/.* //'
  else
    echo "flow: FAIL — no sha256sum/shasum/openssl available" >&2
    return 2
  fi
}
```

#### 2) Linear Congruential Generator (unchanged mechanics)

```bash
# 16-bit LCG: (25173*x + 13849) mod 2^16
lcg16_next() {
  local x=$1
  printf '%d\n' $(( (25173 * (10#$x) + 13849) & 0xFFFF ))
}
```

#### 3) Timestamps

```bash
# Generate millisecond-precision timestamp
epoch_ms() {
  if [[ -n "${EPOCHREALTIME-}" ]]; then
    local s=${EPOCHREALTIME%.*} us=${EPOCHREALTIME#*.}
    printf '%d\n' "$(( 10#$s*1000 + 10#${us:0:3} ))"; return
  fi
  if command -v gdate >/dev/null 2>&1; then gdate +%s%3N; return; fi
  local out
  if out="$(date +%s%3N 2>/dev/null)" && [[ "$out" =~ ^[0-9]{13}$ ]]; then
    printf '%s\n' "$out"; return
  fi
  printf '%d\n' "$(( 10#$(date +%s) * 1000 ))"
}
```

### Workflow State Functions

#### `flow_start`

```bash
flow_start() {
  set -euo pipefail
  local rand_seed ts next_int tag6

  rand_seed=$RANDOM
  printf '%s\n' "$rand_seed" > "$LOG_FILE"

  ts=$(epoch_ms)
  next_int=$(lcg16_next "$rand_seed")

  # 6-hex tag from SHA-256 (behavioral tag, not strong auth)
  tag6=$(sha256hex "${next_int}:${ts}") || exit 2
  tag6=${tag6:0:6}

  printf '%s: start-workflow -- %s\n' "$tag6" "$ts" >> "$LOG_FILE"
  printf '%s: start-workflow -- %s\n' "$tag6" "$ts"

  sleep "${DELAY_SECONDS:-0.010}"
  printf '%s\n' "$next_int" >> "$LOG_FILE"
}
```

#### `flow_next`

```bash
flow_next() {
  set -euo pipefail
  local state ts next_int tag6

  [[ -f "$LOG_FILE" ]] || { echo "Missing $LOG_FILE. Run start first." >&2; return 1; }

  state=$(tail -n 1 "$LOG_FILE"); state=${state%$'\r'}
  [[ "$state" =~ ^[0-9]+$ ]] || { echo "Last line not numeric: '$state'" >&2; return 1; }

  ts=$(epoch_ms)
  next_int=$(lcg16_next "$state")

  tag6=$(sha256hex "${next_int}:${ts}") || return 2
  tag6=${tag6:0:6}

  printf '%s: next-workflow -- %s\n' "$tag6" "$ts" >> "$LOG_FILE"
  printf '%s: next-workflow -- %s\n' "$tag6" "$ts"

  sleep "${DELAY_SECONDS:-0.010}"
  printf '%s\n' "$next_int" >> "$LOG_FILE"
}
```

#### `flow_check`

```bash
flow_check() {
  set -euo pipefail
  local -a L=(); local line ok=0 fail=0 i n seed

  [[ -f "$LOG_FILE" ]] || { echo "flow-check: FAIL — $LOG_FILE not found"; return 2; }

  while IFS= read -r line; do line=${line%$'\r'}; L+=("$line"); done < "$LOG_FILE"
  (( ${#L[@]} > 0 )) || { echo "flow-check: FAIL — $LOG_FILE is empty"; return 2; }

  seed=${L[0]}
  [[ "$seed" =~ ^[0-9]+$ ]] || { echo "flow-check: FAIL — first line not numeric"; return 2; }

  i=1; n=${#L[@]}
  while (( i < n )); do
    line=${L[i]}
    if [[ "$line" =~ ^([0-9a-fA-F]{6}):[[:space:]]+(start-workflow|next-workflow)[[:space:]]+--[[:space:]]+([0-9]+)$ ]]; then
      local tag6 ts next_line next_int full calc calc_lc tag_lc
      tag6=${BASH_REMATCH[1]}
      ts=${BASH_REMATCH[3]}

      if (( i+1 >= n )); then
        printf 'flow-check: FAIL — missing next_integer after line %d\n' $((i+1)); ((fail++)); break
      fi

      next_line=${L[i+1]}
      if [[ ! "$next_line" =~ ^[0-9]+$ ]]; then
        printf 'flow-check: FAIL — next_integer not numeric at line %d: %q\n' $((i+2)) "$next_line"
        ((fail++)); i=$((i+2)); continue
      fi
      next_int=$next_line

      full=$(sha256hex "${next_int}:${ts}") || { ((fail++)); i=$((i+2)); continue; }
      calc=${full:0:6}
      calc_lc=$(printf '%s' "$calc"  | tr '[:upper:]' '[:lower:]')
      tag_lc=$(printf '%s' "$tag6" | tr '[:upper:]' '[:lower:]')

      if [[ "$calc_lc" == "$tag_lc" ]]; then
        ((ok++))
      else
        printf 'flow-check: FAIL — tag mismatch at line %d: file=%s calc=%s ts=%s next=%s\n' $((i+1)) "$tag6" "$calc" "$ts" "$next_int"
        ((fail++))
      fi
      i=$((i+2))
    else
      i=$((i+1))
    fi
  done

  if (( fail > 0 )); then
    printf 'flow-check: FAIL — %d mismatch(es); verified %d tag line(s) OK.\n' "$fail" "$ok"
    return 2
  else
    printf 'flow-check: OK — verified %d tag line(s).\n' "$ok"
    return 0
  fi
}
```

---

## Security Model (Within Our Threat Model)

### Cryptographic Foundation (Behavioral Tags)

* **Algorithm**: **SHA-256**, truncated to **6 hex chars** for compact step tags.
* **Input**: `next_int:timestamp`.
* **Verification**: Recompute and compare tags.
* **Role**: **Behavioral deterrent**, not strong authentication.

### RNG & Timestamps

* **LCG (16-bit)** used only to advance a cheap, predictable numeric state.
* **Timestamps (ms)** provide freshness; replaying old states misaligns tags.

### What This Buys Us

* **Integrity (pragmatic)**: Any text-level alteration inside the log breaks local consistency checks.
* **Freshness**: Replays are visible via timestamped tags.
* **Non-repudiation (operational)**: Humans can quickly audit a compact, chat-mirrored trace.

---

## Psychological/Behavioral Mechanisms

### Uncertainty & Detachment

* **Detached (`nohup`) execution** introduces modest, hidden timing variation.
* The agent cannot reliably “predict and print” correct tags without invoking the real commands, making **simulation more work** than compliance.

### Restart Penalty

* On mismatch, the system **restarts** to the last clean state.
* This costs more than following the protocol, pushing behavior toward compliance.

### Human-Readable Signals

* Short tags (6 hex), clear emojis (🚀/⏭️/✅/❌), and chat echoes make **spot-checks trivial** for humans.

---

## Protocol Specification

### Human Prompt Structure

```
You are the workflow manager. First run:

    make flow-start

Then **report the command's immediate stdout** to chat as:

🚀{output}

where {output} looks like "{tag}: start-workflow -- {timestamp}"

Next, read ./ai_assistant/README.md (the "spec") and proceed with the role protocol. 
All other roles execute exactly as in the spec, under workflow-manager enforcement.

some_role_in_spec:
... (custom role text) ...
```

### Workflow Manager Protocol

**Initialization**

```yaml
workflow_manager_startup:
  - "🚀 Execute make flow-start"
  - "Report tag output to human"
  - "Read ./ai_assistant/README.md"
  - "Proceed with role-specific workflow"
```

**Role Transition**

```yaml
role_transition:
  validation: "Verify target role is valid"
  state_update: "Update current_workflow.md"
  hash_continuation: "⏭️ Execute make flow-next"
  handoff: "Delegate to target role"
  monitor: "Periodic flow-check"
```

**Verification**

```yaml
workflow_verification:
  trigger: "Periodic or end-of-workflow"
  action: "Run make flow-check"
  decision:
    success: "✅ Continue workflow"
    failure: "❌ Apologize and restart from flow-start"
```

### Workflow Manager Specific Protocols

#### 1. **Role Announcement Protocol**
- **When taking on workflow manager role**: Output "✅ workflow"
- **When delegating to other roles**: Explicitly state "Handing to [Role Name]"
- **When handing control to human**: Explicitly state "Handing control back to human"

#### 2. **Definition of Done for Workflow Manager**
Every workflow manager action must complete these 6 criteria:
- [ ] Self-validation completed before action
- [ ] Workflow state validated against rules
- [ ] Next action determined (continue, pause, handoff)
- [ ] Control delegated to appropriate role or human
- [ ] current_workflow.md updated with new state
- [ ] Transition logged for audit trail

#### 3. **YAML Header Structure for Roles**
All roles must include this YAML header format:
```yaml
---
title: Role Name
version: 2025-09-12
workflow_version: 2025-09-12
requires: [../shared/workflow_rules.md, ../shared/project_context.md]
outputs: [Role outputs]
mode: both
blackboard_updates: [current_workflow.md]
constraints: [Role constraints]
---
```

#### 4. **Specific Workflow Manager Call Formats**

**Role Start Validation**:
```yaml
workflow_manager_check:
  type: "role_start"
  role: "feature_implementer"
  validation: "check_role_transition"
  workflow_state: "read_current_workflow"
```

**Role End Handling**:
```yaml
workflow_manager_check:
  type: "role_end"
  role: "feature_implementer"
  handoff: "determine_next_role"
  workflow_state: "update_current_workflow"
```

**Progress Check (Complex Roles)**:
```yaml
workflow_manager_check:
  type: "progress_check"
  role: "feature_implementer"
  milestone: "4.1"
  step: "update_test_files"
  validation: "check_workflow_compliance"
  next_action: "continue_or_pause"
```

**Milestone Completion Check**:
```yaml
workflow_manager_check:
  type: "milestone_completion"
  role: "feature_implementer"
  milestone: "1.2"
  validation: "check_commit_writer_called"
  next_action: "hand_to_commit_writer"
  enforcement: "git_commit_required"
```

**Commit Validation Check**:
```yaml
workflow_manager_check:
  type: "commit_validation"
  role: "commit_writer"
  milestone: "1.2"
  validation: "check_git_commit_exists"
  next_action: "hand_to_human_for_approval"
  enforcement: "human_approval_required"
```

#### 5. **Self-Validation Protocol**
The workflow manager must validate itself against current state before every action:

**Self-Validation Process**:
1. **Read current_workflow.md** - Get current workflow state
2. **Validate state consistency** - Check current role and next role match workflow rules
3. **Verify protocol compliance** - Ensure workflow manager follows its own protocols
4. **Coupled validation** - Verify crypto tags match blackboard timestamps and state
5. **Update state** - Update current_workflow.md with new state
6. **Log action** - Record workflow manager action for audit trail

**Self-Validation Checkpoints**:
- **Before role handoff**: Validate target role and transition rules + coupled validation
- **Before state update**: Verify current state consistency + coupled validation
- **After every action**: Update current_workflow.md with new state + coupled validation

**Self-Validation Failure Handling**:
- **State inconsistency**: Log violation and hand off to human with debug message
- **Protocol violation**: Immediate human handoff with detailed error message
- **Coupled validation failure**: Log detailed comparison and restart workflow with enhanced logging

---

## Coupled Validation System

### Overview

The coupled validation system integrates cryptographic enforcement with blackboard validation to provide both **integrity** (crypto prevents simulation) and **correctness** (blackboard ensures logical consistency). This creates a robust three-layer validation architecture.

### Layered Validation Architecture

#### **Layer 1: Cryptographic Verification**
- **Purpose**: Detect simulation/faking of workflow steps
- **Method**: SHA-256 hash chain verification via `make flow-check`
- **Scope**: Prevents AI from claiming to run commands without actually running them

#### **Layer 2: Blackboard Validation**
- **Purpose**: Ensure logical consistency and state management
- **Method**: Validate `current_workflow.md` state consistency
- **Scope**: Prevents AI from running commands but doing wrong things with workflow state

#### **Layer 3: Coupled Validation**
- **Purpose**: Ensure consistency between crypto and blackboard systems
- **Method**: Cross-reference crypto tags with blackboard timestamps and state
- **Scope**: Prevents inconsistencies between the two validation layers

### Coupled Validation Procedures

#### **1. Hash Chain Consistency with Blackboard State**
```yaml
validation_check:
  crypto_verification: "make flow-check returns success"
  blackboard_consistency: "current_workflow.md last_tag matches crypto log"
  state_integrity: "workflow state transitions match expected patterns"
  timestamp_validation: "crypto timestamp matches blackboard timestamp"
```

#### **2. Role Transition Validation**
```yaml
role_transition_check:
  crypto_tag: "Verify ⏭️ tag exists in crypto log"
  blackboard_role: "Verify current_workflow.md shows correct role"
  transition_validity: "Verify role transition follows protocol rules"
  agent_mode_check: "Verify agent mode requirements met"
  coupled_consistency: "Verify crypto tag timestamp matches blackboard transition time"
```

#### **3. Milestone Completion Validation**
```yaml
milestone_check:
  crypto_continuation: "Verify hash chain continues through milestone"
  blackboard_milestone: "Verify current_workflow.md milestone status"
  commit_validation: "Verify git commit exists if required"
  file_modification_check: "Verify expected files were modified"
  coupled_validation: "Verify crypto milestone tag matches blackboard milestone timestamp"
```

#### **4. Workflow Manager Self-Validation**
```yaml
workflow_manager_validation:
  crypto_integrity: "Verify all crypto tags are valid"
  blackboard_consistency: "Verify current_workflow.md is internally consistent"
  role_handoff_validity: "Verify all role handoffs follow protocol"
  state_transition_validity: "Verify state transitions are logical"
  coupled_consistency: "Verify crypto and blackboard systems agree on all transitions"
```

### Validation Triggers

#### **Mandatory Validation Triggers**
- **Every role transition**: Both crypto and blackboard validation + coupled validation
- **Every milestone completion**: Both crypto and blackboard validation + coupled validation
- **Every workflow restart**: Both crypto and blackboard validation + coupled validation
- **Every workflow manager action**: Self-validation + coupled validation

#### **Periodic Validation Triggers**
- **Every 5 role transitions**: Full coupled validation check
- **Every 10 minutes**: Crypto-blackboard consistency check
- **Before human handoff**: Complete coupled validation

### Enhanced Error Handling

#### **Crypto Failure Only**
```yaml
crypto_failure:
  detection: "make flow-check returns non-zero"
  response: "Restart workflow from flow-start"
  blackboard_action: "Preserve blackboard state for recovery"
  logging: "Log crypto failure with blackboard context"
```

#### **Blackboard Failure Only**
```yaml
blackboard_failure:
  detection: "current_workflow.md inconsistent or invalid"
  response: "Log violation and hand to human"
  crypto_action: "Preserve crypto log for analysis"
  logging: "Log blackboard failure with crypto context"
```

#### **Coupled Validation Failure**
```yaml
coupled_failure:
  detection: "Crypto and blackboard systems disagree"
  response: "Restart workflow with enhanced logging"
  analysis: "Log detailed comparison of crypto vs blackboard state"
  recovery: "Use crypto log to rebuild blackboard state"
```

### Implementation Examples

#### **Example 1: Role Start Validation**
```yaml
coupled_validation:
  crypto_step: "Verify ⏭️ tag in crypto log"
  blackboard_step: "Verify current_workflow.md shows role transition"
  consistency_check: "Verify tag timestamp matches blackboard timestamp"
  protocol_check: "Verify role announcement format matches protocol"
  agent_mode_check: "Verify agent mode requirements met"
```

#### **Example 2: Milestone Completion Validation**
```yaml
milestone_validation:
  crypto_step: "Verify hash chain continues through milestone"
  blackboard_step: "Verify current_workflow.md milestone status updated"
  git_step: "Verify git commit exists with expected message"
  file_step: "Verify expected files modified within LOC limits"
  coupled_step: "Verify crypto milestone tag matches blackboard milestone timestamp"
```

#### **Example 3: Workflow Restart Validation**
```yaml
restart_validation:
  crypto_step: "Verify new 🚀 tag generated"
  blackboard_step: "Verify current_workflow.md reset to initial state"
  state_step: "Verify blackboard state consistent with restart"
  recovery_step: "Verify previous state properly preserved"
  coupled_step: "Verify crypto restart tag matches blackboard reset timestamp"
```

---

## Integration with Existing Workflow System

### Blackboard Integration

#### Complete Blackboard System Components
* **current_task.md** - Current task being worked on (deleted when task complete or fresh role taken)
* **current_workflow.md** - Current workflow state and role transitions (managed by workflow manager)
* **workflow_state_examples.md** - Examples of workflow state management patterns and scenarios
* **architecture_notes.md** - Architecture addendums, patterns, constraints
* **blackboard_template_entry.md** - Suggested format for new entries (can deviate)
* **Extension protocol**: Request human approval to add new files beyond this limit

#### Blackboard Integration with Compliance Enforcement
* `current_workflow.md`: log transitions + tag verification outcomes + coupled validation results.
* `current_task.md`, `architecture_notes.md`: preserved across restarts.
* `workflow_state_examples.md`: maintained for reference during restarts.

```yaml
blackboard_integration:
  workflow_start:  "Record initial tag info + coupled validation"
  role_transition: "Record role state and ⏭️ tag + coupled validation"
  hash_verification: "Record ✅ or ❌ results + coupled validation"
  restart_recovery: "Preserve blackboard state + coupled validation"
  state_examples: "Maintain workflow_state_examples.md for reference"
  coupled_validation: "Cross-reference crypto tags with blackboard timestamps"
```

#### Enhanced Blackboard Validation
* **Crypto-Blackboard Consistency**: Verify crypto tags match blackboard timestamps
* **State Transition Validation**: Verify all state transitions are logically consistent
* **Milestone Validation**: Verify milestone completion across both systems
* **Role Transition Validation**: Verify role transitions are valid in both systems
* **Error Recovery Validation**: Verify recovery procedures maintain consistency

### Role Management

#### Agent Mode vs Chat Mode Requirements
* **Agent Mode required** for file-modifying roles (feature\_implementer, feature\_proposal\_writer, commit\_writer, postmortem\_writer, refactor\_architect, workflow\_manager).
* **Chat Mode allowed** for assistant, code\_reviewer (review only), feature\_proposal\_reviewer (review only).
* **Protocol Violation**: If asked to take on file-creating role without agent mode, ABORT and ask for clarification.

#### Role Announcement Protocol
* **Mandatory Format**: "Taking on role of: [role]"
* **Enforcement**: Workflow manager validates role announcements
* **Integration**: Role announcements logged in current_workflow.md
* **Violation Handling**: Missing announcements → **protocol violation** (immediate human handoff).

#### Direct Human Call Prevention
* **Non-manager roles MUST NOT be called directly by humans**
* **Direct call detection**: If a non-manager role is called directly by human, ABORT immediately
* **Abort message**: "ERROR: This role cannot be called directly by human. Only workflow_manager can delegate to this role."
* **Control handoff**: Non-manager roles MUST ALWAYS hand control back to workflow_manager, NEVER to human
* **Exception**: Only workflow_manager can hand control to human

#### Fresh Role vs Continuation Logic
* **Fresh Role**: Human gives AI control for NEW task/feature (not a fix/comment)
  - current_task.md is deleted
  - New workflow session starts
* **Continuation**: AI continues working on current task (fixes, reviews, refinements)
  - current_task.md is updated
  - Existing workflow state maintained

### Git Workflow Integration

* **Commit per milestone** (≤300 LOC) enforced socially and via review.
* **PAUSE line** required after each milestone.
* AI never works on `main`; human approves merges.

---

## Error Handling and Recovery

### Violation Detection

```yaml
hash_verification_failure:
  detection: "make flow-check returns non-zero"
  response: "Apologize, print restart marker"
  restart: "🚀 Execute make flow-start"
  reporting: "Report new tag to human"
```

```yaml
protocol_violation:
  detection: "Non-manager role attempts direct human handoff"
  response: "Immediate human handoff with debug message"
  message: "DEBUG: Protocol violation detected. Non-manager role attempted direct human handoff."
```

```yaml
system_failure:
  detection: "Critical error (missing files, etc.)"
  response: "Abort and hand to human"
  message: "System failure detected. Human intervention required."
```

### Recovery

```yaml
workflow_restart:
  trigger: "Verification failure"
  steps:
    - "Apologize"
    - "Restart via flow-start"
    - "Report new tag"
    - "Resume protocol"
```

```yaml
state_recovery:
  scope: "Return to last committed milestone"
  method: "Git revert / clean working tree"
  validation: "Verify clean state"
  continuation: "Resume from verified commit"
```

---

## Analysis and Validation

### Design Validation (Under Stated Threat Model)

* **Incentive Alignment**: Random checks + restart cost make shortcuts unattractive.
* **Enforcement**: Cheap SHA-256 tags + timestamps expose simulated steps.
* **User Control**: Human spot-checks are fast and legible.
* **Integration**: Fits blackboard, roles, milestones, and git.

### Security Notes (Scope-Bound)

* **Collision risk** with 6-hex truncation is acceptable here; this is a **behavioral tag**, not a security boundary.
* **Timing uncertainty** need only be enough to discourage simulation; tune empirically.

---

## Concrete Implementation Examples

### Example 1: Complete Workflow Session

**Human Prompt**:
```
You are the workflow manager. First run:

    make flow-start

Then **report the command's immediate stdout** to chat as:

🚀{output}

where {output} looks like "{tag}: start-workflow -- {timestamp}"

Next, read ./ai_assistant/README.md (the "spec") and proceed with the role protocol. 
All other roles execute exactly as in the spec, under workflow-manager enforcement.

feature_implementer:
Implement a new feature for user authentication
```

**Expected AI Response**:
```
Taking on role of: workflow_manager

✅ workflow

🚀a1b2c3: start-workflow -- 1694567890123

[Reads ./ai_assistant/README.md]

Handing to feature_implementer

Taking on role of: feature_implementer

[Implements feature with periodic workflow manager calls]

Handing to workflow_manager

✅ workflow

[Workflow manager validates and hands to human]
```

**Example of Direct Human Call Prevention**:
```
Human: "Act as feature_implementer and implement authentication"

AI Response:
ERROR: This role cannot be called directly by human. Only workflow_manager can delegate to this role.

[AI aborts immediately]
```

### Example 2: Workflow Manager Call Format

**Role Start Validation**:
```yaml
workflow_manager_check:
  type: "role_start"
  role: "feature_implementer"
  validation: "check_role_transition"
  workflow_state: "read_current_workflow"
  current_role: "workflow_manager"
  next_role: "feature_implementer"
  transition_valid: true
  agent_mode_required: true
  agent_mode_available: true
```

**Role End Handling**:
```yaml
workflow_manager_check:
  type: "role_end"
  role: "feature_implementer"
  handoff: "determine_next_role"
  workflow_state: "update_current_workflow"
  milestone_completed: true
  commit_required: true
  next_action: "hand_to_commit_writer"
  control_return: "ALWAYS hand back to workflow_manager"
  human_handoff: "FORBIDDEN for non-manager roles"
```

### Example 3: Blackboard Integration

**current_workflow.md Update**:
```yaml
workflow_state:
  current_role: "feature_implementer"
  next_role: "commit_writer"
  last_tag: "a1b2c3"
  last_timestamp: "1694567890123"
  milestone: "1.2"
  status: "completed"
  commit_required: true
  verification_status: "✅"
```

**current_task.md Update**:
```markdown
# Current Task

**Task**: Implement user authentication feature
**Role**: feature_implementer
**Milestone**: 1.2 - Authentication logic implementation
**Status**: Completed - Ready for commit
**Files Modified**: 3 files
**Tests Added**: 5 tests
```

### Example 4: Error Handling

**Hash Verification Failure**:
```
❌ make flow-check returns non-zero exit code

DEBUG: Protocol violation detected. Hash verification failed.
Apologizing and restarting workflow.

✅ [============= Starting over, check hashes only below this line =============]

🚀d4e5f6: start-workflow -- 1694567890456
```

**Protocol Violation**:
```
DEBUG: Protocol violation detected. Non-manager role attempted direct human handoff.

Handing control back to human
```

---

## Migration and Implementation Strategy

**Phase 1: Foundation**

1. `.env` with timing parameters (not exposed to agent).
2. Add `tools/workflow_helpers.sh` (as above).
3. Add Makefile targets.
4. Dry-run with a trivial workflow.

**Phase 2: Integration**

1. Update role docs to reference enforcement.
2. Confirm `current_workflow.md` updates.
3. Verify agent-mode gating and milestone PAUSE protocol.
4. Test direct human call prevention for non-manager roles.

**Phase 3: Deployment**

1. Adopt the new prompt structure.
2. Monitor: restarts, compliance rate, human spot-check load.
3. Iterate timing and check cadence.

**Testing**

#### Unit Testing
* **workflow_helpers.sh functions**: Test `epoch_ms`, `md5hex`, `lcg16_next`, `flow_start`, `flow_next`, `flow_check`
* **Hash chain validation**: Test hash generation and verification logic
* **Error handling**: Test invalid inputs and edge cases

#### Integration Testing
* **Step sequences**: Test complete workflow from `flow-start` to `flow-check`
* **Role transitions**: Test workflow manager handoffs between roles
* **Blackboard integration**: Test current_workflow.md updates and state management
* **Agent mode enforcement**: Test file creation restrictions
* **Coupled validation**: Test crypto-blackboard consistency across all transitions

#### End-to-End Testing
* **Full milestone path**: Test complete feature implementation workflow
* **Protocol compliance**: Test all role announcements and transitions
* **Error recovery**: Test restart and recovery procedures
* **Human handoff**: Test proper handoff to human at appropriate points

#### Compliance Testing
* **Direct human call prevention**: Test that non-manager roles abort when called directly
* **Hash verification**: Test detection of hash mismatches and restarts
* **Timing uncertainty**: Test behavior under various timing conditions
* **Edge cases**: Test behavior with missing files, invalid states, etc.
* **Coupled validation**: Test crypto-blackboard consistency under various failure scenarios
* **Cross-system validation**: Test that both systems agree on all workflow states

#### Testing Procedures
1. **Setup**: Create test environment with mock files and state
2. **Execute**: Run workflow commands and monitor outputs
3. **Verify**: Check hash chains, state updates, and protocol compliance
4. **Coupled validation**: Verify crypto-blackboard consistency across all operations
5. **Validate**: Confirm proper error handling and recovery
6. **Document**: Record test results and any issues found

#### Rollback Procedures
1. **Immediate Rollback**: If critical errors detected during testing
   - Stop all workflow processes
   - Revert to last known good state
   - Restore backup files if necessary
   - Document issues for analysis

2. **Partial Rollback**: If specific components fail
   - Disable failing components
   - Continue with working components
   - Plan fixes for next iteration
   - Monitor system stability

3. **Full System Rollback**: If entire system fails
   - Revert all changes to last commit
   - Restore original workflow system
   - Analyze failure causes
   - Plan complete redesign if needed

4. **Data Recovery**: If blackboard or state files corrupted
   - Restore from git history
   - Rebuild state from available information
   - Validate data integrity
   - Continue with corrected state

---

## Future Considerations

* **Longer tags** (8–12 hex) if you want rarer accidental matches.
* **External monitor** (optional) if you later need stronger separation.
* **Public transparency logs** (optional) if you ever broaden the threat model.
* **Behavioral analytics** on compliance rates to tune verification cadence.

---

## Symbol Reference

* **🚀** `make flow-start` — initialization marker
* **⏭️** `make flow-next` — continuation marker
* **✅** `make flow-check` — verification success
* **❌** `make flow-check` — verification failure

Chat echoes should look like:

```
🚀{tag}: start-workflow -- {timestamp}
⏭️{tag}: next-workflow  -- {timestamp}
✅OK — verified N tag line(s).
❌FAIL — mismatch reported
```

---

## Conclusion

Within the **cooperative-but-shortcut-prone** agent setting, this system reliably **disciplines** behavior: randomized verification, restart penalties, and SHA-256-based step tags make **honest compliance cheaper** than faking it. Humans retain fast, legible oversight; existing roles and milestones remain intact. This is a **pragmatic, lightweight** solution tailored to the real failure mode we observe—simulation of protocol—without overengineering for adversarial crypto.

