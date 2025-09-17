# Bug Report: Infinite Loop with Specific Pulsar Data

**Date**: 2025-09-15  
**Severity**: Critical  
**Status**: Open  
**Reporter**: Assistant  

## Summary

The application enters an infinite loop when loading specific NANOGrav pulsar data (B1855+09), preventing the main window from opening. However, the same application works perfectly with other real pulsar data (NGC6440E), indicating the issue is data-specific rather than a general architectural problem.

## Symptoms

### Failing Case (B1855+09)
- Application starts loading but main window never appears
- Terminal shows repeated log messages every 1-2 seconds:
  ```
  19:30:46 | INFO | pylk.gui.qt.widgets.plk_view:on_residuals_changed:349 - Updated plot with 7758 residuals, RMS = 0.00 μs
  ```
- Process consumes CPU continuously
- No user interaction possible
- **Data**: 7758 TOAs (large dataset)

### Working Case (NGC6440E)
- Application loads successfully
- Main window appears normally
- Residuals computed once:
  ```
  19:42:12 | INFO | pylk.core.models.pulsar:compute_prefit_residuals:416 - Computed residuals: 63 points, RMS = 0.00 μs
  19:42:12 | INFO | pylk.gui.qt.widgets.plk_view:on_residuals_changed:349 - Updated plot with 63 residuals, RMS = 0.00 μs
  ```
- **Data**: 63 TOAs (small dataset)

## Root Cause Analysis

### Known Issues (Factual)
1. **Missing Signal Handler**: The `_on_residuals_changed` method is missing from `MainWindow` class, causing silent signal connection failures
2. **Automatic Signal Emission**: `PulsarModel.compute_prefit_residuals()` emits `residualsChanged` signal every time it's called (line 414)
3. **Signal Connection**: `MainWindow._show_plotting_view()` connects to the signal but has no handler (line 555)

### Observed Patterns (Evidence-Based)
1. **Failing Case**: B1855+09 with 7758 TOAs - infinite loop
2. **Working Case**: NGC6440E with 63 TOAs - normal operation
3. **Log Pattern**: Consistent 1-2 second intervals in failing case
4. **RMS Values**: Both cases show "RMS = 0.00 μs" (may indicate computation issues)

### Hypotheses Requiring Testing
1. **Model Complexity**: Different pulsar models may have different parameter sets or complexity that affects the computation loop
2. **Signal Timing**: The timing of signal connection vs emission may vary between different datasets
3. **Caching Behavior**: The caching mechanism in `_coord_to_point()` may behave differently with different data characteristics
4. **Event Loop Behavior**: Qt event loop processing may vary based on data characteristics or model complexity

**Note**: These hypotheses require systematic testing with various datasets to determine the actual cause.

## Evidence

### Log Analysis
- **B1855+09**: Repeated identical log messages every 1-2 seconds
- **NGC6440E**: Single log message, then normal operation
- **Pattern**: Both show "RMS = 0.00 μs" (requires investigation)
- **Timing**: B1855+09 shows consistent 1-2 second intervals (suggesting timer-based retry)

### Data Characteristics
- **B1855+09**: 7758 TOAs, unknown model complexity
- **NGC6440E**: 63 TOAs, unknown model complexity
- **Note**: Model complexity and parameter sets need to be analyzed to identify differences

### Code Analysis
- **Signal Emission**: `PulsarModel.compute_prefit_residuals()` emits signal every time (line 414)
- **Missing Handler**: `MainWindow` connects to signal but has no handler method
- **Mouse Events**: `_coord_to_point()` calls `compute_prefit_residuals()` when cache miss occurs
- **Focus Events**: `showEvent()` uses timer to set focus, might trigger mouse events

## Code Locations

### Critical Files
1. **`pylk/core/models/pulsar.py:414`** - Signal emission in `compute_prefit_residuals()`
2. **`pylk/gui/qt/widgets/main_window.py:555`** - Signal connection without handler
3. **`pylk/gui/qt/widgets/plk_view.py:866`** - Computation call in `_coord_to_point()`
4. **`pylk/gui/qt/widgets/plk_view.py:115`** - Timer-based focus setting

### Key Methods
- `PulsarModel.compute_prefit_residuals()` - Emits signal
- `MainWindow._show_plotting_view()` - Connects signal
- `PlkView._coord_to_point()` - Calls computation
- `PlkView.showEvent()` - Triggers focus setting

## Proposed Fixes

### Immediate Fix (High Priority)
1. **Add Missing Signal Handler**:
   ```python
   def _on_residuals_changed(self, residuals_data: dict) -> None:
       """Handle residuals changed signal."""
       logger.debug("Residuals changed signal received")
       # Update plot or status as needed
   ```

2. **Remove Automatic Signal Emission**:
   - Modify `compute_prefit_residuals()` to not emit signal automatically
   - Only emit signal when residuals actually change (e.g., after model updates)

### Secondary Fixes (Medium Priority)
3. **Improve Caching Logic**:
   - Ensure `_cached_residuals` is properly set and maintained
   - Add debug logging to track cache hits/misses
   - Optimize caching for large datasets

4. **Add Signal Disconnection**:
   - Disconnect signals when switching views to prevent stale connections

### Long-term Fixes (Low Priority)
5. **Performance Optimization**:
   - Implement lazy loading for large datasets
   - Add progress indicators for large data operations
   - Optimize memory usage for large TOA arrays

## Testing Strategy

### Systematic Investigation Required
1. **Model Analysis**: Compare parameter sets and complexity between B1855+09 and NGC6440E
2. **Dataset Testing**: Test with various datasets to identify the specific trigger
3. **Signal Tracing**: Add debug logging to trace signal emission and handling
4. **Cache Analysis**: Monitor caching behavior with different datasets

### Reproduce
1. **Failing Case**: Load B1855+09 data and verify infinite loop
2. **Working Case**: Load NGC6440E data and verify normal operation
3. **Additional Cases**: Test with other datasets to identify patterns

### Verify
1. **Main Window**: Ensure window appears for all datasets
2. **Signal Flow**: Trace signal emission and handling
3. **Functionality**: Verify mouse interactions work correctly

## Risk Assessment

- **High**: Application unusable for specific datasets (severity depends on how common the failing case is)
- **Medium**: Fix might affect performance with other datasets
- **Low**: Changes are localized and reversible

## Priority

**HIGH** - Application is unusable for specific pulsar datasets. Priority depends on how common the failing case is in real scientific work. Requires investigation to determine scope.

## Related Issues

- This bug is related to the GUI refactoring proposal in `ai_assistant/prompts/proposed/2025-01-28-gui-refactoring-clean-architecture.md`
- The missing `_on_residuals_changed` method is part of the code duplication issues identified in that proposal

## Notes

- The fact that the application works with some datasets but fails with others suggests a data-specific issue rather than a fundamental architectural problem
- The consistent 1-2 second interval in the logs suggests a timer-based retry mechanism is involved
- The "RMS = 0.00 μs" in both cases requires investigation to determine if it's related to the infinite loop
- **Investigation needed**: Compare model parameters, complexity, and other characteristics between working and failing datasets
