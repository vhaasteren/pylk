# Logging System Documentation

## Overview

Pylk uses [Loguru](https://loguru.readthedocs.io/) for comprehensive logging throughout the application. The logging system provides structured, colorized output for development and production use with automatic log file rotation and retention.

## Quick Start

### Basic Usage

```python
from pylk.core.logging_config import get_logger

logger = get_logger(__name__)

# Log at different levels
logger.debug("Debug information for development")
logger.info("General information")
logger.warning("Warning message")
logger.error("Error message")
```

### Command Line Usage

```bash
# Normal mode (INFO level and above)
pylk --testpulsar

# Debug mode (DEBUG level and above)
pylk --testpulsar --debug
```

## Logging Configuration

### Centralized Configuration

The logging system is configured in `pylk/core/logging_config.py` and provides:

- **Console Handler**: Colorized output with timestamps and module information
- **File Handler**: Persistent logging to `logs/pylk.log` with rotation
- **Debug Mode**: Controlled by `--debug` command line flag
- **Log Levels**: DEBUG, INFO, WARNING, ERROR

### Configuration Details

```python
# Console handler (colorized)
logger.add(
    sys.stdout,
    level="INFO" if not debug else "DEBUG",
    format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
    colorize=True,
)

# File handler (persistent)
logger.add(
    log_file_path,
    level="DEBUG",  # Always log all levels to file
    format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
    rotation="10 MB",
    retention="1 week",
    compression="zip",
)
```

## Log Levels

### DEBUG Level
Use for detailed debugging information:
- GUI event handlers (`logger.debug("Button clicked")`)
- Internal state changes (`logger.debug(f"Selection updated: {count} TOAs")`)
- Data flow tracking (`logger.debug("Plotting {len(data)} points")`)
- Function entry/exit for complex operations

### INFO Level
Use for general information about program execution:
- User actions (`logger.info("File loaded successfully")`)
- Significant state changes (`logger.info(f"Computed residuals: {n} points, RMS = {rms_us:.2f} μs")`)
- System status updates (`logger.info("Application started")`)

### WARNING Level
Use for potentially harmful situations:
- Data validation issues (`logger.warning("Invalid data format detected")`)
- Deprecated feature usage (`logger.warning("Using deprecated method")`)
- Non-critical errors that don't stop execution

### ERROR Level
Use for error events that might still allow the application to continue:
- Exception handling (`logger.error(f"Failed to load file: {e}", exc_info=True)`)
- Critical failures (`logger.error("Database connection failed")`)
- User input validation errors

## Log File Management

### File Location
- **Path**: `logs/pylk.log`
- **Creation**: Automatically created on first log message
- **Permissions**: Readable by application user

### Rotation and Retention
- **Rotation**: Every 10 MB
- **Retention**: 1 week
- **Compression**: Old files are compressed with ZIP
- **Cleanup**: Automatic removal of old compressed files

### Log File Format
```
2025-09-12 19:50:34 | DEBUG    | pylk.gui.qt.widgets.plk_view:on_residuals_changed:262 - on_residuals_changed - stored residuals data with keys: ['mjd', 'res', 'err', 'rms_us', 'n']
2025-09-12 19:50:34 | INFO     | pylk.gui.qt.widgets.plk_view:on_residuals_changed:321 - Updated plot with 100 residuals, RMS = 0.07 μs
```

## Migration from Standard Logging

The application has been migrated from Python's standard `logging` module to Loguru. Key changes:

### Before (Standard Logging)
```python
import logging
logger = logging.getLogger(__name__)
logger.debug("Debug message")
```

### After (Loguru)
```python
from pylk.core.logging_config import get_logger
logger = get_logger(__name__)
logger.debug("Debug message")
```

## Best Practices

### 1. Use Appropriate Log Levels
- **DEBUG**: Development debugging only
- **INFO**: General program flow
- **WARNING**: Potential issues
- **ERROR**: Actual problems

### 2. Include Context
```python
# Good
logger.info(f"Loaded {len(toas)} TOAs from {file_path}")

# Avoid
logger.info("Loaded TOAs")
```

### 3. Use Structured Logging
```python
# Good
logger.debug(f"Selection updated: {np.sum(selected_mask)}/{len(selected_mask)} TOAs selected")

# Avoid
logger.debug("Selection updated")
```

### 4. Handle Exceptions Properly
```python
try:
    risky_operation()
except Exception as e:
    logger.error(f"Operation failed: {e}", exc_info=True)
```

## Testing Logging

### Manual Testing
```bash
# Test debug mode
pylk --testpulsar --debug

# Test normal mode
pylk --testpulsar

# Check log file
tail -f logs/pylk.log
```

### Programmatic Testing
```python
from pylk.core.logging_config import configure_logging, get_logger

# Configure logging
configure_logging(debug=True)

# Test all levels
logger = get_logger('test')
logger.debug('Debug message')
logger.info('Info message')
logger.warning('Warning message')
logger.error('Error message')
```

## Troubleshooting

### Common Issues

1. **No log file created**: Ensure the application has write permissions in the project directory
2. **Debug messages not showing**: Check if `--debug` flag is used or debug mode is enabled
3. **Log file too large**: Log rotation should handle this automatically (10 MB limit)

### Log File Location
```bash
# Check if log file exists
ls -la logs/pylk.log

# View recent logs
tail -20 logs/pylk.log

# Monitor logs in real-time
tail -f logs/pylk.log
```

## Integration with Development Workflow

### AI Assistant Integration
The logging system integrates with the AI assistant workflow:
- **Debug Mode**: Use `--debug` flag for detailed debugging during development
- **Log Analysis**: AI assistant can analyze log files for debugging
- **Error Tracking**: Logged errors help identify issues during development

### Continuous Integration
- **Test Logging**: All tests verify logging functionality
- **Log Validation**: CI checks ensure proper log formatting
- **Error Detection**: Automated error detection through log analysis

## Future Enhancements

### Planned Features
- **Structured Logging**: JSON format for log analysis tools
- **Log Aggregation**: Centralized logging for distributed deployments
- **Performance Metrics**: Logging performance data
- **User Activity Logging**: Track user interactions for UX analysis

### Configuration Options
- **Custom Log Levels**: Application-specific log levels
- **Filtering**: Module-specific log filtering
- **Output Formats**: Multiple output format options
- **Remote Logging**: Send logs to remote services

## References

- [Loguru Documentation](https://loguru.readthedocs.io/)
- [Python Logging Best Practices](https://docs.python.org/3/howto/logging.html)
- [Structured Logging](https://www.structuredlogging.org/)
