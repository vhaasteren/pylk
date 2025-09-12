# Feature Proposal: Workflow Documentation Restructure

**Date**: 2025-09-12  
**Author**: AI Assistant  
**Status**: Proposed  
**Priority**: High  

## Goal

Restructure the entire workflow documentation system to provide complete, coherent context for AI sessions, eliminate fragmented memory sources, and establish a systematic approach to role-based collaboration.

## Problem Statement

The current workflow documentation is fragmented across multiple directories with inconsistent purposes:
- `./prompts/shared/` - Basic rules
- `./blackboard/` - Mixed design docs and postmortems  
- `./prompts/log/` - Feature logs
- `./prompts/log/historical/` - Old logs
- `./prompts/log/implemented/` - Completed features
- `./prompts/log/successful_patterns/` - Patterns
- `./prompts/log/amendments/` - Amendments

**Key Issues:**
1. **Fragmented Memory**: AI loses context when starting fresh
2. **Inconsistent Role Definitions**: No clear dependencies or requirements
3. **Missing Project Context**: No single source of truth for project state
4. **Role Confusion**: No clear "assistant" role or compatibility matrix
5. **Documentation Chaos**: Multiple overlapping purposes for similar content

## RAG Context

### Current Workflow Learnings
- **Milestone Pause Protocol**: AI must actually stop and wait for human approval
- **Git Branch Hygiene**: Always work on feature branches, never main
- **Blackboard System**: AI needs persistent memory across sessions
- **Role-Based Architecture**: Different tasks require different "hats"
- **Testing-First Approach**: Comprehensive testing before complex features
- **Architectural Analysis**: Deep postmortem analysis when debugging fails

### Current Documentation Structure
```
./prompts/
├── roles/           # Role definitions (inconsistent format)
├── shared/          # Basic workflow rules
├── templates/       # Some templates
└── log/            # Mixed purposes (logs, historical, implemented, etc.)

./blackboard/        # Mixed design docs and postmortems
```

### Key Workflow Principles Established
1. **Protocol Adherence**: AI must follow protocols exactly
2. **Human Control**: Humans make decisions, AI executes within constraints
3. **Persistent Memory**: Blackboard system maintains context across sessions
4. **Testing First**: Comprehensive testing infrastructure before complex features
5. **Structured Debugging**: Systematic approach to problem-solving
6. **Architectural Thinking**: Deep analysis when simple fixes fail
7. **Iterative Refinement**: Continuous improvement of workflow itself

## Proposed Solution

### 1. Minimal Entry Point (`./ai_assistant/README.md`)
**Purpose**: Simple direction to role documents with workflow versioning
**Content**: Instructions to read role documents, fail-safe behavior, workflow version
**Usage**: AI starts here, determines role, reads appropriate role document

### 2. Unified Documentation Structure
```
./ai_assistant/
├── README.md                           # Minimal entry point with workflow version
├── roles/                              # AI role definitions with YAML headers
│   ├── assistant.md                    # General assistant role for chores
│   ├── feature_proposal_writer.md      # Feature proposal creation
│   ├── feature_implementer.md          # Feature implementation
│   ├── feature_proposal_reviewer.md    # Feature proposal review and validation
│   ├── code_reviewer.md                # Code review and quality
│   ├── commit_writer.md                # Git commit management
│   ├── postmortem_writer.md            # Failure analysis and lessons
│   └── refactor_architect.md           # Architectural refactoring
├── shared/                             # Immutable workflow rules
│   ├── project_context.md              # Complete project state and history
│   ├── workflow_rules.md               # Core workflow protocols
│   ├── git_workflow.md                 # Git-specific protocols
│   └── milestone_pause.md              # Milestone pause protocol
├── templates/                          # Reusable templates
│   ├── feature_proposal.md             # Feature proposal template
│   ├── milestone_summary.md            # Milestone completion template
│   └── postmortem_template.md          # Postmortem analysis template
└── prompts/                            # Workflow-managed prompts
    ├── active/                         # Currently executing prompt (only one)
    ├── proposed/                       # Under construction/writing
    ├── completed_features/             # Successfully completed features
    ├── failed_attempts/                # Failed features with lessons
    └── historical/                     # Pre-modern workflow documentation
```

### 3. AI-First Blackboard System
```
./ai_assistant/blackboard/       # AI memory system (AI updates, human readable)
├── index.md                     # Blackboard index (max 10 lines, AI reads first)
├── architecture_notes.md        # Architecture addendums and hints (AI updates)
└── blackboard_template_entry.md # Suggested format for new entries (can deviate)
```

**Blackboard Index Protocol**:
- **Max 10 lines** - Prevents context flooding
- **AI reads first** - Determines what additional files needed
- **Need-to-know basis** - Only load specific files when relevant
- **Extension protocol** - AI can request human to increase limit if necessary
- **Compact format** - Crisp, short descriptions only

### 3.1 Blackboard Index Content
**Exact content of `./ai_assistant/blackboard/index.md`**:

```markdown
# Blackboard Index

**architecture_notes.md** - Architecture addendums, patterns, constraints
**blackboard_template_entry.md** - Suggested format for new entries (can deviate)
**Extension protocol**: Request human approval to add new files beyond this limit
```

### 3.2 Blackboard Entry Template
**Exact content of `./ai_assistant/blackboard/blackboard_template_entry.md`**:

```markdown
# [Topic Name]

[Fact 1]
[Fact 2]
[Fact 3]

[Code pattern or architectural hint]
[Important constraint or pitfall to avoid]
[Reference to specific file/function if relevant]
```

**Template Benefits**:
- **Pure facts** - No project management overhead
- **AI-focused** - Optimized for AI consumption, not human reading
- **Crisp and short** - Only essential information
- **Knowledge fragments** - Architectural hints, patterns, constraints
- **No timestamps** - Information is either current or deleted
- **No status tracking** - Either relevant or not

### 3.2 AI Blackboard Usage Protocol
**When AI updates blackboard**:
1. **Add new facts** - When discovering important architectural information
2. **Update existing facts** - When information changes or becomes more precise
3. **Delete obsolete facts** - When information is no longer relevant
4. **Keep it simple** - Just facts, patterns, constraints, pitfalls

**When AI reads blackboard**:
1. **Start with index** - Determine what knowledge fragments are relevant
2. **Read selectively** - Only load files needed for current implementation
3. **Use for context** - Apply architectural hints and avoid known pitfalls
4. **No maintenance needed** - Information is either current or deleted

**Blackboard Content Examples**:
- **Architectural patterns** - "Use Qt signals for widget communication"
- **Code constraints** - "Never call update() directly, use requestUpdate()"
- **Pitfall warnings** - "Avoid circular signal connections in plk_view.py"
- **File references** - "Main signal handling logic is in widgets/plk_view.py:200-300"

### 4. Enhanced Role Definition Format
Every role must have YAML header with:
- **role**: Role name
- **purpose**: One-sentence purpose
- **mode**: agent|conversational|both
- **workflow_version**: Version from README.md
- **requires**: List of required files (entry point always first)
- **dependencies**: Prerequisites
- **outputs**: What this role produces
- **blackboard_updates**: Which blackboard files to update
- **constraints**: Limitations and boundaries

### 5. Simple AI Session Startup Protocol
Every AI session:
1. **Read entry point** (`./ai_assistant/README.md`) - minimal direction
2. **Determine role** based on human request
3. **Announce role**: Print "Taking on role of: _role_" clearly formatted
4. **Read role document** from `./ai_assistant/roles/`
5. **Read blackboard index** (`./ai_assistant/blackboard/index.md`) - need-to-know basis
6. **Proceed with role-specific workflow**
7. **If unclear**: Abort and hand control back to human

### 6. Role Compatibility Matrix
| Role | Agent Mode | Conversational Mode | Updates Blackboard | Git Access |
|------|------------|-------------------|-------------------|------------|
| Assistant | ✅ | ✅ | ✅ | ❌ |
| Feature Proposal Writer | ✅ | ❌ | ✅ | ❌ |
| Feature Implementer | ✅ | ❌ | ✅ | ❌ |
| Feature Proposal Reviewer | ✅ | ❌ | ✅ | ❌ |
| Code Reviewer | ✅ | ✅ | ✅ | ❌ |
| Commit Writer | ✅ | ❌ | ✅ | ✅ |
| Postmortem Writer | ✅ | ✅ | ✅ | ❌ |
| Refactor Architect | ❌ | ✅ | ✅ | ❌ |

### 7. Role Process Flows and Requirements

#### 7.1 Mandatory Role Elements
Every role definition MUST include:
- **YAML header** with version, requires, outputs
- **Definition of Done** - Clear criteria for completion
- **Process/Protocol flow** - Step-by-step workflow
- **Role announcement** - "Taking on role of: _role_" format

#### 7.2 Standard Process Flows
**Note**: Complete workflows are deduced from individual role definitions. These are examples of key decision points.

**Feature Proposal Review Flow**:
1. **Feature Proposal Reviewer** → Reviews feature proposal
2. **If missing RAG context**: Request human to provide RAG context
3. **If incomplete proposal**: Back to Prompt Engineer
4. **If complete proposal**: Hand control back to human

**Code Review Flow**:
1. **Code Reviewer** → Reviews changes
2. **If BLOCKING issues**: Back to Feature Implementer
3. **If no BLOCKING issues**: Milestone complete, hand to human

**Postmortem Flow**:
1. **Postmortem Writer** → Analyzes failure
2. **Creates amendment** → Updates rules/patterns
3. **Updates blackboard** → Records lessons learned
4. **Hand control back to human**

#### 7.3 Definition of Done Requirements
Every role must have clear Definition of Done criteria:
- **Code Reviewer**: BLOCKING vs non-blocking issues clearly defined
- **Feature Implementer**: Tests, quality gates, milestone completion
- **Feature Proposal Reviewer**: Complete proposal validation, RAG context assessment
- **Feature Proposal Writer**: Clear goal, context, success criteria
- **Commit Writer**: Conventional commit format, testing notes
- **Postmortem Writer**: Amendment format, pattern extraction

## Implementation Plan

### Milestone 1: Foundation Setup
- Create new directory structure
- Create minimal entry point document (`./ai_assistant/README.md`)
- Create project context document (`./ai_assistant/shared/project_context.md`)
- Set up blackboard as AI-first memory system (`./ai_assistant/blackboard/`)
- Create blackboard index with 10-line limit and extension protocol

### Milestone 2: Role Definition Updates
- Update all existing role definitions with YAML headers
- Add entry point requirement to all roles
- Add role announcement requirement ("Taking on role of: _role_")
- Add Definition of Done to all roles
- Add process/protocol flow to all roles
- Create new assistant role
- Define role compatibility matrix

#### 2.1 Role Updates Required
**All existing roles need**:
- **Role announcement** at start of each session
- **Process flow** clearly defined
- **Definition of Done** criteria
- **YAML header** with workflow_version field
- **Blackboard index** in requires list

**Specific role updates**:
- **Feature Implementer**: Add process flow for milestone → code review cycle
- **Feature Proposal Reviewer**: Create new role for proposal validation and RAG assessment
- **Code Reviewer**: Add decision flow (back to implementer vs complete)
- **Feature Proposal Writer**: Add process flow for proposal creation
- **Commit Writer**: Add process flow for commit creation
- **Postmortem Writer**: Add process flow for amendment creation
- **Remove RAG Question**: RAG tools not available in dev container

#### 2.2 Feature Proposal Reviewer Role Details
**Purpose**: Review and validate feature proposals before implementation
**Key Responsibilities**:
- **Validate completeness** - All required information present
- **Assess RAG needs** - Determine if external RAG context required (PINT, etc.)
- **Check proposal quality** - Clear goals, milestones, success criteria
- **Ensure implementation readiness** - All context needed by Feature Implementer

**Process Flow**:
1. **Review feature proposal** for completeness
2. **Check for missing RAG context** (PINT integration, external packages)
3. **Validate proposal structure** (milestones, success criteria, constraints)
4. **Decision point**:
   - **Missing RAG context**: Request human to provide RAG context
   - **Incomplete proposal**: Back to Prompt Engineer
   - **Complete proposal**: Hand control back to human

**Definition of Done**:
- [ ] All required information present in proposal
- [ ] RAG context needs assessed (external packages identified)
- [ ] Proposal structure validated (milestones, criteria, constraints)
- [ ] Implementation readiness confirmed
- [ ] Clear decision made (proceed, back to engineer, or request RAG)

#### 2.3 Workflow Implementation Verification
**All roles must implement correct workflow**:
- **Feature Proposal Writer**: Creates proposal → Hand to Feature Proposal Reviewer
- **Feature Proposal Reviewer**: Reviews proposal → Hand to human OR back to Feature Proposal Writer
- **Feature Implementer**: Implements milestone → Hand to Code Reviewer
- **Code Reviewer**: Reviews implementation → Hand to human OR back to Feature Implementer
- **Commit Writer**: Creates commit → Hand to human
- **Postmortem Writer**: Analyzes failure → Hand to human
- **Refactor Architect**: Conversational only → Hand to human

**Key principle**: Human always receives control after each role completes its work, except for internal role-to-role handoffs (Feature Implementer → Code Reviewer).

### Milestone 3: Content Migration
- Migrate existing content to appropriate ai_assistant/prompts/ locations
- Consolidate fragmented documentation
- Move historical content to ai_assistant/prompts/historical/
- Update all cross-references

### Milestone 4: Protocol Implementation and Testing
- Implement AI session startup protocol
- Create blackboard maintenance protocol with index-based access
- Test context loading across all roles
- Validate role compatibility
- Test with simple assistant tasks to validate complete context loading
- Document lessons learned and refine based on experience

#### 4.1 Testing Approach
**Context Loading Tests**:
- **Role startup test**: Verify each role loads all required documents
- **Blackboard index test**: Confirm AI reads index and loads only needed files
- **Workflow version test**: Ensure all roles reference correct workflow version
- **Missing file test**: Verify graceful handling when required files missing

**Role Compatibility Tests**:
- **Agent mode test**: Verify roles with agent mode can execute complex tasks
- **Conversational mode test**: Verify roles with conversational mode work for discussion
- **Blackboard update test**: Confirm roles update blackboard appropriately
- **Git access test**: Verify only Commit Writer has git access

**Integration Tests**:
- **Simple assistant task**: Test basic assistant functionality
- **Role handoff test**: Verify proper handoff between roles
- **Human control test**: Confirm human receives control at appropriate points
- **Error handling test**: Verify graceful failure when roles unclear

**Testing Method**:
- **Manual testing**: Human tests each role with simple tasks
- **Context verification**: Check that all required information is loaded
- **Workflow validation**: Confirm proper role transitions
- **Documentation review**: Ensure all roles have required elements

## Success Criteria

1. **Complete Context**: Every role has all necessary information from startup
2. **Clear Boundaries**: No confusion about what each role can do
3. **Systematic Memory**: All project knowledge in structured, AI-updatable format
4. **Role Clarity**: Always know what role AI is in and what it can do
5. **Maintainable**: Easy to update and extend as we learn
6. **Consistent**: All roles follow same startup and maintenance protocols

## Constraints

- **Preserve existing functionality**: Don't break current workflow
- **Maintain human readability**: Blackboard is AI-first but human-readable
- **Keep it simple**: Avoid over-engineering the structure
- **Test thoroughly**: Validate with real AI sessions before finalizing

## Dependencies

- Current workflow documentation analysis
- Understanding of AI session startup requirements
- Knowledge of role-based collaboration patterns
- Experience with blackboard system usage

## Risks

- **Over-complexity**: Risk of making system too complicated
- **Context loss**: Risk of losing important existing context
- **Role confusion**: Risk of creating more confusion than clarity
- **Maintenance burden**: Risk of creating too much maintenance overhead

## Future Considerations

- **Extensibility**: Structure should accommodate new roles and patterns
- **Versioning**: Consider versioning for workflow evolution
- **Automation**: Potential for automated context loading
- **Integration**: Consider integration with other project tools

---

**Note**: This feature proposal consolidates all workflow learnings from extensive collaboration and aims to create a systematic, coherent approach to AI-human collaboration that eliminates context loss and role confusion.
