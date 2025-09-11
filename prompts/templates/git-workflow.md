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

## Git Commands Reference

### Pre-Implementation
```bash
# Check git status
git status --porcelain

# Check current branch
git branch --show-current

# Create feature branch
git checkout -b feat/<name>/<slug>
```

### During Implementation
```bash
# Add changes
git add <files>

# Commit changes
git commit -m "feat: <description>"

# Check status
git status
```

### Emergency Procedures
```bash
# Rebase on main
git checkout main
git pull
git checkout feat/<name>/<slug>
git rebase main

# Resolve conflicts (if any)
# Edit conflicted files
git add <resolved-files>
git rebase --continue
```

## Best Practices
- **Always work on feature branches**
- **Never work directly on main**
- **Commit frequently with clear messages**
- **Use conventional commit format**
- **Keep commits atomic and focused**
- **Test before committing**
