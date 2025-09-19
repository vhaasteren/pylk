# Makefile Usage

This project includes a Makefile with date generation utilities for consistent timestamping across documentation and workflows.

## Available Date Commands

### Basic Date Formats
- `make datetime-date` - Current date in YYYY-MM-DD format
- `make datetime-full` - Current date-time in YYYY-MM-DD HH:MM:SS format  
- `make datetime-filename` - Current date-time in YYYY-MM-DD-HH-MM-SS format
- `make datetime` - Convenience target (defaults to datetime-full)

### Usage Examples

**In documentation:**
```bash
# Get today's date for version updates
make datetime-date
# Output: 2025-09-19
```

**In scripts:**
```bash
# Get timestamp for file naming
make datetime-filename
# Output: 2025-09-19-14-30-45
```

**In workflows:**
```bash
# Get full timestamp for logging
make datetime-full
# Output: 2025-09-19 14:30:45
```

## Integration with AI Workflow

The Makefile is referenced in:
- Role documents for version updates
- Blackboard entries for timestamping
- Template files for consistent date formatting
- Workflow documentation for standardization

## Help

Run `make help` to see all available targets and their descriptions.
