# Feature: X11 Forwarding Detection and User-Friendly Error Handling

## Goal

Implement automatic detection of X11 forwarding issues in the devcontainer environment and provide user-friendly error messages with interactive terminal-based fixes. This will help users resolve the common "xhost +localhost" requirement without needing to manually diagnose GUI display problems.

## Context

### Current Problem
- Users need to run `xhost +localhost` after every reboot to enable GUI display in devcontainer
- No detection or helpful error messages when X11 forwarding fails
- Users must manually diagnose and fix the issue
- Poor user experience for a common setup requirement

### RAG Context
The current `pylk/app.py` has basic Qt configuration but no X11 forwarding detection. The app assumes X11 forwarding is working and fails silently or with cryptic errors when it's not available.

### Git Workflow
- Human will create feature branch before implementation starts
- Feature Implementer works on existing branch
- Feature Implementer proposes git commands for human approval
- Human approves git operations (AI has no git execution permissions)
- Branch naming: `feat/<name>/x11-forwarding-detection`

### Constraints
- Follow prompts/shared/rules.md
- Maximum 300 LOC per milestone
- End each milestone with PAUSE line
- Include tests for all new functionality
- Terminal-based interaction (no GUI available when X11 fails)
- Default to 'N' for security (don't auto-execute xhost)
- Work only in containerized environments

## Deliverables

1. **Short plan** (steps + risks)
2. **Direct file modifications** (using tools to create/modify files directly)
3. **Tests** (unit for detection logic, integration for user interaction)
4. **Post-merge follow-ups** (bullets)

## CRITICAL: Implementation Requirements
- **ALWAYS use available tools** (write, search_replace, MultiEdit) to modify files
- **NEVER output code in chat** - this is not implementation
- **Create new files** using the write tool
- **Modify existing files** using search_replace or MultiEdit tools
- **The Feature Implementer has agent permissions** and should use them

## Milestone Structure

### Milestone 1: X11 Detection Logic
- **Use write tool** to create `pylk/core/x11_detection.py` with detection functions
- Implement `check_x11_forwarding()` and `check_xhost_permission()`
- Add helper functions for subprocess calls and error handling
- **Use write tool** to create unit tests for detection logic

### Milestone 2: User Interaction System
- **Use write tool** to create `pylk/core/user_interaction.py` with terminal-based prompts
- Implement `prompt_x11_fix()` with [y/N] input handling
- Add `execute_xhost_fix()` function with proper error handling
- **Use write tool** to create tests for user interaction functions

### Milestone 3: Integration with App
- **Use search_replace tool** to update `pylk/app.py` to call X11 detection before QApplication creation
- Add graceful error handling and user-friendly messages
- Implement fallback behavior when X11 detection fails
- Test integration in devcontainer environment

### Milestone 4: Documentation and Polish
- **Use search_replace tool** to update README.md with X11 forwarding troubleshooting section
- Add helpful error messages and recovery instructions
- **Use search_replace tool** to update CHANGELOG.md with new feature
- Final testing and user experience validation

## Success Criteria

- X11 forwarding issues are automatically detected
- Users get clear, actionable error messages
- Interactive terminal-based fix option works correctly
- No false positives in non-containerized environments
- All tests pass (`make full`)
- Documentation updated with troubleshooting steps
- CHANGELOG.md updated for user-facing changes

## Risk Assessment

- **Low risk**: Detection logic is straightforward
- **Medium risk**: Subprocess calls and user interaction can be tricky
- **Mitigation**: Comprehensive testing and graceful fallbacks
- **Security consideration**: Default to 'N' to prevent auto-execution

## Technical Requirements

### Detection Functions
```python
def check_x11_forwarding() -> bool:
    """Check if X11 forwarding is working from within the container."""
    
def check_xhost_permission() -> bool:
    """Check if localhost is allowed to connect to X11."""
    
def is_containerized_environment() -> bool:
    """Check if running in a containerized environment."""
```

### User Interaction Functions
```python
def prompt_x11_fix() -> bool:
    """Prompt user to fix X11 forwarding with [y/N] input."""
    
def execute_xhost_fix() -> bool:
    """Execute xhost +localhost command with error handling."""
    
def show_x11_error_message() -> None:
    """Display helpful error message with instructions."""
```

### Integration Points
- Call detection in `pylk/app.py` before `QApplication` creation
- Show error dialog or terminal message if X11 fails
- Provide interactive fix option with proper input handling
- Graceful fallback for non-containerized environments

## Error Messages

### Detection Failed
```
⚠️  X11 Forwarding Issue Detected

The GUI cannot be displayed because X11 forwarding is not properly configured.
This is common in Docker containers after a reboot.

Would you like to attempt to fix this automatically? [y/N]
```

### Fix Successful
```
✅ X11 forwarding enabled successfully!
Starting GUI application...
```

### Fix Failed
```
❌ Failed to enable X11 forwarding automatically.

Please run this command on your host machine:
   xhost +localhost

Then restart the application.
```

## Testing Strategy

### Unit Tests
- Test detection functions with mocked subprocess calls
- Test user interaction functions with mocked input
- Test error handling and edge cases

### Integration Tests
- Test in actual devcontainer environment
- Test fallback behavior in non-containerized environment
- Test user interaction flow end-to-end

### Manual Testing
- Test after reboot (when X11 forwarding is broken)
- Test with working X11 forwarding
- Test user declining the fix option
- Test error handling when xhost command fails

## Implementation Process

### For Each Milestone:
1. **Create a short plan** (steps + risks)
2. **Use appropriate tools** to modify files directly:
   - `write` tool for new files
   - `search_replace` tool for existing files
   - `MultiEdit` tool for multiple changes to same file
3. **Include tests** for all new functionality
4. **End with PAUSE line** for verification

### CRITICAL Reminders:
- **NEVER output code in chat** - use tools to modify files
- **Feature Implementer has agent permissions** - use them
- **Direct file modifications** means using tools, not showing code
- **Each milestone must end with PAUSE line**
- **Git workflow**: Human creates feature branch, Feature Implementer proposes git commands for approval

---

**This prompt should be used by the Feature Implementer role to implement X11 forwarding detection and user-friendly error handling.**
