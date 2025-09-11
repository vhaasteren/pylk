# Feature Kickoff Template

> **For Human Use**: Use this template when prompting the AI for new features.  
> **AI Role**: The AI will act as `feature_implementer.md` to implement the feature.

## Goal
{goal}

## Context
- **RAG Context**: {rag_dump}
- **Constraints**: Follow prompts/shared/rules.md
- **Architecture**: MVC pattern with Qt signals/slots

## Deliverables
1. **Short plan** (steps + risks)
2. **Direct file modifications** (no diffs)
3. **Tests** (unit for models/controllers, integration for UI)
4. **Post-merge follow-ups** (bullets)

## Milestone Structure
- **Prompt Engineer decides milestone count** based on feature complexity
- **Maximum 300 LOC per milestone** (hard constraint)
- **End each milestone with PAUSE line** (see shared/rules.md for details)
- **Run `make fast` after each milestone**
- **Typical range**: 2-6 milestones (simple to complex features)

**For architectural changes:**
- App may be in unusable state between milestones (acceptable with prior approval)
- Tests may fail temporarily during refactoring (acceptable with prior approval)
- Human should verify each milestone before proceeding

## Success Criteria
- Code follows MVC pattern (no PINT in widgets)
- All tests pass (`make full`)
- Pre-commit hooks pass
- CHANGELOG.md updated for user-facing changes
