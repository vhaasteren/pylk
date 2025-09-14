# Architecture Notes

## GUI Framework Simplification (2025-01-27)

**Issue Resolved**: ✅ Removed --gui command-line option complexity
- **Root Cause**: --gui option was designed for multiple GUI frameworks but only Qt was implemented
- **Solution**: Simplified GuiFactory to only support Qt, removed unnecessary framework selection logic
- **Impact**: Cleaner codebase, reduced complexity, no functional change for users
- **Files Modified**: pylk/app.py, pylk/gui/factory.py
- **Architectural Insight**: When only one implementation exists, factory pattern can be simplified to direct instantiation
- **Commit**: 02d8f0e - feat(pylk): remove --gui command-line option and simplify GUI factory
- **Status**: ✅ Committed to feature branch feat/remove-gui-option/refactor
