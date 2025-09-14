# Workflow Simplification Plan

**Date**: 2025-01-27
**Author**: AI Assistant (feature_proposal_writer)
**Status**: Proposed
**Priority**: High

## Goal
Simplify the AI assistant workflow by removing the workflow manager system and crypto make functionality, making the workflow compatible with current SOTA LLM models while maintaining clear role definitions and human-in-the-loop control.

## Problem Statement
The current workflow definition in `./ai_assistant/README.md` and related files is well-designed but incompatible with current SOTA LLM models. State changes are not properly tracked, and the LLM gets confused by the complex workflow management system. The workflow manager role creates unnecessary complexity that prevents effective single-agent operation, and the crypto make functionality (`make flow-start`, `make flow-next`, `make flow-check`) adds overhead without providing value for single-agent workflows.

## RAG Context
N/A - This is a workflow architecture change, not a PINT integration feature.

## File Specification
**CRITICAL**: List ALL files that will be modified or created.

### Existing Files to Modify:
- `/workspaces/pylk/ai_assistant/README.md` - Update main workflow entry point
- `/workspaces/pylk/ai_assistant/roles/assistant.md` - Update role definition
- `/workspaces/pylk/ai_assistant/roles/code_reviewer.md` - Rename to reviewer.md and update
- `/workspaces/pylk/ai_assistant/roles/feature_implementer.md` - Rename to implementer.md and update
- `/workspaces/pylk/ai_assistant/roles/feature_proposal_writer.md` - Rename to proposal_writer.md and update
- `/workspaces/pylk/ai_assistant/roles/feature_proposal_reviewer.md` - Rename to proposal_reviewer.md and update
- `/workspaces/pylk/ai_assistant/roles/postmortem_writer.md` - Update role definition
- `/workspaces/pylk/ai_assistant/roles/refactor_architect.md` - Update role definition
- `/workspaces/pylk/ai_assistant/shared/workflow_rules.md` - Update to remove workflow manager references
- `/workspaces/pylk/ai_assistant/templates/feature_proposal.md` - Update template to remove workflow manager references
- `/workspaces/pylk/Makefile` - Remove flow-start, flow-next, flow-check targets
- `/workspaces/pylk/tools/workflow_helpers.sh` - Remove or simplify workflow helper functions

### New Files to Create:
- `/workspaces/pylk/ai_assistant/roles/reviewer.md` - Renamed from code_reviewer.md
- `/workspaces/pylk/ai_assistant/roles/implementer.md` - Renamed from feature_implementer.md
- `/workspaces/pylk/ai_assistant/roles/proposal_writer.md` - Renamed from feature_proposal_writer.md
- `/workspaces/pylk/ai_assistant/roles/proposal_reviewer.md` - Renamed from feature_proposal_reviewer.md

### Files to Delete:
- `/workspaces/pylk/ai_assistant/roles/workflow_manager.md` - Remove workflow manager role
- `/workspaces/pylk/ai_assistant/blackboard/current_workflow.md` - Remove workflow state management
- `/workspaces/pylk/ai_assistant/blackboard/workflow_state_examples.md` - Remove workflow examples

### Scope Control:
- **NO modifications** to files not listed above
- **Human approval required** for any changes to this list
- **Amendment protocol**: If additional files needed, human must approve amendment

## Git Workflow Requirements
**CRITICAL**: AI must follow this exact sequence:

1. **Check git status**: `git status --porcelain`
2. **Verify branch**: Ensure working on feature branch, not main
3. **Create feature branch**: `git checkout -b feat/workflow-simplification/remove-workflow-manager` if needed
4. **Clean working directory**: No uncommitted changes allowed
5. **Implement on feature branch**: Never work on main branch

## Workflow Manager Integration
**REMOVED**: All workflow manager integration will be eliminated. Roles will be called directly by the human, and each role will be self-contained without complex state management.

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
- Remove all workflow manager references
- Maintain YAML-type role descriptions
- Ensure all roles are self-contained

## Milestone Structure
- **Target**: 4 milestones for this workflow simplification
- **LOC limit**: Maximum 300 LOC per milestone (hard constraint)
- **Focus**: Each milestone should be a logical, testable unit of work

### Milestone 1: Remove Workflow Manager Role and State Management
- Delete `workflow_manager.md` role file
- Delete `current_workflow.md` and `workflow_state_examples.md` from blackboard
- Update `README.md` to remove ALL workflow manager references
- Update `workflow_rules.md` to remove ENTIRE workflow manager system (lines 38-44, 93-147)
- Search and remove ALL workflow manager references from documentation
- Remove "Workflow Manager System" section from workflow_rules.md
- Remove "Workflow Manager Requirements" section from workflow_rules.md
- Update all workflow manager references in shared files

### Milestone 2: Rename and Update Role Files
- Rename `code_reviewer.md` to `reviewer.md`
- Rename `feature_implementer.md` to `implementer.md`
- Rename `feature_proposal_writer.md` to `proposal_writer.md`
- Rename `feature_proposal_reviewer.md` to `proposal_reviewer.md`
- Remove ALL workflow manager calls from every role file (5-15 references per file)
- Remove "Hand to Workflow Manager" protocols from all roles
- Remove "Workflow Manager Integration" sections from all roles
- Update role transition protocols for direct human calling
- Remove workflow manager checkpoint calls from feature_implementer.md
- Remove workflow manager validation calls from all roles

### Milestone 3: Remove Crypto Make Functionality
- Remove `flow-start`, `flow-next`, `flow-check` targets from Makefile
- Update or remove `workflow_helpers.sh` functions
- Update help text to remove workflow-related targets
- Remove workflow helper references from .PHONY line
- Update any documentation that references these targets

### Milestone 4: Update Templates and Final Integration
- Update `feature_proposal.md` template to remove workflow manager integration section
- Remove workflow checkpoint specifications from templates
- Update ALL templates for direct role calling
- Comprehensive search and removal of remaining workflow manager references
- Update role files to ensure they are self-contained
- Verify all references to workflow management are removed
- Test that the simplified workflow works correctly

## Success Criteria
- All tests pass (`make full`)
- Code follows project standards
- Workflow manager system completely removed
- Crypto make functionality removed
- All roles are self-contained and can be called directly
- **ZERO references to workflow management remain** (verified by comprehensive search)
- Human can call roles directly without complex state management
- YAML-type role descriptions are maintained
- All duplicated requirements are in the `./ai_assistant/shared/` directory
- All role files updated to remove workflow manager calls
- All shared files updated to remove workflow manager sections
- All templates updated for direct role calling
- Comprehensive search confirms no workflow manager references remain

## Detailed Changes Required

### Role Renaming and Updates
1. **assistant.md** - Keep as is, remove workflow manager references (lines 22, 27, 30-37, 43-44)
2. **code_reviewer.md** → **reviewer.md** - Rename and remove workflow manager calls (lines 21, 26, 31-35, 40)
3. **feature_implementer.md** → **implementer.md** - Rename and remove workflow manager calls (lines 25, 29, 31, 35-36, 39-44, 49)
4. **feature_proposal_writer.md** → **proposal_writer.md** - Rename and remove workflow manager calls (lines 21, 25, 28, 31-36, 40, 90)
5. **feature_proposal_reviewer.md** → **proposal_reviewer.md** - Rename and remove workflow manager calls (lines 21, 25, 31-35, 40)
6. **postmortem_writer.md** - Update to remove workflow manager references (lines 22, 28, 31-34, 38, 49)
7. **refactor_architect.md** - Update to remove workflow manager references (lines 22, 28, 31-34, 38, 46)
8. **commit_writer.md** - Update to remove workflow manager references (lines 22, 28, 69-72, 76, 89)
9. **workflow_manager.md** - DELETE entirely

### Comprehensive Workflow Manager Reference Removal

#### **assistant.md** - Remove these references:
- Line 22: "Call workflow manager" - Validate role transition
- Line 27: "Call workflow manager" - Handle role completion
- Lines 30-37: Entire "Workflow Manager Integration" section
- Lines 43-44: "Hand to Workflow Manager" protocol

#### **code_reviewer.md** - Remove these references:
- Line 21: "Call workflow manager" - Validate role transition
- Line 26: "Call workflow manager" - Determine next role
- Lines 31-35: "Workflow Manager Integration" section
- Line 40: "Hand to Workflow Manager" protocol

#### **feature_implementer.md** - Remove these references:
- Line 25: "Call workflow manager" - Validate role transition
- Line 29: "Call workflow manager" - Validate implementation plan
- Line 31: "Call workflow manager" - Validate milestone progress
- Lines 35-36: "Call workflow manager" - Handle role completion
- Lines 39-44: "Workflow Manager Integration" section
- Line 49: "Hand to Workflow Manager" protocol

#### **feature_proposal_writer.md** - Remove these references:
- Line 21: "Call workflow manager" - Validate role transition
- Line 25: "Call workflow manager" - Validate context gathering
- Line 28: "Call workflow manager" - Handle role completion
- Lines 31-36: "Workflow Manager Integration" section
- Line 40: "Hand to Workflow Manager" protocol
- Line 90: "Handed to Workflow Manager for transition"

#### **feature_proposal_reviewer.md** - Remove these references:
- Line 21: "Call workflow manager" - Validate role transition
- Line 25: "Call workflow manager" - Determine next role
- Lines 31-35: "Workflow Manager Integration" section
- Line 40: "Hand to Workflow Manager" protocol

#### **postmortem_writer.md** - Remove these references:
- Line 22: "Call workflow manager" - Validate role transition
- Line 28: "Call workflow manager" - Handle role completion
- Lines 31-34: "Workflow Manager Integration" section
- Line 38: "Hand to Workflow Manager" protocol
- Line 49: "Handed to Workflow Manager for transition"

#### **refactor_architect.md** - Remove these references:
- Line 22: "Call workflow manager" - Validate role transition
- Line 28: "Call workflow manager" - Handle role completion
- Lines 31-34: "Workflow Manager Integration" section
- Line 38: "Hand to Workflow Manager" protocol
- Line 46: "Handed to Workflow Manager for transition"

#### **commit_writer.md** - Remove these references:
- Line 22: "Call workflow manager" - Validate role transition
- Line 28: "Call workflow manager" - Handle role completion
- Lines 69-72: "Workflow Manager Integration" section
- Line 76: "Hand to Workflow Manager" protocol
- Line 89: "Handed to Workflow Manager for transition"

### Shared Files Workflow Manager Reference Removal

#### **workflow_rules.md** - Remove these sections:
- Lines 36: "current_workflow.md" reference in Blackboard System
- Lines 38-44: Entire "Workflow Manager System" section
- Lines 73: "All role activations must go through workflow manager"
- Lines 93-147: Entire "Workflow Manager Requirements" section
- All references to workflow manager validation, checkpoints, and transitions

#### **feature_proposal.md template** - Remove these sections:
- Lines 40-66: Entire "Workflow Manager Integration" section
- Lines 41-49: "Workflow Checkpoints" section
- Lines 51-66: "Workflow Checkpoint Specifications" section
- Line 71: "Call workflow manager" in milestone pause protocol

### Shared Directory Consolidation
- Move all duplicated requirements to `./ai_assistant/shared/` directory
- Ensure role files reference shared requirements instead of duplicating them
- Update all role files to use shared requirements

### Makefile Cleanup
- Remove `flow-start` target (lines 218-221)
- Remove `flow-next` target (lines 223-226)
- Remove `flow-check` target (lines 228-230)
- Remove workflow helper references from .PHONY line
- Update help text to remove workflow-related targets

### Template Updates
- Update `feature_proposal.md` template to remove workflow manager integration section
- Remove workflow checkpoint specifications
- Simplify to focus on direct role calling

### Blackboard Cleanup
- Delete `current_workflow.md`
- Delete `workflow_state_examples.md`
- Keep other blackboard files as they contain useful architectural information

### Comprehensive Search and Verification
- Search entire codebase for "workflow manager" references (case insensitive)
- Search for "workflow_manager" references (case insensitive)
- Search for "Hand to Workflow Manager" references
- Search for "Call workflow manager" references
- Search for "workflow manager integration" references
- Search for "workflow manager requirements" references
- Verify no workflow manager references remain in any file
- Update any documentation that references workflow management

## Benefits of Simplification
1. **LLM Compatibility**: Single-agent workflows work better with current SOTA models
2. **Reduced Complexity**: No complex state management or workflow coordination
3. **Human Control**: Human stays in the loop more frequently, preventing confusion
4. **Maintainability**: Simpler system is easier to understand and maintain
5. **Flexibility**: Roles can be called independently without workflow constraints
6. **Clarity**: Clear role definitions without workflow management overhead

## Risk Mitigation
- **Role Confusion**: Clear role definitions and naming prevent confusion
- **Lost Functionality**: All essential functionality preserved in simplified form
- **Human Overhead**: Human involvement increases but provides better control
- **Testing**: Comprehensive testing ensures no functionality is lost

## Review Feedback Integration
This proposal has been updated based on comprehensive review feedback that identified critical gaps:

### **Critical Issues Addressed**:
1. **Comprehensive Role File Updates**: Added detailed line-by-line removal of workflow manager references from all 8 role files
2. **Shared Files Cleanup**: Added specific removal of entire workflow manager sections from workflow_rules.md and feature_proposal.md template
3. **Comprehensive Search**: Added systematic search and verification to ensure zero workflow manager references remain
4. **Enhanced Milestones**: Expanded each milestone to include specific workflow manager reference removal tasks
5. **Detailed Success Criteria**: Added verification requirements to ensure complete cleanup

### **Reviewer Findings Integrated**:
- **Every single role file** contains 5-15 workflow manager references that must be removed
- **Shared files** contain entire sections dedicated to workflow management
- **Templates** contain workflow manager integration sections
- **Comprehensive search** required to identify all remaining references

### **Proposal Completeness**:
- ✅ All role files identified with specific line numbers for workflow manager removal
- ✅ Shared files identified with specific sections to remove
- ✅ Templates identified for workflow manager reference removal
- ✅ Comprehensive search and verification process defined
- ✅ Enhanced milestone structure with specific cleanup tasks
- ✅ Detailed success criteria with verification requirements
