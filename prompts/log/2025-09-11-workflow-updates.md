# Workflow Protocol Updates - Implementation

## Date: 2025-01-27
## Purpose: Fix protocol violations and enhance workflow enforcement

### 1. Enhanced Git Workflow Protocol

**File to Update:** `prompts/shared/rules.md`

**Section to Replace:** "Pre-Implementation Git Check (MANDATORY)" (lines 64-73)

**New Content:**
```markdown
### Pre-Implementation Git Workflow (MANDATORY)

#### Step 1: Git Status Check
**CRITICAL**: Before making ANY file modifications, check git status:
```bash
git status --porcelain
```

#### Step 2: Branch Verification and Creation
**CRITICAL**: Verify current branch and create feature branch if needed:
```bash
# Check current branch
git branch --show-current

# If on main branch, create feature branch
git checkout -b feat/<name>/<slug>

# If on feature branch, verify it's appropriate for the work
```

#### Step 3: Clean Working Directory
- **If output is empty**: Proceed with implementation
- **If output contains files**: ABORT and ask human to clean up git tree
- **Human must**: Commit, stash, or discard changes before implementation starts

#### Step 4: Feature Branch Naming Convention
- **Format**: `feat/<feature-name>/<short-slug>`
- **Examples**: 
  - `feat/mock-pulsar-testing/mock-data`
  - `feat/signal-fixes/selection-events`
  - `feat/plotting-enhancements/zoom-pan`

#### Step 5: Implementation on Feature Branch
- **NEVER work on main branch** for feature development
- **Always work on feature branch** created in Step 2
- **Commit changes** to feature branch as work progresses

#### Step 6: Emergency Protocol
- **If main branch changes**: AI must rebase feature branch
- **If conflicts arise**: AI must resolve with human guidance
- **If feature needs to be abandoned**: Human can delete feature branch
```

### 2. Enhanced Milestone Pause Protocol

**File to Update:** `prompts/shared/rules.md`

**Section to Replace:** "PAUSE Line (Non-Negotiable)" (lines 7-26)

**New Content:**
```markdown
### Milestone Pause Protocol (MANDATORY)

#### Step 1: Milestone Completion
**Every milestone MUST end with this exact line:**
```
PAUSE: Milestone complete. Run `make fast` to verify, then continue.
```

#### Step 2: AI Actions After PAUSE
**CRITICAL: AI MUST ACTUALLY STOP AND WAIT**
- **AI runs `make fast`** automatically to verify changes
- **AI then STOPS and WAITS** for human response
- **AI does NOT continue** to the next milestone automatically
- **AI provides summary** of what was accomplished in the milestone

#### Step 3: Human Actions After PAUSE
- **Human runs the actual app** to test functionality
- **Human may run additional tests** as needed
- **Human inspects code changes** for quality and correctness
- **Human decides** whether to continue or request amendments

#### Step 4: Continuation Protocol
- **Only after human approval** does AI continue to next milestone
- **Human must explicitly say "continue"** or similar
- **AI must acknowledge** human approval before proceeding

#### Step 5: Amendment Protocol
- **If human requests changes**: AI implements amendments
- **After amendments**: AI runs `make fast` again
- **After green**: AI waits for human approval again
- **Only then**: AI may continue to next milestone

#### Step 6: Milestone Summary Format
**AI must provide this summary after each PAUSE:**
```markdown
## Milestone X Complete

### What Was Implemented
- [List of specific changes made]
- [Files created/modified]
- [Key functionality added]

### Verification Status
- [ ] `make fast` passes
- [ ] Code compiles without errors
- [ ] Basic functionality works
- [ ] No obvious bugs introduced

### Next Steps
- [Brief description of next milestone]
- [Expected deliverables]

### Human Action Required
- [ ] Test the application
- [ ] Review code changes
- [ ] Approve continuation or request amendments
```
```

### 3. Enhanced Prompt Engineer Role

**File to Update:** `prompts/roles/prompt_engineer.md`

**Section to Add:** After line 60 (after "Git workflow requirements")

**New Content:**
```markdown
### 4. Git Workflow Integration
- **CRITICAL**: Include git workflow requirements in every prompt
- **Feature branch creation**: Must be specified in prompt
- **Branch naming**: Use `feat/<name>/<slug>` format
- **Pre-implementation check**: AI must verify git status first
- **Implementation isolation**: AI must work only on feature branch

### 5. Milestone Structure Requirements
- **PAUSE enforcement**: Every milestone must end with PAUSE line
- **Human validation**: Each milestone requires human approval
- **Incremental testing**: Human tests after each milestone
- **Amendment support**: Human can request changes between milestones
```

**Section to Update:** "Feature Implementation Prompt" template (lines 83-127)

**Add after line 102:**
```markdown
## Git Workflow Requirements
**CRITICAL**: AI must follow this exact sequence:

1. **Check git status**: `git status --porcelain`
2. **Verify branch**: Ensure working on feature branch, not main
3. **Create feature branch**: `git checkout -b feat/<name>/<slug>` if needed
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
```

### 4. New Template: Git Workflow Reference

**File to Create:** `prompts/templates/git-workflow.md`

**Content:**
```markdown
# Git Workflow Reference Template

## Pre-Implementation Checklist
- [ ] Check git status: `git status --porcelain`
- [ ] Verify current branch: `git branch --show-current`
- [ ] Create feature branch if needed: `git checkout -b feat/<name>/<slug>`
- [ ] Ensure clean working directory
- [ ] Confirm working on feature branch, not main

## Feature Branch Naming
- **Format**: `feat/<feature-name>/<short-slug>`
- **Examples**:
  - `feat/mock-pulsar-testing/mock-data`
  - `feat/signal-fixes/selection-events`
  - `feat/plotting-enhancements/zoom-pan`

## Implementation Protocol
- **Work only on feature branch**
- **Commit changes regularly**
- **Follow milestone pause protocol**
- **Wait for human approval between milestones**

## Emergency Procedures
- **Main branch changes**: Rebase feature branch
- **Conflicts**: Resolve with human guidance
- **Feature abandonment**: Human can delete branch
```

### 5. New Template: Milestone Pause Reference

**File to Create:** `prompts/templates/milestone-pause.md`

**Content:**
```markdown
# Milestone Pause Protocol Reference

## AI Actions (MANDATORY)
1. **Complete milestone implementation**
2. **Run verification**: `make fast`
3. **Add PAUSE line**: "PAUSE: Milestone complete. Run `make fast` to verify, then continue."
4. **Provide milestone summary** using standard format
5. **STOP AND WAIT** for human response

## Human Actions (REQUIRED)
1. **Test the application** to verify functionality
2. **Review code changes** for quality
3. **Run additional tests** if needed
4. **Approve continuation** or request amendments
5. **Provide explicit approval** to continue

## Milestone Summary Format
```markdown
## Milestone X Complete

### What Was Implemented
- [List of specific changes made]
- [Files created/modified]
- [Key functionality added]

### Verification Status
- [ ] `make fast` passes
- [ ] Code compiles without errors
- [ ] Basic functionality works
- [ ] No obvious bugs introduced

### Next Steps
- [Brief description of next milestone]
- [Expected deliverables]

### Human Action Required
- [ ] Test the application
- [ ] Review code changes
- [ ] Approve continuation or request amendments
```

## Amendment Protocol
- **If human requests changes**: Implement amendments
- **After amendments**: Run `make fast` again
- **After green**: Wait for human approval again
- **Only then**: Continue to next milestone
```

## Implementation Checklist

### Phase 1: Update Core Documentation
- [ ] Update `prompts/shared/rules.md` with enhanced git workflow
- [ ] Update `prompts/shared/rules.md` with enhanced pause protocol
- [ ] Update `prompts/roles/prompt_engineer.md` with git integration
- [ ] Update `prompts/roles/prompt_engineer.md` with pause requirements

### Phase 2: Create New Templates
- [ ] Create `prompts/templates/git-workflow.md`
- [ ] Create `prompts/templates/milestone-pause.md`

### Phase 3: Test Enhanced Workflow
- [ ] Test git workflow with simple feature
- [ ] Test milestone pause protocol
- [ ] Verify human approval process works

### Phase 4: Apply to Mock Pulsar Feature
- [ ] Create proper feature branch for mock pulsar
- [ ] Re-implement with proper milestone structure
- [ ] Follow enhanced pause protocol

## Success Criteria

### Git Workflow Success
- [ ] AI always checks git status before implementation
- [ ] AI always works on feature branches, never main
- [ ] AI creates appropriate feature branch names
- [ ] Human can easily track feature development

### Milestone Pause Success
- [ ] AI stops after each milestone
- [ ] AI runs `make fast` and waits for human approval
- [ ] Human can test and validate each milestone
- [ ] Human has full control over continuation

### Process Improvement Success
- [ ] No more protocol violations
- [ ] Clear separation between AI and human responsibilities
- [ ] Better code quality through incremental validation
- [ ] Improved collaboration between AI and human
